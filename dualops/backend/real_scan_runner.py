"""
DUALOPS.AI — Real Scan Runner
================================
Run this script directly to test real scanning:
    python real_scan_runner.py

No backend needed — runs standalone!

Install first:
    pip install python-nmap psutil requests
    # Windows nmap binary: https://nmap.org/download.html
"""

import sys
import json
from datetime import datetime

print("""
╔══════════════════════════════════════════════╗
║         DUALOPS.AI — REAL SCAN ENGINE        ║
║     Two AI Forces. One Battlefield.          ║
╚══════════════════════════════════════════════╝
⚠️  LEGAL: Only scan networks you own or have
    written permission to test!
""")

# ── CHECK DEPENDENCIES ──
missing = []
try:
    import psutil
except ImportError:
    missing.append("psutil")

try:
    import requests
except ImportError:
    missing.append("requests")

if missing:
    print(f"❌ Missing packages: {', '.join(missing)}")
    print(f"   Run: pip install {' '.join(missing)}")
    print()

# ── IMPORT AGENTS ──
try:
    from app.services.real_red_agent  import RealRedTeamAgent
    from app.services.real_blue_agent import RealBlueTeamAgent
except ImportError:
    # Direct import if running from services folder
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    try:
        from services.real_red_agent  import RealRedTeamAgent
        from services.real_blue_agent import RealBlueTeamAgent
    except:
        print("❌ Could not import agents. Run from the backend folder.")
        sys.exit(1)


def run_full_scan(target="127.0.0.1"):
    print(f"\n{'='*50}")
    print(f"  🔴 RED TEAM — RECONNAISSANCE on {target}")
    print(f"{'='*50}")

    red = RealRedTeamAgent(target_ip=target)

    # 1. Port scan
    scan = red.real_port_scan("1-1024")

    # 2. OS detection
    os_info = red.detect_os()

    # 3. CVE check for detected services
    print(f"\n🔴 Checking CVEs for {len(red.services)} detected services...")
    all_cves = red.check_cves_for_all_services()

    # 4. Red report
    red_report = red.generate_recon_report()

    print(f"\n{'='*50}")
    print(f"  🔵 BLUE TEAM — DEFENSIVE ANALYSIS")
    print(f"{'='*50}")

    blue = RealBlueTeamAgent()

    # 5. Real connection monitoring
    blue.monitor_real_connections()

    # 6. Process monitoring
    blue.monitor_real_processes()

    # 7. Log analysis
    blue.analyze_real_logs()

    # 8. Self exposure check
    blue.check_own_exposure()

    # 9. Blue report
    blue_report = blue.generate_defense_report()

    # ── FINAL REPORT ──
    print(f"\n{'='*50}")
    print(f"  📊 DUALOPS.AI BATTLE REPORT")
    print(f"{'='*50}")
    print(f"  Target:          {target}")
    print(f"  Open Ports:      {red_report['open_ports']}")
    print(f"  OS Detected:     {red_report['os'] or os_info}")
    print(f"  CVEs Found:      {red_report['cves_found']}")
    print(f"  Critical CVEs:   {len(red_report['critical_cves'])}")
    print(f"  Red Risk Level:  {red_report['risk_level']}")
    print()
    print(f"  Total Alerts:    {blue_report['total_alerts']}")
    print(f"  Critical Alerts: {blue_report['critical_alerts']}")
    print(f"  System Status:   {blue_report['status']}")
    print(f"  Blue Risk Level: {blue_report['risk_level']}")
    print()

    # Recommendations
    if red_report['recommendations']:
        print("  🔧 RECOMMENDATIONS:")
        for rec in red_report['recommendations']:
            print(f"     → {rec}")

    # Save report to JSON
    full_report = {
        "timestamp":   datetime.now().isoformat(),
        "target":      target,
        "red_report":  red_report,
        "blue_report": blue_report,
        "cves":        all_cves,
    }

    filename = f"dualops-real-scan-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(full_report, f, indent=2, default=str)

    print(f"\n  📄 Full report saved to: {filename}")
    print(f"{'='*50}\n")

    return full_report


if __name__ == "__main__":
    # Get target from command line or use localhost
    target = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"

    print(f"Target: {target}")
    print("Starting real scan in 3 seconds... (Ctrl+C to cancel)")

    import time
    try:
        time.sleep(3)
        run_full_scan(target)
    except KeyboardInterrupt:
        print("\n❌ Scan cancelled")
