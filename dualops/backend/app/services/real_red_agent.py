"""
DUALOPS.AI — REAL Red Team Agent
==================================
This agent performs ACTUAL cybersecurity operations:
- Real network port scanning using nmap
- Real CVE vulnerability checking via NVD API
- Real service detection and banner grabbing
- Real OS fingerprinting

⚠️  LEGAL WARNING: Only use on networks you OWN or have
    written permission to test. Unauthorized scanning is illegal.

Install requirements:
    pip install python-nmap requests
    # Also install nmap binary:
    # Windows: https://nmap.org/download.html
    # Linux:   sudo apt install nmap
"""

import socket
import json
import requests
import subprocess
import platform
import re
from datetime import datetime
from typing import Dict, List, Optional

# Try importing nmap — fallback to socket scanning if not available
try:
    import nmap
    NMAP_AVAILABLE = True
except ImportError:
    NMAP_AVAILABLE = False
    print("⚠️  python-nmap not installed. Using socket fallback.")
    print("    Run: pip install python-nmap")


class RealRedTeamAgent:
    """
    Real Red Team AI Agent that performs actual network reconnaissance
    and vulnerability assessment on authorized targets.
    """

    def __init__(self, target_ip: str = "127.0.0.1"):
        self.target_ip   = target_ip
        self.scan_results = {}
        self.cve_results  = []
        self.open_ports   = []
        self.services     = {}
        self.os_info      = ""

    # ════════════════════════════════
    # 1. REAL PORT SCANNING
    # ════════════════════════════════
    def real_port_scan(self, port_range: str = "1-1024") -> Dict:
        """
        Performs ACTUAL TCP port scan on the target.
        Uses nmap if available, falls back to socket scanning.
        """
        print(f"\n🔴 [RED AGENT] Starting port scan on {self.target_ip}...")
        results = {
            "target":     self.target_ip,
            "timestamp":  datetime.now().isoformat(),
            "open_ports": [],
            "services":   {},
            "method":     "nmap" if NMAP_AVAILABLE else "socket"
        }

        if NMAP_AVAILABLE:
            results = self._nmap_scan(port_range, results)
        else:
            results = self._socket_scan(results)

        self.open_ports = results["open_ports"]
        self.services   = results["services"]
        self.scan_results = results

        print(f"✅ Found {len(self.open_ports)} open ports: {self.open_ports}")
        return results

    def _nmap_scan(self, port_range: str, results: Dict) -> Dict:
        """Full nmap scan with service detection."""
        try:
            nm = nmap.PortScanner()
            # -sV = service version detection, -O = OS detection
            nm.scan(self.target_ip, port_range, arguments='-sV --open -T4')

            for host in nm.all_hosts():
                results["host_status"] = nm[host].state()
                self.os_info = str(nm[host].get('osmatch', [{}])[0].get('name', 'Unknown'))
                results["os"] = self.os_info

                for proto in nm[host].all_protocols():
                    ports = nm[host][proto].keys()
                    for port in ports:
                        port_data = nm[host][proto][port]
                        if port_data['state'] == 'open':
                            results["open_ports"].append(port)
                            results["services"][port] = {
                                "name":    port_data.get('name', 'unknown'),
                                "product": port_data.get('product', ''),
                                "version": port_data.get('version', ''),
                                "state":   port_data['state'],
                            }
                            print(f"   📡 Port {port}/tcp OPEN — {port_data.get('name','?')} {port_data.get('product','')} {port_data.get('version','')}")
        except Exception as e:
            print(f"   ⚠️  nmap error: {e}")
            results = self._socket_scan(results)
        return results

    def _socket_scan(self, results: Dict) -> Dict:
        """Fallback socket-based port scan."""
        common_ports = [21,22,23,25,53,80,110,135,139,143,443,445,
                       993,995,1433,1521,3306,3389,5432,5900,6379,8080,8443,27017]

        print(f"   Using socket scan on {len(common_ports)} common ports...")
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex((self.target_ip, port))
                sock.close()
                if result == 0:
                    service = self._get_service_name(port)
                    results["open_ports"].append(port)
                    results["services"][port] = {
                        "name": service, "product": "", "version": "", "state": "open"
                    }
                    print(f"   📡 Port {port}/tcp OPEN — {service}")
            except Exception:
                pass
        return results

    def _get_service_name(self, port: int) -> str:
        """Map common ports to service names."""
        port_map = {
            21:"ftp", 22:"ssh", 23:"telnet", 25:"smtp", 53:"dns",
            80:"http", 110:"pop3", 135:"msrpc", 139:"netbios", 143:"imap",
            443:"https", 445:"smb", 993:"imaps", 995:"pop3s", 1433:"mssql",
            1521:"oracle", 3306:"mysql", 3389:"rdp", 5432:"postgresql",
            5900:"vnc", 6379:"redis", 8080:"http-alt", 8443:"https-alt",
            27017:"mongodb"
        }
        return port_map.get(port, "unknown")

    # ════════════════════════════════
    # 2. REAL BANNER GRABBING
    # ════════════════════════════════
    def real_banner_grab(self, port: int) -> str:
        """
        Grabs service banners from open ports.
        Reveals software versions for vulnerability matching.
        """
        print(f"\n🔴 [RED AGENT] Banner grabbing port {port}...")
        banner = ""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect((self.target_ip, port))

            # Send HTTP request for web ports
            if port in [80, 8080, 8443, 443]:
                sock.send(b"GET / HTTP/1.1\r\nHost: target\r\n\r\n")
            else:
                sock.send(b"\r\n")

            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            sock.close()
            print(f"   📜 Banner: {banner[:100]}")
        except Exception as e:
            print(f"   ⚠️  Banner grab failed: {e}")

        return banner

    # ════════════════════════════════
    # 3. REAL CVE CHECKING
    # ════════════════════════════════
    def check_real_cves(self, software: str, version: str = "") -> List[Dict]:
        """
        Queries the REAL NVD (National Vulnerability Database) API
        for actual CVEs affecting detected software.
        FREE API — no key required for basic queries.
        """
        print(f"\n🔴 [RED AGENT] Checking real CVEs for {software} {version}...")
        cves = []

        try:
            # NVD API v2 — free, no auth needed
            url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
            params = {
                "keywordSearch": f"{software} {version}".strip(),
                "resultsPerPage": 5
            }
            headers = {"User-Agent": "DUALOPS-AI-Security-Scanner/1.0"}

            response = requests.get(url, params=params, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                vulnerabilities = data.get("vulnerabilities", [])

                for vuln in vulnerabilities:
                    cve_data = vuln.get("cve", {})
                    cve_id   = cve_data.get("id", "Unknown")

                    # Get CVSS score
                    metrics  = cve_data.get("metrics", {})
                    cvss_score = 0.0
                    severity   = "UNKNOWN"

                    if "cvssMetricV31" in metrics:
                        cvss = metrics["cvssMetricV31"][0]["cvssData"]
                        cvss_score = cvss.get("baseScore", 0)
                        severity   = cvss.get("baseSeverity", "UNKNOWN")
                    elif "cvssMetricV2" in metrics:
                        cvss = metrics["cvssMetricV2"][0]["cvssData"]
                        cvss_score = cvss.get("baseScore", 0)

                    # Get description
                    descriptions = cve_data.get("descriptions", [])
                    desc = next((d["value"] for d in descriptions if d["lang"] == "en"), "No description")

                    cve = {
                        "id":          cve_id,
                        "score":       cvss_score,
                        "severity":    severity,
                        "description": desc[:200],
                        "software":    software,
                    }
                    cves.append(cve)
                    print(f"   🚨 {cve_id} — CVSS: {cvss_score} ({severity})")
                    print(f"      {desc[:100]}...")

            else:
                print(f"   ⚠️  NVD API returned {response.status_code}")

        except requests.exceptions.ConnectionError:
            print("   ⚠️  No internet connection — cannot check CVEs")
        except Exception as e:
            print(f"   ⚠️  CVE check error: {e}")

        self.cve_results = cves
        return cves

    def check_cves_for_all_services(self) -> Dict:
        """Check CVEs for all detected services automatically."""
        all_cves = {}
        for port, service in self.services.items():
            software = service.get("product") or service.get("name", "")
            version  = service.get("version", "")
            if software and software not in ["unknown", ""]:
                cves = self.check_real_cves(software, version)
                if cves:
                    all_cves[f"{port}/{software}"] = cves
        return all_cves

    # ════════════════════════════════
    # 4. REAL OS DETECTION
    # ════════════════════════════════
    def detect_os(self) -> str:
        """Detect target OS using TTL analysis and banner info."""
        print(f"\n🔴 [RED AGENT] Detecting OS on {self.target_ip}...")
        try:
            if platform.system() == "Windows":
                result = subprocess.run(
                    ["ping", "-n", "1", self.target_ip],
                    capture_output=True, text=True, timeout=5
                )
            else:
                result = subprocess.run(
                    ["ping", "-c", "1", self.target_ip],
                    capture_output=True, text=True, timeout=5
                )

            output = result.stdout
            # TTL analysis
            ttl_match = re.search(r'TTL[=\s]+(\d+)', output, re.IGNORECASE)
            if ttl_match:
                ttl = int(ttl_match.group(1))
                if ttl <= 64:
                    os_guess = "Linux/Unix (TTL≤64)"
                elif ttl <= 128:
                    os_guess = "Windows (TTL≤128)"
                else:
                    os_guess = "Cisco/Network Device (TTL>128)"
                print(f"   💻 OS Fingerprint: {os_guess} (TTL={ttl})")
                return os_guess
        except Exception as e:
            print(f"   ⚠️  OS detection failed: {e}")
        return "Unknown"

    # ════════════════════════════════
    # 5. GENERATE REAL ATTACK REPORT
    # ════════════════════════════════
    def generate_recon_report(self) -> Dict:
        """Generate full reconnaissance report."""
        report = {
            "target":        self.target_ip,
            "timestamp":     datetime.now().isoformat(),
            "open_ports":    self.open_ports,
            "services":      self.services,
            "os":            self.os_info,
            "cves_found":    len(self.cve_results),
            "critical_cves": [c for c in self.cve_results if c.get("severity") == "CRITICAL"],
            "high_cves":     [c for c in self.cve_results if c.get("severity") == "HIGH"],
            "risk_level":    self._calculate_risk(),
            "recommendations": self._get_recommendations(),
        }
        return report

    def _calculate_risk(self) -> str:
        """Calculate overall risk based on findings."""
        critical = len([c for c in self.cve_results if c.get("severity") == "CRITICAL"])
        high     = len([c for c in self.cve_results if c.get("severity") == "HIGH"])
        ports    = len(self.open_ports)

        if critical > 0 or ports > 20:
            return "CRITICAL"
        elif high > 0 or ports > 10:
            return "HIGH"
        elif ports > 5:
            return "MEDIUM"
        return "LOW"

    def _get_recommendations(self) -> List[str]:
        """Generate recommendations based on findings."""
        recs = []
        service_names = [s.get("name","") for s in self.services.values()]

        if 21 in self.open_ports:
            recs.append("CRITICAL: FTP port 21 open — disable FTP, use SFTP instead")
        if 23 in self.open_ports:
            recs.append("CRITICAL: Telnet port 23 open — disable immediately, use SSH")
        if 3389 in self.open_ports:
            recs.append("HIGH: RDP exposed — restrict to VPN only, enable NLA")
        if 445 in self.open_ports:
            recs.append("HIGH: SMB port 445 open — patch EternalBlue, disable SMBv1")
        if 3306 in self.open_ports:
            recs.append("HIGH: MySQL exposed — bind to localhost, add firewall rule")
        if 27017 in self.open_ports:
            recs.append("CRITICAL: MongoDB exposed without auth — add authentication immediately")
        if 6379 in self.open_ports:
            recs.append("CRITICAL: Redis exposed — add password, bind to localhost")
        if not recs:
            recs.append("No critical misconfigurations found in open ports")
        return recs
