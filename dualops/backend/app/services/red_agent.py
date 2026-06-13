"""
DUALOPS.AI — Red Team AI Agent (Attacker)
==========================================
The offensive AI agent. Uses real attack techniques from CEH v13:
- Reconnaissance → Scanning → Exploitation → Persistence → Exfiltration
Adapts strategy based on what works and what gets blocked.
"""

import random
from typing import Dict, List
from .base_agent import BaseAgent, AgentAction, AgentState, ThreatLevel


# ── ATTACK TECHNIQUE DATABASE ──
# Each technique: (name, category, base_damage, description, mitre_id)
ATTACK_TECHNIQUES = [
    # RECONNAISSANCE
    ("Port Scan (Nmap)",          "RECON",    15, "Scanning all open ports on target network",          "T1046"),
    ("OSINT Footprinting",        "RECON",    10, "Gathering intel from public sources and social media","T1593"),
    ("DNS Enumeration",           "RECON",    12, "Enumerating DNS records to map infrastructure",      "T1018"),
    ("Banner Grabbing",           "RECON",    8,  "Identifying service versions via banner responses",  "T1082"),

    # INITIAL ACCESS
    ("SQL Injection",             "EXPLOIT",  35, "Injecting malicious SQL into authentication endpoint","T1190"),
    ("Phishing Email",            "EXPLOIT",  30, "Sending crafted spear-phishing email to operator",   "T1566"),
    ("Buffer Overflow",           "EXPLOIT",  40, "Exploiting buffer overflow in kernel module",        "T1203"),
    ("Zero-Day Exploit",          "EXPLOIT",  55, "Deploying unpatched CVE-2024-9999 exploit",          "T1203"),
    ("Credential Stuffing",       "EXPLOIT",  25, "Testing breached credential pairs against auth API", "T1110"),
    ("XSS Injection",             "EXPLOIT",  20, "Cross-site scripting in web application dashboard",  "T1059"),

    # LATERAL MOVEMENT
    ("Privilege Escalation",      "LATERAL",  45, "Exploiting sudo misconfiguration for root access",   "T1068"),
    ("Pass the Hash",             "LATERAL",  38, "Reusing captured NTLM hash for lateral movement",    "T1550"),
    ("SSH Tunneling",             "LATERAL",  30, "Creating encrypted tunnel through compromised host", "T1572"),

    # PERSISTENCE
    ("Backdoor Installation",     "PERSIST",  50, "Installing persistent reverse shell on target host", "T1543"),
    ("Rootkit Deployment",        "PERSIST",  60, "Deploying kernel-level rootkit to hide presence",    "T1014"),
    ("Cron Job Hijack",           "PERSIST",  35, "Injecting malicious cron job for persistence",       "T1053"),

    # EXFILTRATION
    ("Data Exfiltration",         "EXFIL",    45, "Exfiltrating 4.1MB encrypted data via HTTPS",       "T1048"),
    ("DNS Tunneling",             "EXFIL",    40, "Covert data exfiltration using DNS queries",         "T1071"),
    ("DDoS Attack",               "DISRUPT",  35, "Launching distributed denial-of-service — 14k rps", "T1498"),
]


class RedTeamAgent(BaseAgent):
    """
    Red Team AI Agent — Offensive cyber operations.
    Learns from successful attacks and adapts to blue team defenses.
    """

    def __init__(self, agent_id: str, name: str = "RED-ALPHA", skill_level: int = 60):
        super().__init__(agent_id, name, skill_level)
        self.phase           = "RECON"      # Attack phase progression
        self.persistence     = 0            # How entrenched in target (0-100)
        self.stealth         = 100          # How hidden (drops when detected)
        self.techniques_used: List[str] = []

    def decide_action(self, context: Dict) -> str:
        """
        AI decision engine for attack selection.
        Logic:
        1. Avoid known-blocked techniques
        2. Prefer techniques that worked before
        3. Progress through attack phases (RECON → EXPLOIT → PERSIST → EXFIL)
        4. Adapt based on blue team strength
        """
        blue_health   = context.get("blue_health", 100)
        blue_strength = context.get("blue_defense_score", 50)
        round_number  = context.get("round", 1)

        # Phase progression based on persistence
        if self.persistence >= 70:
            self.phase = "EXFIL"
        elif self.persistence >= 40:
            self.phase = "PERSIST"
        elif round_number > 3:
            self.phase = "EXPLOIT"
        else:
            self.phase = "RECON"

        # Get available techniques for current phase
        phase_techniques = [
            t for t in ATTACK_TECHNIQUES
            if t[1] == self.phase or (self.phase == "EXPLOIT" and t[1] in ["EXPLOIT", "LATERAL"])
        ]

        if not phase_techniques:
            phase_techniques = ATTACK_TECHNIQUES

        # Filter out known failures (AI learning)
        available = [
            t for t in phase_techniques
            if not self.memory.is_known_failure(t[0])
        ]

        if not available:
            # All known techniques failed — try random
            available = phase_techniques
            self.memory.failed_actions.clear()  # Reset and retry

        # Prefer previously successful techniques
        successful = [t for t in available if t[0] in self.memory.successful_actions]
        if successful and random.random() < 0.4:
            chosen = random.choice(successful)
        else:
            # Weight higher damage techniques more when blue is weak
            if blue_health < 40:
                high_damage = [t for t in available if t[2] >= 40]
                chosen = random.choice(high_damage) if high_damage else random.choice(available)
            else:
                chosen = random.choice(available)

        return chosen[0]

    def execute_action(self, action_name: str, context: Dict) -> AgentAction:
        """
        Execute attack technique.
        Success probability based on: skill_level vs blue defense, stealth, energy.
        """
        # Find technique
        technique = next((t for t in ATTACK_TECHNIQUES if t[0] == action_name), None)
        if not technique:
            technique = random.choice(ATTACK_TECHNIQUES)

        name, category, base_damage, description, mitre_id = technique

        # Calculate success probability
        blue_defense  = context.get("blue_defense_score", 50)
        skill_bonus   = (self.skill_level - 50) / 100    # -0.5 to +0.5
        stealth_bonus = (self.stealth / 100) * 0.2
        base_prob     = 0.55 + skill_bonus + stealth_bonus
        success_prob  = max(0.15, min(0.90, base_prob - (blue_defense / 200)))

        success = random.random() < success_prob

        # Calculate actual damage
        if success:
            variance      = random.uniform(0.7, 1.3)
            actual_damage = int(base_damage * variance * (self.skill_level / 80))
            actual_damage = max(5, min(actual_damage, 80))
            self.persistence = min(100, self.persistence + random.randint(5, 15))
            self.state = AgentState.ATTACKING
            # Stealth decreases as we make moves
            self.stealth = max(0, self.stealth - random.randint(3, 10))
        else:
            actual_damage = 0
            self.stealth  = max(0, self.stealth - random.randint(8, 20))
            self.state    = AgentState.EVADING

        self.techniques_used.append(name)

        action = AgentAction(
            name=name,
            category=category,
            success=success,
            damage=actual_damage,
            description=f"[MITRE {mitre_id}] {description}",
        )

        self.learn_from_action(action)
        return action

    def get_status(self) -> Dict:
        status = super().get_status()
        status.update({
            "team":        "RED",
            "phase":       self.phase,
            "persistence": self.persistence,
            "stealth":     self.stealth,
        })
        return status
