"""
Checks that the server publishes the website pages and nothing else.

Run from the backend folder:
    python -m unittest test_public_files -v
"""

import os
import tempfile
import unittest

_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + os.path.join(_tmp.name, "test.db").replace("\\", "/")
os.environ["SECRET_KEY"] = "test-only-secret"
os.environ["DEBUG"] = "False"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import WORKSPACE_ROOT, app  # noqa: E402

PRIVATE_FILES = [
    "/dualops/backend/dualops.db",
    "/data/dualops.db",
    "/dualops/backend/.env",
    "/dualops/backend/app/core/config.py",
    "/dualops/backend/requirements.txt",
    "/docker-compose.yml",
    "/Dockerfile",
    "/README.md",
    "/.gitignore",
    "/.git/config",
]


class PublicFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def test_private_files_are_not_served(self):
        for path in PRIVATE_FILES:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_path_tricks_are_refused(self):
        for path in (
            "/data%2Fdualops.db",
            "/dualops%2Fbackend%2Fdualops.db",
            "/dualops%5Cbackend%5Cdualops.db",
            "/x.html%2F..%2Fdocker-compose.yml",
            "/%2e%2e%2fdocker-compose.yml",
            "/docker-compose.yml%00.html",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_website_pages_still_work(self):
        pages = sorted(p.name for p in WORKSPACE_ROOT.glob("*.html"))
        self.assertIn("dualops-login.html", pages)
        for name in pages:
            with self.subTest(page=name):
                res = self.client.get(f"/{name}")
                self.assertEqual(res.status_code, 200)
                self.assertIn("text/html", res.headers["content-type"])
                self.assertEqual(res.content, (WORKSPACE_ROOT / name).read_bytes())

    def test_home_health_and_sample_report(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertTrue(str(home.url).endswith("/dualops-dashboard.html"))
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertEqual(self.client.get("/dualops-sample-report.pdf").status_code, 200)
        self.assertEqual(self.client.head("/dualops-login.html").status_code, 200)


if __name__ == "__main__":
    unittest.main()
