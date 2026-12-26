"""
Security tests for the /api/scan routes.

Run from the backend folder:
    python -m unittest test_scan_security -v

Uses a temporary database and replaces the scanners with fakes, so no real
scan, log check or CVE lookup runs.
"""

import os
import tempfile
import unittest
from unittest.mock import patch

_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + os.path.join(_tmp.name, "test.db").replace("\\", "/")
os.environ["SECRET_KEY"] = "test-only-secret"
os.environ["DEBUG"] = "False"

from fastapi.testclient import TestClient  # noqa: E402

from app.api.routes import scan  # noqa: E402
from app.main import app  # noqa: E402


class ScanSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.client.__enter__()
        res = cls.client.post("/api/auth/register", json={
            "callsign": "SCAN_TEST",
            "email": "scan_test@example.com",
            "password": "Password123!",
            "team_role": "red",
        })
        assert res.status_code == 201, res.text
        cls.login = {"Authorization": f"Bearer {res.json()['access_token']}"}

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        red = patch.object(scan, "RealRedTeamAgent")
        blue = patch.object(scan, "RealBlueTeamAgent")
        self.red, self.blue = red.start(), blue.start()
        networks = patch.object(
            scan, "ALLOWED_NETWORKS", scan.parse_allowed_targets("127.0.0.1, 192.168.50.0/24")
        )
        networks.start()
        self.addCleanup(networks.stop)
        self.addCleanup(red.stop)
        self.addCleanup(blue.stop)
        agent = self.red.return_value
        agent.real_port_scan.return_value = {"open_ports": [], "services": {}}
        agent.detect_os.return_value = "Unknown"
        agent.generate_recon_report.return_value = {"risk_level": "LOW"}
        agent.check_real_cves.return_value = []
        guard = self.blue.return_value
        guard.monitor_real_connections.return_value = []
        guard.monitor_real_processes.return_value = []
        guard.check_own_exposure.return_value = []
        guard.analyze_real_logs.return_value = []
        guard.generate_defense_report.return_value = {
            "alerts": [], "risk_level": "LOW", "status": "OK", "total_alerts": 0,
        }

    def recon(self, target="127.0.0.1", ports="1-1024", headers=None):
        return self.client.post(
            "/api/scan/recon",
            json={"target_ip": target, "port_range": ports},
            headers=self.login if headers is None else headers,
        )

    def test_every_scan_route_needs_a_login(self):
        calls = [
            ("POST", "/api/scan/recon", {"target_ip": "127.0.0.1"}),
            ("GET", "/api/scan/defense", None),
            ("POST", "/api/scan/cve", {"software": "nginx"}),
            ("GET", "/api/scan/exposure", None),
        ]
        for method, path, body in calls:
            with self.subTest(path=path, token="missing"):
                self.assertIn(self.client.request(method, path, json=body).status_code, (401, 403))
            with self.subTest(path=path, token="fake"):
                res = self.client.request(method, path, json=body, headers={"Authorization": "Bearer fake"})
                self.assertEqual(res.status_code, 401)
            with self.subTest(path=path, token="valid"):
                res = self.client.request(method, path, json=body, headers=self.login)
                self.assertEqual(res.status_code, 200, res.text)

        # Only the two logged-in calls that use each agent reached it.
        self.assertEqual(self.red.call_count, 2)
        self.assertEqual(self.blue.call_count, 2)

    def test_allowed_targets_are_scanned(self):
        for target in ("127.0.0.1", "192.168.50.7"):
            with self.subTest(target=target):
                self.assertEqual(self.recon(target).status_code, 200)
                self.red.assert_called_with(target_ip=target)

    def test_allow_list_setting(self):
        self.assertEqual(scan.parse_allowed_targets(""), [])
        for typo in ("127.0.0.1/33", "localhost", "192.168.50.7/24"):
            with self.subTest(typo=typo), self.assertRaises(ValueError):
                scan.parse_allowed_targets(typo)

    def test_other_targets_are_refused(self):
        for target in ("8.8.8.8", "192.168.51.1", "169.254.169.254", "10.0.0.1", "0.0.0.0"):
            with self.subTest(target=target):
                self.assertEqual(self.recon(target).status_code, 403)
        self.red.assert_not_called()

    def test_hostname_is_checked_by_its_address(self):
        with patch.object(scan.socket, "gethostbyname", return_value="93.184.216.34"):
            self.assertEqual(self.recon("outside.example").status_code, 403)
        self.red.assert_not_called()

        with patch.object(scan.socket, "gethostbyname", return_value="192.168.50.9"):
            self.assertEqual(self.recon("lab.example").status_code, 200)
        self.red.assert_called_once_with(target_ip="192.168.50.9")

    def test_extra_nmap_options_and_ranges_are_refused(self):
        for target in ("127.0.0.1 --script=vuln", "127.0.0.1 8.8.8.8", "-iL /etc/passwd", "127.0.0.0/8", ""):
            with self.subTest(target=target):
                with patch.object(scan.socket, "gethostbyname", side_effect=OSError):
                    self.assertEqual(self.recon(target).status_code, 400)
        self.red.assert_not_called()

    def test_port_range(self):
        for ports in ("80", "22,80,8000-8100", "1-1024"):
            with self.subTest(ports=ports):
                self.assertEqual(self.recon(ports=ports).status_code, 200)
        self.red.reset_mock()
        for ports in ("", "0", "70000", "90-80", "1-65535", "80 -A", "-", "80\n", "1-1024,1-1024"):
            with self.subTest(ports=ports):
                self.assertEqual(self.recon(ports=ports).status_code, 400)
        self.red.assert_not_called()


if __name__ == "__main__":
    unittest.main()
