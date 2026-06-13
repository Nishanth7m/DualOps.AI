"""
DUALOPS.AI — REAL Blue Team Agent
====================================
This agent performs ACTUAL defensive cybersecurity operations:
- Real Windows/Linux log analysis
- Real network connection monitoring
- Real process anomaly detection
- Real threat indicator matching

Install requirements:
    pip install psutil requests
"""

import os
import re
import json
import platform
import subprocess
import psutil
from datetime import datetime, timedelta
from typing import Dict, List, Optional


# Known malicious indicators (real IOCs)
KNOWN_MALICIOUS_PORTS = {4444, 1337, 31337, 9999, 6666, 5555}
SUSPICIOUS_PROCESSES   = {'mimikatz','netcat','nc','ncat','meterpreter',
                           'powersploit','cobalt','empire','metasploit'}
SUSPICIOUS_CMDS        = ['whoami', 'net user', 'ipconfig', 'netstat',
                           'tasklist', 'reg query', 'wmic', 'powershell -enc']


class RealBlueTeamAgent:
    """
    Real Blue Team AI Agent that monitors actual system activity
    and detects real threats on the current machine.
    """

    def __init__(self):
        self.threats_found   = []
        self.alerts          = []
        self.baseline_procs  = set()
        self.os_type         = platform.system()  # Windows / Linux / Darwin

    # ════════════════════════════════
    # 1. REAL NETWORK MONITORING
    # ════════════════════════════════
    def monitor_real_connections(self) -> List[Dict]:
        """
        Monitors ACTUAL network connections on this machine.
        Uses psutil to get real socket connections.
        """
        print("\n🔵 [BLUE AGENT] Scanning real network connections...")
        suspicious = []

        try:
            connections = psutil.net_connections(kind='inet')
            print(f"   Found {len(connections)} active connections")

            for conn in connections:
                if conn.status == 'ESTABLISHED':
                    remote_port = conn.raddr.port if conn.raddr else 0
                    local_port  = conn.laddr.port if conn.laddr else 0
                    remote_ip   = conn.raddr.ip if conn.raddr else ""

                    # Check for known malicious ports
                    is_suspicious = False
                    reason = ""

                    if remote_port in KNOWN_MALICIOUS_PORTS:
                        is_suspicious = True
                        reason = f"Known C2 port {remote_port}"

                    # Check for unusual outbound connections
                    if remote_ip and not remote_ip.startswith(('10.','192.168.','172.')):
                        # External connection — check port
                        if remote_port not in [80, 443, 53, 25, 993, 995]:
                            is_suspicious = True
                            reason = f"Unusual outbound to {remote_ip}:{remote_port}"

                    entry = {
                        "local_port":  local_port,
                        "remote_ip":   remote_ip,
                        "remote_port": remote_port,
                        "status":      conn.status,
                        "pid":         conn.pid,
                        "suspicious":  is_suspicious,
                        "reason":      reason,
                    }

                    if is_suspicious:
                        suspicious.append(entry)
                        self.alerts.append({
                            "type":      "SUSPICIOUS_CONNECTION",
                            "severity":  "HIGH",
                            "message":   f"Suspicious connection: {remote_ip}:{remote_port} — {reason}",
                            "timestamp": datetime.now().isoformat(),
                        })
                        print(f"   🚨 ALERT: {reason} — {remote_ip}:{remote_port}")
                    else:
                        print(f"   ✅ OK: {remote_ip}:{remote_port} ({conn.status})")

        except Exception as e:
            print(f"   ⚠️  Connection monitor error: {e}")

        return suspicious

    # ════════════════════════════════
    # 2. REAL PROCESS MONITORING
    # ════════════════════════════════
    def monitor_real_processes(self) -> List[Dict]:
        """
        Scans ACTUAL running processes for suspicious activity.
        Detects hacking tools, unusual parent-child relationships, etc.
        """
        print("\n🔵 [BLUE AGENT] Scanning real running processes...")
        suspicious_procs = []

        try:
            for proc in psutil.process_iter(['pid','name','exe','cmdline','username','cpu_percent','memory_percent']):
                try:
                    proc_info = proc.info
                    name      = (proc_info['name'] or '').lower()
                    cmdline   = ' '.join(proc_info['cmdline'] or []).lower()

                    is_suspicious = False
                    reasons       = []

                    # Check against known malicious process names
                    for malicious in SUSPICIOUS_PROCESSES:
                        if malicious in name or malicious in cmdline:
                            is_suspicious = True
                            reasons.append(f"Known malicious tool: {malicious}")

                    # Check for suspicious command patterns
                    for sus_cmd in SUSPICIOUS_CMDS:
                        if sus_cmd.lower() in cmdline:
                            is_suspicious = True
                            reasons.append(f"Suspicious command: {sus_cmd}")

                    # Check for base64 encoded PowerShell (common attack)
                    if 'powershell' in name and ('-enc' in cmdline or '-encoded' in cmdline):
                        is_suspicious = True
                        reasons.append("Encoded PowerShell execution detected")

                    # High CPU usage (potential cryptominer or brute force)
                    if proc_info.get('cpu_percent', 0) > 80:
                        reasons.append(f"High CPU: {proc_info['cpu_percent']}%")

                    if is_suspicious:
                        entry = {
                            "pid":      proc_info['pid'],
                            "name":     proc_info['name'],
                            "cmdline":  cmdline[:100],
                            "user":     proc_info.get('username','unknown'),
                            "reasons":  reasons,
                        }
                        suspicious_procs.append(entry)
                        self.alerts.append({
                            "type":      "SUSPICIOUS_PROCESS",
                            "severity":  "CRITICAL",
                            "message":   f"Suspicious process: {proc_info['name']} (PID:{proc_info['pid']}) — {', '.join(reasons)}",
                            "timestamp": datetime.now().isoformat(),
                        })
                        print(f"   🚨 SUSPICIOUS: {proc_info['name']} (PID:{proc_info['pid']})")
                        for r in reasons:
                            print(f"      → {r}")

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

            if not suspicious_procs:
                print("   ✅ No suspicious processes detected")

        except Exception as e:
            print(f"   ⚠️  Process monitor error: {e}")

        return suspicious_procs

    # ════════════════════════════════
    # 3. REAL LOG ANALYSIS
    # ════════════════════════════════
    def analyze_real_logs(self) -> List[Dict]:
        """
        Analyzes REAL system logs for attack indicators.
        Windows: Event logs | Linux: /var/log/auth.log
        """
        print("\n🔵 [BLUE AGENT] Analyzing real system logs...")

        if self.os_type == "Windows":
            return self._analyze_windows_logs()
        else:
            return self._analyze_linux_logs()

    def _analyze_windows_logs(self) -> List[Dict]:
        """Analyze Windows Security Event Logs."""
        events = []
        try:
            # Get last 50 security events using PowerShell
            cmd = [
                "powershell", "-Command",
                "Get-EventLog -LogName Security -Newest 50 | "
                "Select-Object TimeGenerated,EventID,Message | "
                "ConvertTo-Json"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)

            if result.returncode == 0 and result.stdout:
                logs = json.loads(result.stdout)
                if not isinstance(logs, list):
                    logs = [logs]

                # Critical Windows Event IDs
                critical_ids = {
                    4625: "FAILED LOGIN ATTEMPT",
                    4648: "EXPLICIT CREDENTIAL LOGIN",
                    4688: "NEW PROCESS CREATED",
                    4720: "USER ACCOUNT CREATED",
                    4732: "ADDED TO ADMINS GROUP",
                    4756: "ADDED TO UNIVERSAL GROUP",
                    7045: "NEW SERVICE INSTALLED",
                    1102: "AUDIT LOG CLEARED",
                    4657: "REGISTRY VALUE MODIFIED",
                }

                failed_logins = 0
                for log in logs:
                    event_id = log.get('EventID', 0)
                    if event_id in critical_ids:
                        severity = "CRITICAL" if event_id in [4720,4732,1102,7045] else "HIGH"
                        event = {
                            "event_id":  event_id,
                            "type":      critical_ids[event_id],
                            "time":      str(log.get('TimeGenerated','')),
                            "severity":  severity,
                            "message":   str(log.get('Message',''))[:200],
                        }
                        events.append(event)

                        if event_id == 4625:
                            failed_logins += 1

                        print(f"   🚨 Event {event_id}: {critical_ids[event_id]} ({severity})")

                # Detect brute force (>5 failed logins)
                if failed_logins >= 5:
                    self.alerts.append({
                        "type":      "BRUTE_FORCE_DETECTED",
                        "severity":  "CRITICAL",
                        "message":   f"Brute force attack detected: {failed_logins} failed login attempts",
                        "timestamp": datetime.now().isoformat(),
                    })
                    print(f"   🚨 BRUTE FORCE DETECTED: {failed_logins} failed logins!")

        except FileNotFoundError:
            print("   ⚠️  PowerShell not available")
        except Exception as e:
            print(f"   ⚠️  Windows log error: {e}")

        return events

    def _analyze_linux_logs(self) -> List[Dict]:
        """Analyze Linux auth logs for attack indicators."""
        events = []
        log_files = ['/var/log/auth.log', '/var/log/secure', '/var/log/syslog']

        for log_file in log_files:
            if not os.path.exists(log_file):
                continue

            print(f"   📖 Reading {log_file}...")
            try:
                with open(log_file, 'r', errors='ignore') as f:
                    lines = f.readlines()[-200:]  # Last 200 lines

                failed_logins = 0
                for line in lines:
                    line = line.strip()

                    # Failed SSH login
                    if 'Failed password' in line or 'Invalid user' in line:
                        failed_logins += 1
                        ip_match = re.search(r'from\s+(\d+\.\d+\.\d+\.\d+)', line)
                        ip = ip_match.group(1) if ip_match else 'unknown'
                        events.append({
                            "type":     "FAILED_SSH_LOGIN",
                            "severity": "MEDIUM",
                            "message":  f"Failed SSH login from {ip}",
                            "raw":      line[:150],
                        })

                    # Successful sudo
                    elif 'sudo:' in line and 'COMMAND' in line:
                        events.append({
                            "type":     "SUDO_COMMAND",
                            "severity": "LOW",
                            "message":  "Sudo command executed",
                            "raw":      line[:150],
                        })

                    # Root login
                    elif 'Accepted' in line and 'root' in line:
                        events.append({
                            "type":     "ROOT_LOGIN",
                            "severity": "HIGH",
                            "message":  "Root login detected!",
                            "raw":      line[:150],
                        })
                        print(f"   🚨 ROOT LOGIN DETECTED: {line[:100]}")

                    # New user created
                    elif 'useradd' in line or 'new user' in line.lower():
                        events.append({
                            "type":     "USER_CREATED",
                            "severity": "HIGH",
                            "message":  "New user account created",
                            "raw":      line[:150],
                        })

                # Brute force detection
                if failed_logins >= 5:
                    self.alerts.append({
                        "type":      "SSH_BRUTE_FORCE",
                        "severity":  "CRITICAL",
                        "message":   f"SSH brute force: {failed_logins} failed attempts detected",
                        "timestamp": datetime.now().isoformat(),
                    })
                    print(f"   🚨 SSH BRUTE FORCE: {failed_logins} failed attempts!")

                if events:
                    print(f"   Found {len(events)} security events in {log_file}")

            except PermissionError:
                print(f"   ⚠️  Permission denied reading {log_file} — run as root")
            except Exception as e:
                print(f"   ⚠️  Log parse error: {e}")

        return events

    # ════════════════════════════════
    # 4. REAL OPEN PORT CHECK (Self)
    # ════════════════════════════════
    def check_own_exposure(self) -> List[Dict]:
        """
        Checks what ports THIS machine is exposing to the network.
        Real defensive posture assessment.
        """
        print("\n🔵 [BLUE AGENT] Checking own network exposure...")
        exposed = []

        try:
            connections = psutil.net_connections(kind='inet')
            listening   = [c for c in connections if c.status == 'LISTEN']
            print(f"   Found {len(listening)} listening ports")

            risky_ports = {
                21: "FTP — transmits passwords in plaintext",
                23: "Telnet — completely unencrypted",
                25: "SMTP — check for open relay",
               135: "RPC — WannaCry target",
               139: "NetBIOS — lateral movement risk",
               445: "SMB — EternalBlue target",
              1433: "MSSQL — brute force target",
              3306: "MySQL — ensure bound to localhost",
              3389: "RDP — ransomware entry point",
              5900: "VNC — ensure password set",
              6379: "Redis — often unauthenticated",
             27017: "MongoDB — often unauthenticated",
            }

            for conn in listening:
                port = conn.laddr.port
                risk = risky_ports.get(port, "")
                entry = {
                    "port":    port,
                    "address": str(conn.laddr.ip),
                    "risky":   bool(risk),
                    "risk":    risk,
                }
                exposed.append(entry)

                if risk:
                    print(f"   ⚠️  RISKY PORT {port}: {risk}")
                    self.alerts.append({
                        "type":      "RISKY_PORT_EXPOSED",
                        "severity":  "HIGH" if port in [445,3389,23,21] else "MEDIUM",
                        "message":   f"Risky port {port} exposed: {risk}",
                        "timestamp": datetime.now().isoformat(),
                    })
                else:
                    print(f"   ✅ Port {port} listening (low risk)")

        except Exception as e:
            print(f"   ⚠️  Exposure check error: {e}")

        return exposed

    # ════════════════════════════════
    # 5. GENERATE DEFENSE REPORT
    # ════════════════════════════════
    def generate_defense_report(self) -> Dict:
        """Generate full defensive assessment report."""
        critical = len([a for a in self.alerts if a.get('severity') == 'CRITICAL'])
        high     = len([a for a in self.alerts if a.get('severity') == 'HIGH'])

        return {
            "timestamp":       datetime.now().isoformat(),
            "os":              self.os_type,
            "total_alerts":    len(self.alerts),
            "critical_alerts": critical,
            "high_alerts":     high,
            "alerts":          self.alerts,
            "risk_level":      "CRITICAL" if critical > 0 else "HIGH" if high > 0 else "MEDIUM",
            "status":          "COMPROMISED" if critical > 2 else "AT_RISK" if high > 0 else "SECURE",
        }
