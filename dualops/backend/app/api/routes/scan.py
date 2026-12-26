"""
DUALOPS.AI — Real Scan Routes
================================
POST /api/scan/recon      → Real network reconnaissance
POST /api/scan/defense    → Real defensive monitoring
GET  /api/scan/cve        → Real CVE lookup
GET  /api/scan/exposure   → Check own port exposure

Every route here requires a logged-in operator. Recon scans are also limited
to the addresses listed in SCAN_ALLOWED_TARGETS.
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import ipaddress
import re
import socket

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.services.real_red_agent  import RealRedTeamAgent
from app.services.real_blue_agent import RealBlueTeamAgent

router = APIRouter(dependencies=[Depends(get_current_user)])


def parse_allowed_targets(value: str) -> list[ipaddress.IPv4Network]:
    """Turn "127.0.0.1, 192.168.50.0/24" into a list of networks."""
    return [ipaddress.IPv4Network(entry.strip()) for entry in value.split(",") if entry.strip()]


# Parsed at startup, so a typo in the setting stops the app instead of
# silently allowing the wrong targets.
ALLOWED_NETWORKS = parse_allowed_targets(settings.SCAN_ALLOWED_TARGETS)
MAX_PORTS_PER_SCAN = 1024
PORT_RANGE_RE = re.compile(r"[0-9]{1,5}(-[0-9]{1,5})?(,[0-9]{1,5}(-[0-9]{1,5})?)*")


def resolve_allowed_target(target: str) -> str:
    """Return the IPv4 address to scan, or raise if it is not on the allow-list."""
    try:
        # Strict parsing: socket.inet_aton accepts trailing text such as
        # "127.0.0.1 --script=x", which nmap would read as extra options.
        address = ipaddress.IPv4Address(target)
    except ValueError:
        try:
            address = ipaddress.IPv4Address(socket.gethostbyname(target))
        except (OSError, UnicodeError):
            raise HTTPException(status_code=400, detail="Invalid target IP/hostname")

    if not any(address in network for network in ALLOWED_NETWORKS):
        raise HTTPException(
            status_code=403,
            detail="Target is not on the list of addresses this server may scan",
        )
    # Scan the checked address, not the hostname, so DNS can't change in between.
    return str(address)


def validate_port_range(port_range: str) -> str:
    """Accept only port lists such as "80" or "22,80,8000-8100"."""
    if not PORT_RANGE_RE.fullmatch(port_range):
        raise HTTPException(status_code=400, detail="Invalid port range")

    total = 0
    for part in port_range.split(","):
        first, _, last = part.partition("-")
        start, end = int(first), int(last or first)
        if not 1 <= start <= end <= 65535:
            raise HTTPException(status_code=400, detail="Invalid port range")
        total += end - start + 1

    if total > MAX_PORTS_PER_SCAN:
        raise HTTPException(
            status_code=400,
            detail=f"Too many ports: the limit is {MAX_PORTS_PER_SCAN} per scan",
        )
    return port_range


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
    target     = resolve_allowed_target(payload.target_ip)
    port_range = validate_port_range(payload.port_range)

    agent = RealRedTeamAgent(target_ip=target)

    # Run real scans
    scan_results = agent.real_port_scan(port_range)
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
