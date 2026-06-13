"""
DUALOPS.AI — Battle Engine
============================
Orchestrates the Red Team AI vs Blue Team AI simulation.
Runs rounds, resolves combat, tracks history, determines winner.
"""

import uuid
import random
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass, field

from .red_agent  import RedTeamAgent
from .blue_agent import BlueTeamAgent


@dataclass
class BattleRound:
    """Result of a single round of combat."""
    round_number:    int
    red_action:      str
    red_success:     bool
    red_damage:      int
    red_description: str
    blue_action:     str
    blue_success:    bool
    blue_defense:    int
    blue_description:str
    net_damage:      int     # positive = red winning, negative = blue winning
    timestamp:       str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class BattleResult:
    """Complete result of a battle simulation."""
    battle_id:      str
    winner:         str          # "red", "blue", or "draw"
    total_rounds:   int
    red_score:      int
    blue_score:     int
    red_agent:      Dict
    blue_agent:     Dict
    rounds:         List[Dict]
    summary:        str
    threat_level:   str
    duration_ms:    int
    started_at:     str
    ended_at:       str


class BattleEngine:
    """
    Core battle simulation engine.
    Runs Red Team AI vs Blue Team AI in real-time rounds.
    """

    def __init__(self):
        self.active_battles: Dict[str, Dict] = {}

    def create_battle(
        self,
        red_skill:  int = 60,
        blue_skill: int = 55,
        max_rounds: int = 10,
        operator_id: Optional[str] = None,
    ) -> str:
        """Create a new battle and return battle_id."""
        battle_id  = str(uuid.uuid4())
        red_agent  = RedTeamAgent(
            agent_id    = f"red-{battle_id[:8]}",
            name        = "RED-ALPHA",
            skill_level = red_skill,
        )
        blue_agent = BlueTeamAgent(
            agent_id    = f"blue-{battle_id[:8]}",
            name        = "BLUE-SENTINEL",
            skill_level = blue_skill,
        )

        self.active_battles[battle_id] = {
            "battle_id":   battle_id,
            "red_agent":   red_agent,
            "blue_agent":  blue_agent,
            "max_rounds":  max_rounds,
            "current_round": 0,
            "rounds":      [],
            "status":      "active",
            "operator_id": operator_id,
            "started_at":  datetime.utcnow().isoformat(),
        }

        return battle_id

    def run_round(self, battle_id: str) -> Optional[BattleRound]:
        """Run a single round of combat. Returns None if battle is over."""
        battle = self.active_battles.get(battle_id)
        if not battle or battle["status"] != "active":
            return None

        red:  RedTeamAgent  = battle["red_agent"]
        blue: BlueTeamAgent = battle["blue_agent"]
        round_num = battle["current_round"] + 1

        # Build context for both agents
        red_context = {
            "round":              round_num,
            "blue_health":        blue.health,
            "blue_defense_score": blue.defense_score,
            "blue_threat_level":  blue.threat_level,
        }

        blue_context = {
            "round":                round_num,
            "red_persistence":      red.persistence,
            "red_stealth":          red.stealth,
            "last_attack_category": None,
        }

        # ── RED TEAM ATTACKS ──
        if red.is_alive() and red.state.value != "exhausted":
            red_action_name = red.decide_action(red_context)
            red_action      = red.execute_action(red_action_name, red_context)
            blue_context["last_attack_category"] = red_action.category

            # Apply damage to blue if attack succeeded
            if red_action.success:
                mitigated = random.random() < (blue.defense_score / 200)
                if mitigated:
                    red_action.mitigated = True
                    red_action.damage    = int(red_action.damage * 0.3)
                blue.take_damage(int(red_action.damage * 0.4))
        else:
            red.recover_energy()
            red_action = self._idle_action("RED", round_num)

        # ── BLUE TEAM DEFENDS ──
        if blue.is_alive():
            blue_action_name = blue.decide_action(blue_context)
            blue_action      = blue.execute_action(blue_action_name, blue_context)

            # Successful defense reduces red persistence
            if blue_action.success:
                red.persistence  = max(0, red.persistence - random.randint(5, 15))
                red.stealth      = max(0, red.stealth - random.randint(10, 20))
                red.take_damage(int(blue_action.damage * 0.3))
        else:
            blue_action = self._idle_action("BLUE", round_num)

        # Calculate net damage
        net = red_action.damage - blue_action.damage

        battle_round = BattleRound(
            round_number     = round_num,
            red_action       = red_action.name,
            red_success      = red_action.success,
            red_damage       = red_action.damage,
            red_description  = red_action.description,
            blue_action      = blue_action.name,
            blue_success     = blue_action.success,
            blue_defense     = blue_action.damage,
            blue_description = blue_action.description,
            net_damage       = net,
        )

        battle["rounds"].append(battle_round.__dict__)
        battle["current_round"] = round_num

        # Check battle end conditions
        if round_num >= battle["max_rounds"] or not red.is_alive() or not blue.is_alive():
            battle["status"] = "completed"

        return battle_round

    def run_full_battle(
        self,
        red_skill:  int = 60,
        blue_skill: int = 55,
        max_rounds: int = 10,
        operator_id: Optional[str] = None,
    ) -> BattleResult:
        """Run a complete battle from start to finish."""
        start_time = datetime.utcnow()
        battle_id  = self.create_battle(red_skill, blue_skill, max_rounds, operator_id)
        battle     = self.active_battles[battle_id]

        # Run all rounds
        for _ in range(max_rounds):
            result = self.run_round(battle_id)
            if not result or battle["status"] == "completed":
                break

        end_time = datetime.utcnow()
        red:  RedTeamAgent  = battle["red_agent"]
        blue: BlueTeamAgent = battle["blue_agent"]

        # Determine winner
        if red.score > blue.score * 1.2:
            winner = "red"
            summary = f"RED TEAM WINS — {red.name} breached defenses in {battle['current_round']} rounds"
        elif blue.score > red.score * 1.0:
            winner = "blue"
            summary = f"BLUE TEAM WINS — {blue.name} successfully defended all attack vectors"
        else:
            winner  = "draw"
            summary = f"DRAW — Evenly matched battle across {battle['current_round']} rounds"

        duration_ms = int((end_time - start_time).total_seconds() * 1000)

        return BattleResult(
            battle_id    = battle_id,
            winner       = winner,
            total_rounds = battle["current_round"],
            red_score    = red.score,
            blue_score   = blue.score,
            red_agent    = red.get_status(),
            blue_agent   = blue.get_status(),
            rounds       = battle["rounds"],
            summary      = summary,
            threat_level = blue.threat_level,
            duration_ms  = duration_ms,
            started_at   = battle["started_at"],
            ended_at     = end_time.isoformat(),
        )

    def get_battle_status(self, battle_id: str) -> Optional[Dict]:
        """Get current status of a battle."""
        battle = self.active_battles.get(battle_id)
        if not battle:
            return None
        red:  RedTeamAgent  = battle["red_agent"]
        blue: BlueTeamAgent = battle["blue_agent"]
        return {
            "battle_id":     battle_id,
            "status":        battle["status"],
            "current_round": battle["current_round"],
            "max_rounds":    battle["max_rounds"],
            "red":           red.get_status(),
            "blue":          blue.get_status(),
            "rounds":        battle["rounds"][-3:],  # last 3 rounds
        }

    def _idle_action(self, team: str, round_num: int):
        """Generate an idle/recovery action."""
        from .base_agent import AgentAction
        return AgentAction(
            name        = f"{team} TEAM RECOVERING",
            category    = "RECOVER",
            success     = False,
            damage      = 0,
            description = f"{team} agent recovering energy this round",
        )


# ── SINGLETON INSTANCE ──
battle_engine = BattleEngine()
