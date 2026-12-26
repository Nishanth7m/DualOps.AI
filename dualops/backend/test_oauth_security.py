"""
Security tests for Google and GitHub login.

Run from the backend folder:
    python -m unittest test_oauth_security -v

Uses a temporary database and a fake provider, so nothing is sent to Google
or GitHub.
"""

import os
import tempfile
import unittest
from unittest.mock import patch

_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + os.path.join(_tmp.name, "test.db").replace("\\", "/")
os.environ["SECRET_KEY"] = "test-only-secret"
os.environ["DEBUG"] = "False"

import httpx  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.routes import auth  # noqa: E402
from app.main import app  # noqa: E402

PROVIDERS = {
    "google": ("GOOGLE_CLIENT_ID", "sim-google-code", "accounts.google.com"),
    "github": ("GITHUB_CLIENT_ID", "sim-github-code", "github.com"),
}
NOT_CONFIGURED = (None, "", "dummy-client-id", "your-google-client-id-here", "YOUR_GITHUB_CLIENT_ID")
REAL_CLIENT = httpx.AsyncClient


# What the fake provider says about the person signing in. Tests change this.
DEFAULT_ACCOUNT = {
    "google": {"email": "real_user@example.com", "email_verified": True, "name": "REAL_USER"},
    "github": {"email": None, "login": "REAL_USER"},
    "github_emails": [{"email": "real_user@example.com", "primary": True, "verified": True}],
}
account = dict(DEFAULT_ACCOUNT)


def fake_provider(request: httpx.Request) -> httpx.Response:
    """Accepts only the code "good-code", like a real provider would."""
    if request.method == "POST":
        if b"code=good-code" in request.content:
            return httpx.Response(200, json={"access_token": "provider-token"})
        if request.url.host == "github.com":  # GitHub reports a bad code with status 200
            return httpx.Response(200, json={"error": "bad_verification_code"})
        return httpx.Response(400, json={"error": "invalid_grant"})
    if request.url.path == "/user/emails":
        if account["github_emails"] is None:
            return httpx.Response(403, json={"message": "Forbidden"})
        return httpx.Response(200, json=account["github_emails"])
    return httpx.Response(200, json=account["github" if request.url.host == "api.github.com" else "google"])


class OAuthSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app, follow_redirects=False)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.client.cookies.clear()
        self.addCleanup(account.update, DEFAULT_ACCOUNT)
        fake = patch.object(
            auth.httpx, "AsyncClient",
            lambda *a, **k: REAL_CLIENT(transport=httpx.MockTransport(fake_provider)),
        )
        fake.start()
        self.addCleanup(fake.stop)

    def configure(self, setting, client_id, test_login):
        for name, value in ((setting, client_id), ("OAUTH_TEST_LOGIN", test_login)):
            change = patch.object(auth.settings, name, value)
            change.start()
            self.addCleanup(change.stop)

    def callback(self, provider, code):
        self.client.cookies.set("oauth_state", "abc")
        return self.client.get(f"/api/auth/{provider}/callback", params={"code": code, "state": "abc"})

    def assertNoLogin(self, res, status):
        self.assertEqual(res.status_code, status, res.text)
        self.assertNotIn("token=", res.headers.get("location", ""))

    def test_test_code_is_refused_beside_real_login(self):
        for provider, (setting, code, _) in PROVIDERS.items():
            for test_login in (False, True):
                with self.subTest(provider=provider, test_login=test_login):
                    self.configure(setting, "real-id-123", test_login)
                    self.assertNoLogin(self.callback(provider, code), 400)

    def test_login_is_off_when_nothing_is_set_up(self):
        for provider, (setting, code, _) in PROVIDERS.items():
            for client_id in NOT_CONFIGURED:
                with self.subTest(provider=provider, client_id=client_id):
                    self.configure(setting, client_id, False)
                    self.assertNoLogin(self.client.get(f"/api/auth/{provider}/login"), 503)
                    self.assertNoLogin(self.callback(provider, code), 503)

    def test_real_login_still_works(self):
        for provider, (setting, _, host) in PROVIDERS.items():
            with self.subTest(provider=provider):
                self.configure(setting, "real-id-123", False)
                res = self.client.get(f"/api/auth/{provider}/login")
                self.assertEqual(res.status_code, 307)
                self.assertEqual(httpx.URL(res.headers["location"]).host, host)
                res = self.callback(provider, "good-code")
                self.assertEqual(res.status_code, 307, res.text)
                self.assertIn("token=", res.headers["location"])

    def test_developer_can_opt_in_locally(self):
        for provider, (setting, _, _) in PROVIDERS.items():
            with self.subTest(provider=provider):
                self.client.cookies.clear()  # each login starts in a fresh browser
                self.configure(setting, "dummy-client-id", True)
                res = self.client.get(f"/api/auth/{provider}/login")
                self.assertEqual(res.status_code, 307)
                res = self.client.get(res.headers["location"])
                self.assertEqual(res.status_code, 307, res.text)
                self.assertIn("token=", res.headers["location"])
                self.assertNoLogin(self.callback(provider, "anything-else"), 400)

    def signed_in_email(self, res):
        """Return the email of the account a successful login opened."""
        self.assertEqual(res.status_code, 307, res.text)
        token = httpx.URL(res.headers["location"]).params["token"]
        me = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200, me.text)
        return me.json()["email"]

    def test_unverified_email_cannot_open_someone_elses_account(self):
        victim = "victim@example.com"
        self.client.post("/api/auth/register", json={
            "callsign": "VICTIM", "email": victim, "password": "Password123!", "team_role": "blue",
        })
        self.configure("GITHUB_CLIENT_ID", "real-id-123", False)
        self.configure("GOOGLE_CLIENT_ID", "real-id-123", False)
        unverified = {"email": victim, "primary": True, "verified": False}

        for label, emails, profile_email in (
            ("only email", [unverified], None),
            ("also on profile", [unverified], victim),
            ("no emails", [], victim),
            ("list unavailable", None, victim),
        ):
            with self.subTest(github=label):
                account.update(github_emails=emails, github={"email": profile_email, "login": "ATTACKER"})
                self.assertNoLogin(self.callback("github", "good-code"), 400)

        with self.subTest(github="attacker also has a verified email"):
            own = {"email": "attacker@example.com", "primary": False, "verified": True}
            account.update(github_emails=[unverified, own], github={"email": victim, "login": "ATTACKER"})
            self.assertEqual(self.signed_in_email(self.callback("github", "good-code")), own["email"])

        for flag in (False, None, "false"):
            with self.subTest(google_email_verified=flag):
                account.update(google={"email": victim, "email_verified": flag, "name": "ATTACKER"})
                self.assertNoLogin(self.callback("google", "good-code"), 400)

    def test_verified_github_email_choice(self):
        self.configure("GITHUB_CLIENT_ID", "real-id-123", False)
        emails = [
            {"email": "second@example.com", "primary": False, "verified": True},
            {"email": "main@example.com", "primary": True, "verified": True},
        ]
        for profile_email, expected in ((None, "main@example.com"), ("second@example.com", "second@example.com")):
            with self.subTest(profile_email=profile_email):
                account.update(github_emails=emails, github={"email": profile_email, "login": "REAL_USER"})
                self.assertEqual(self.signed_in_email(self.callback("github", "good-code")), expected)

    def test_test_login_is_off_by_default(self):
        self.assertFalse(type(auth.settings).model_fields["OAUTH_TEST_LOGIN"].default)


if __name__ == "__main__":
    unittest.main()
