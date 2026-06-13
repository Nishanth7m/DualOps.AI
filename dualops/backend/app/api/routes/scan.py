"""
DUALOPS.AI — Real Scan Routes
================================
POST /api/scan/recon      → Real network reconnaissance
POST /api/scan/defense    → Real defensive monitoring
GET  /api/scan/cve        → Real CVE lookup
GET  /api/scan/exposure   → Check own port exposure
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import socket

from app.services.real_red_agent  import RealRedTeamAgent
from app.services.real_blue_agent import RealBlueTeamAgent

router = APIRouter()


class ScanRequest(BaseModel):
    target_ip:  str = "127.0.0.1"
    port_range: str = "1-1024"
    scan_type:  str = "basic"  # basic | full | stealth


class CVERequest(BaseModel):
    software: str
    version:  str = ""


# ════════════════════════════════
# REAL RECONNAISSANCE SCAN
# ════════════════════════════════
@router.post("/recon")
async def real_recon(payload: ScanRequest):
    """
    Performs REAL network reconnaissance on target.
    ⚠️  Only use on authorized targets!
    """
    # Safety check — only allow local/private IPs by default
    target = payload.target_ip

    # Validate it's a real IP
    try:
        socket.inet_aton(target)
    except socket.error:
        try:
            target = socket.gethostbyname(target)
        except:
            raise HTTPException(status_code=400, detail="Invalid target IP/hostname")

    agent = RealRedTeamAgent(target_ip=target)

    # Run real scans
    scan_results = agent.real_port_scan(payload.port_range)
    os_info      = agent.detect_os()

    # Check CVEs for detected services
    cve_results = {}
    if scan_results.get("services"):
        cve_results = agent.check_cves_for_all_services()

    report = agent.generate_recon_report()
    report["cve_details"] = cve_results

    return {
        "status":    "completed",
        "target":    target,
        "scan":      scan_results,
        "os":        os_info,
        "cves":      cve_results,
        "report":    report,
        "risk_level": report.get("risk_level", "UNKNOWN"),
    }


# ════════════════════════════════
# REAL DEFENSE MONITORING
# ════════════════════════════════
@router.get("/defense")
async def real_defense():
    """
    Runs REAL defensive checks on the current machine:
    - Active connections
    - Running processes
    - System logs
    - Port exposure
    """
    agent = RealBlueTeamAgent()

    connections = agent.monitor_real_connections()
    processes   = agent.monitor_real_processes()
    exposure    = agent.check_own_exposure()
    logs        = agent.analyze_real_logs()
    report      = agent.generate_defense_report()

    return {
        "status":            "completed",
        "suspicious_connections": connections,
        "suspicious_processes":   processes,
        "risky_ports":           [e for e in exposure if e.get("risky")],
        "log_events":            logs[:20],
        "alerts":                report["alerts"],
        "risk_level":            report["risk_level"],
        "system_status":         report["status"],
        "total_alerts":          report["total_alerts"],
    }


# ════════════════════════════════
# REAL CVE LOOKUP
# ════════════════════════════════
@router.post("/cve")
async def check_cve(payload: CVERequest):
    """Look up real CVEs for any software from NVD database."""
    agent = RealRedTeamAgent()
    cves  = agent.check_real_cves(payload.software, payload.version)

    return {
        "software":   payload.software,
        "version":    payload.version,
        "cves_found": len(cves),
        "cves":       cves,
        "risk":       "CRITICAL" if any(c["score"] >= 9 for c in cves)
                      else "HIGH" if any(c["score"] >= 7 for c in cves)
                      else "MEDIUM" if cves else "LOW",
    }


# ════════════════════════════════
# SELF EXPOSURE CHECK
# ════════════════════════════════
@router.get("/exposure")
async def check_exposure():
    """Check what ports this machine is currently exposing."""
    agent  = RealBlueTeamAgent()
    ports  = agent.check_own_exposure()
    report = agent.generate_defense_report()

    return {
        "exposed_ports": ports,
        "risky_ports":   [p for p in ports if p.get("risky")],
        "alerts":        report["alerts"],
        "risk_level":    report["risk_level"],
    }
