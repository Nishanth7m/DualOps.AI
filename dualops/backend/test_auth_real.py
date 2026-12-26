"""Integration tests for a local server started with OAUTH_TEST_LOGIN=True."""
import httpx
import asyncio

API_BASE = "http://127.0.0.1:8000/api"

async def test_auth_flow():
    async with httpx.AsyncClient() as client:
        print("\n--- Starting Auth Integration Tests ---")

        # Test 1: Health Check
        res = await client.get(f"{API_BASE}/health")
        print(f"Health check status: {res.status_code}, data: {res.json()}")
        assert res.status_code == 200

        # Test 2: Operator Registration
        reg_payload = {
            "callsign": "GHOST_TEST",
            "email": "test_ghost@dualops.ai",
            "password": "Password123!",
            "team_role": "red"
        }
        res = await client.post(f"{API_BASE}/auth/register", json=reg_payload)
        print(f"Register status: {res.status_code}")
        if res.status_code == 201:
            data = res.json()
            print("Successfully registered GHOST_TEST!")
            token = data["access_token"]
        elif res.status_code == 409:
            print("GHOST_TEST already registered (expected if database is active).")
        else:
            raise AssertionError(f"Register failed with status {res.status_code}: {res.text}")

        # Test 3: Operator Login
        login_payload = {
            "email": "test_ghost@dualops.ai",
            "password": "Password123!"
        }
        res = await client.post(f"{API_BASE}/auth/login", json=login_payload)
        print(f"Login status: {res.status_code}")
        assert res.status_code == 200
        login_data = res.json()
        token = login_data["access_token"]
        print("Login token received!")

        # Test 4: Get Profile (/me)
        headers = {"Authorization": f"Bearer {token}"}
        res = await client.get(f"{API_BASE}/auth/me", headers=headers)
        print(f"Get profile status: {res.status_code}")
        assert res.status_code == 200
        profile = res.json()
        print(f"Profile: callsign={profile['callsign']}, email={profile['email']}, team={profile['team_role']}")
        assert profile["callsign"] == "GHOST_TEST"

        # Test 5: Simulated Google OAuth Flow
        print("\nTesting simulated Google OAuth flow...")
        login_res = await client.get(f"{API_BASE}/auth/google/login", follow_redirects=False)
        assert login_res.status_code == 307
        redirect_url = login_res.headers.get("location")
        print(f"Google Login redirects to: {redirect_url}")
        if redirect_url.startswith("/"):
            redirect_url = f"http://127.0.0.1:8000{redirect_url}"
        res = await client.get(redirect_url, follow_redirects=False)
        print(f"Google Callback Redirect status: {res.status_code}")
        assert res.status_code == 307
        final_redirect = res.headers.get("location")
        print(f"Google Callback redirects to: {final_redirect}")
        assert "token=" in final_redirect
        assert "refresh_token=" in final_redirect
        import urllib.parse
        google_user_token = urllib.parse.parse_qs(urllib.parse.urlparse(final_redirect).query)["token"][0]

        # Test 6: Simulated GitHub OAuth Flow
        print("\nTesting simulated GitHub OAuth flow...")
        login_res = await client.get(f"{API_BASE}/auth/github/login", follow_redirects=False)
        assert login_res.status_code == 307
        redirect_url = login_res.headers.get("location")
        print(f"GitHub Login redirects to: {redirect_url}")
        if redirect_url.startswith("/"):
            redirect_url = f"http://127.0.0.1:8000{redirect_url}"
        res = await client.get(redirect_url, follow_redirects=False)
        print(f"GitHub Callback Redirect status: {res.status_code}")
        assert res.status_code == 307
        final_redirect = res.headers.get("location")
        print(f"GitHub Callback redirects to: {final_redirect}")
        assert "token=" in final_redirect
        assert "refresh_token=" in final_redirect

        # Test 7: Simulated Server-Driven Battle Start
        print("\nTesting server-driven battle starting...")
        battle_payload = {
            "red_skill": 75,
            "blue_skill": 65,
            "max_rounds": 8,
            "mode": "full"
        }
        headers = {"Authorization": f"Bearer {token}"}
        res = await client.post(f"{API_BASE}/battle/start", json=battle_payload, headers=headers)
        print(f"Battle Start status: {res.status_code}")
        assert res.status_code == 200
        battle_res = res.json()
        print(f"Battle ID: {battle_res['battle_id']}, Winner: {battle_res['winner']}, Rounds: {len(battle_res['rounds'])}")
        assert battle_res["status"] == "completed"
        assert len(battle_res["rounds"]) == 8

        # Test 8: Authenticated PDF Report Generation
        print("\nTesting authenticated PDF report generation...")
        report_payload = {
            "battle_data": battle_res
        }
        res = await client.post(f"{API_BASE}/report/generate", json=report_payload, headers=headers)
        print(f"Report Generate status: {res.status_code}")
        assert res.status_code == 200
        assert res.headers.get("content-type") == "application/pdf"
        print("PDF Report generated successfully in tests!")

        # Test 9: Password Change Prevention for OAuth Users
        print("\nTesting password change prevention for OAuth users...")
        pw_payload = {
            "current_password": "SomePassword123!",
            "new_password": "NewSecurePassword123!"
        }
        google_headers = {"Authorization": f"Bearer {google_user_token}"}
        res = await client.post(f"{API_BASE}/users/change-password", json=pw_payload, headers=google_headers)
        print(f"OAuth Password Change status: {res.status_code}, data: {res.json()}")
        assert res.status_code == 400
        assert "OAuth users do not have a password configured" in res.json()["detail"]
        print("Password change prevention verified successfully!")

        print("\n--- All Auth & Battle Integration Tests Passed Successfully! ---")

if __name__ == "__main__":
    asyncio.run(test_auth_flow())
