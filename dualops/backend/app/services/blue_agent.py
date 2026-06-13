"""
DUALOPS.AI — Blue Team AI Agent (Defender)
===========================================
The defensive AI agent. Uses real defense techniques:
- Detection → Analysis → Containment → Eradication → Recovery
Learns attack patterns and builds better defenses over time.
"""

import random
from typing import Dict, List
from .base_agent import BaseAgent, AgentAction, AgentState


# ── DEFENSE TECHNIQUE DATABASE ──
DEFENSE_TECHNIQUES = [
    # DETECTION
    ("IDS Alert Triggered",       "DETECT",  20, "Intrusion Detection System flagged anomalous traffic"),
    ("SIEM Correlation Rule",     "DETECT",  25, "SIEM correlated 3 events into high-priority alert"),
    ("Honeypot Trap Sprung",      "DETECT",  30, "Attacker accessed honeypot — IP logged and tracked"),
    ("Behavioral Analysis",       "DETECT",  22, "ML model detected abnormal process execution pattern"),
    ("Log Analysis Alert",        "DETECT",  18, "Automated log parser found suspicious sudo commands"),

    # BLOCKING
    ("Firewall Rule Applied",     "BLOCK",   35, "Dynamic firewall rule blocking attacker IP range"),
    ("WAF Signature Updated",     "BLOCK",   30, "Web Application Firewall blocking SQLi/XSS patterns"),
    ("Rate Limiting Enforced",    "BLOCK",   25, "API rate limiting activated — 429 responses sent"),
    ("IP Blacklist Updated",      "BLOCK",   28, "Malicious IP added to threat intelligence blacklist"),
    ("2FA Challenge Issued",      "BLOCK",   32, "Multi-factor authentication challenge blocking access"),

    # CONTAINMENT
    ("Network Segmentation",      "CONTAIN", 40, "Isolating compromised subnet from rest of network"),
    ("Process Kill Signal",       "CONTAIN", 35, "Terminating malicious process — PID 31337 killed"),
    ("Node Quarantine",           "CONTAIN", 45, "Infected node quarantined from production network"),
    ("Account Lockout",           "CONTAIN", 30, "Operator account locked after 5 failed attempts"),
    ("Session Invalidation",      "CONTAIN", 28, "All active sessions invalidated — forced re-auth"),

    # ERADICATION
    ("Malware Removal",           "ERADICATE",50,"Automated removal of detected malware payload"),
    ("Rootkit Scanner",           "ERADICATE",55,"Deep scan identified and removed kernel rootkit"),
    ("Vulnerability Patched",     "ERADICATE",45,"Zero-day CVE-2024-1337 emergency patch deployed"),
    ("Credential Reset",          "ERADICATE",40,"Compromised credentials rotated across all services"),

    # RECOVERY
    ("System Restore Point",      "RECOVER", 35, "Rolling back system to last known-good snapshot"),
    ("Backup Restoration",        "RECOVER", 40, "Restoring from encrypted backup — 0 data lost"),
    ("Threat Intel Update",       "RECOVER", 25, "Pushing new IOCs to all detection systems"),
]

# Map attack categories to best defense responses
COUNTER_TACTICS = {
    "RECON":    ["IDS Alert Triggered", "Firewall Rule Applied", "Honeypot Trap Sprung"],
    "EXPLOIT":  ["WAF Signature Updated", "2FA Challenge Issued", "Vulnerability Patched"],
    "LATERAL":  ["Network Segmentation", "Node Quarantine", "Account Lockout"],
    "PERSIST":  ["Rootkit Scanner", "Malware Removal", "Process Kill Signal"],
    "EXFIL":    ["Network Segmentation", "Firewall Rule Applied", "SIEM Correlation Rule"],
    "DISRUPT":  ["Rate Limiting Enforced", "IP Blacklist Updated", "Firewall Rule Applied"],
}


class BlueTeamAgent(BaseAgent):
    """
    Blue Team AI Agent — Defensive cyber operations.
    Learns attack patterns and deploys targeted countermeasures.
    """

    def __init__(self, agent_id: str, name: str = "BLUE-SENTINEL", skill_level: int = 55):
        super().__init__(agent_id, name, skill_level)
        self.defense_score  = 50      # 0-100, increases with successful defenses
        self.threat_level   = "LOW"
        self.patches_applied: List[str] = []
        self.known_attack_patterns: List[str] = []

    def detect_attack(self, attack_category: str):
        """Learn the attack pattern being used."""
        if attack_category not in self.known_attack_patterns:
            self.known_attack_patterns.append(attack_category)
            # Defense score improves as we learn more patterns
            self.defense_score = min(100, self.defense_score + 3)

        # Update threat level
        pattern_count = len(self.known_attack_patterns)
        if pattern_count >= 5:
            self.threat_level = "CRITICAL"
        elif pattern_count >= 3:
            self.threat_level = "HIGH"
        elif pattern_count >= 2:
            self.threat_level = "MEDIUM"

    def decide_action(self, context: Dict) -> str:
        """
        AI decision engine for defense selection.
        Logic:
        1. If we know the attack type → use targeted countermeasure
        2. If attacker is persistent → escalate to containment
        3. If recovering → focus on eradication
        4. Always learn and adapt
        """
        last_attack_category = context.get("last_attack_category", "RECON")
        red_persistence      = context.get("red_persistence", 0)
        red_stealth          = context.get("red_stealth", 100)
        round_number         = context.get("round", 1)

        self.detect_attack(last_attack_category)

        # Targeted countermeasure if we know the attack
        if last_attack_category in COUNTER_TACTICS:
            counters   = COUNTER_TACTICS[last_attack_category]
            available  = [c for c in counters if not self.memory.is_known_failure(c)]
            if available:
                # Use best counter (prefer ones that worked before)
                successful = [c for c in available if c in self.memory.successful_actions]
                if successful:
                    return random.choice(successful)
                return random.choice(available)

        # If attacker deeply persistent → containment
        if red_persistence > 60:
            contain = [t for t in DEFENSE_TECHNIQUES if t[1] == "CONTAIN"]
            if contain:
                return random.choice(contain)[0]

        # If low stealth (attacker detected) → eradicate
        if red_stealth < 30:
            eradicate = [t for t in DEFENSE_TECHNIQUES if t[1] == "ERADICATE"]
            if eradicate:
                return random.choice(eradicate)[0]

        # Default: use any non-failed technique
        available = [
            t for t in DEFENSE_TECHNIQUES
            if not self.memory.is_known_failure(t[0])
        ]
        if not available:
            available = DEFENSE_TECHNIQUES

        # Weight by defense score
        high_value = [t for t in available if t[2] >= 35]
        chosen = random.choice(high_value) if high_value else random.choice(available)
        return chosen[0]

    def execute_action(self, action_name: str, context: Dict) -> AgentAction:
        """
        Execute defense technique.
        Success probability based on: skill_level, defense_score, threat awareness.
        """
        # Find technique
        technique = next((t for t in DEFENSE_TECHNIQUES if t[0] == action_name), None)
        if not technique:
            technique = random.choice(DEFENSE_TECHNIQUES)

        name, category, base_effectiveness, description = technique

        # Calculate success probability
        skill_bonus    = (self.skill_level - 50) / 100
        defense_bonus  = (self.defense_score / 100) * 0.3
        pattern_bonus  = len(self.known_attack_patterns) * 0.02
        base_prob      = 0.60 + skill_bonus + defense_bonus + pattern_bonus
        success_prob   = max(0.25, min(0.95, base_prob))

        success = random.random() < success_prob

        if success:
            variance            = random.uniform(0.8, 1.2)
            effectiveness       = int(base_effectiveness * variance * (self.skill_level / 75))
            effectiveness       = max(5, min(effectiveness, 75))
            self.defense_score  = min(100, self.defense_score + random.randint(2, 6))
            self.state          = AgentState.DEFENDING
        else:
            effectiveness = 0
            self.defense_score = max(0, self.defense_score - random.randint(2, 5))
            self.state = AgentState.IDLE

        action = AgentAction(
            name=name,
            category=category,
            success=success,
            damage=effectiveness,
            description=description,
        )

        self.learn_from_action(action)
        return action

    def get_status(self) -> Dict:
        status = super().get_status()
        status.update({
            "team":          "BLUE",
            "defense_score": self.defense_score,
            "threat_level":  self.threat_level,
            "patterns_known": len(self.known_attack_patterns),
        })
        return status
