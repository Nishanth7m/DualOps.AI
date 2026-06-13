"""
DUALOPS.AI — Report Routes
============================
POST /api/report/generate   → Generate PDF from battle data
GET  /api/report/demo       → Generate demo PDF (no auth)
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import json

from app.services.report_generator import DualOpsReportGenerator
from app.core.dependencies import get_current_user
from app.models.user import User

router   = APIRouter()
gen      = DualOpsReportGenerator()


class ReportRequest(BaseModel):
    battle_data: Dict[str, Any]


@router.post("/generate")
async def generate_report(
    payload: ReportRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate a PDF forensic report from battle data."""
    try:
        pdf_bytes = gen.generate(payload.battle_data)
        filename  = f"dualops-report-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@router.get("/demo")
async def demo_report():
    """Generate a demo PDF report — no auth required."""
    sample = {
        "battle_id":   "DEMO-2024-001",
        "winner":      "blue",
        "summary":     "BLUE TEAM WINS — BLUE-SENTINEL successfully defended all attack vectors",
        "red_score":   52,
        "blue_score":  89,
        "total_rounds": 10,
        "threat_level": "HIGH",
        "red_agent":  {"skill_level":65,"health":68,"energy":40,"score":52,"actions_taken":10,"state":"idle"},
        "blue_agent": {"skill_level":60,"health":88,"energy":58,"score":89,"actions_taken":10,"state":"idle"},
        "rounds": [
            {"round_number":1,"red_action":"Port Scan (Nmap)","red_success":False,"red_damage":0,"red_description":"[MITRE T1046] Scanning all open ports on target","blue_action":"IDS Alert Triggered","blue_success":True,"blue_defense":20,"blue_description":"IDS flagged anomalous traffic","net_damage":-20},
            {"round_number":2,"red_action":"SQL Injection","red_success":True,"red_damage":35,"red_description":"[MITRE T1190] SQL injection on /api/auth endpoint","blue_action":"WAF Signature Updated","blue_success":True,"blue_defense":28,"blue_description":"WAF blocking SQLi/XSS patterns","net_damage":7},
            {"round_number":3,"red_action":"Buffer Overflow","red_success":True,"red_damage":40,"red_description":"[MITRE T1203] Exploiting buffer overflow in kernel module","blue_action":"Network Segmentation","blue_success":True,"blue_defense":35,"blue_description":"Isolating compromised subnet from network","net_damage":5},
            {"round_number":4,"red_action":"Privilege Escalation","red_success":False,"red_damage":0,"red_description":"[MITRE T1068] Exploiting sudo misconfiguration","blue_action":"Rootkit Scanner","blue_success":True,"blue_defense":45,"blue_description":"Deep scan identified and removed rootkit","net_damage":-45},
            {"round_number":5,"red_action":"Data Exfiltration","red_success":True,"red_damage":45,"red_description":"[MITRE T1048] Exfiltrating 4.1MB encrypted data","blue_action":"Firewall Rule Applied","blue_success":False,"blue_defense":0,"blue_description":"Dynamic firewall rule failed to apply","net_damage":45},
            {"round_number":6,"red_action":"Zero-Day Exploit","red_success":False,"red_damage":0,"red_description":"[MITRE T1203] Deploying unpatched CVE-2024-9999","blue_action":"Vulnerability Patched","blue_success":True,"blue_defense":45,"blue_description":"Emergency patch deployed in 0.3s","net_damage":-45},
            {"round_number":7,"red_action":"Phishing Email","red_success":True,"red_damage":30,"red_description":"[MITRE T1566] Spear-phishing email to operator","blue_action":"SIEM Correlation Rule","blue_success":True,"blue_defense":25,"blue_description":"SIEM correlated 3 events into alert","net_damage":5},
            {"round_number":8,"red_action":"Rootkit Deployment","red_success":False,"red_damage":0,"red_description":"[MITRE T1014] Deploying kernel-level rootkit","blue_action":"Behavioral Analysis","blue_success":True,"blue_defense":22,"blue_description":"ML model detected abnormal execution","net_damage":-22},
            {"round_number":9,"red_action":"SSH Tunneling","red_success":False,"red_damage":0,"red_description":"[MITRE T1572] Creating encrypted tunnel","blue_action":"Node Quarantine","blue_success":True,"blue_defense":40,"blue_description":"Infected node quarantined from network","net_damage":-40},
            {"round_number":10,"red_action":"DNS Tunneling","red_success":True,"red_damage":40,"red_description":"[MITRE T1071] Covert exfil via DNS queries","blue_action":"IP Blacklist Updated","blue_success":True,"blue_defense":28,"blue_description":"Malicious IP added to threat intel","net_damage":12},
        ]
    }
    try:
        pdf_bytes = gen.generate(sample)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=dualops-demo-report.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
