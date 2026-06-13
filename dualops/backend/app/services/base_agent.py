"""
DUALOPS.AI — Base AI Agent
===========================
Foundation class for all AI agents (Red + Blue Team).
Every agent has: memory, decision engine, action executor, learning loop.
"""

import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum


class AgentState(str, Enum):
    IDLE       = "idle"
    SCANNING   = "scanning"
    ATTACKING  = "attacking"
    DEFENDING  = "defending"
    EVADING    = "evading"
    LEARNING   = "learning"
    EXHAUSTED  = "exhausted"


class ThreatLevel(str, Enum):
    LOW      = "low"
    MEDIUM   = "medium"
    HIGH     = "high"
    CRITICAL = "critical"


@dataclass
class AgentMemory:
    """Stores what the agent has learned during the session."""
    successful_actions:   List[str] = field(default_factory=list)
    failed_actions:       List[str] = field(default_factory=list)
    discovered_targets:   List[str] = field(default_factory=list)
    blocked_techniques:   List[str] = field(default_factory=list)
    session_start:        datetime  = field(default_factory=datetime.utcnow)

    def remember_success(self, action: str):
        if action not in self.successful_actions:
            self.successful_actions.append(action)

    def remember_failure(self, action: str):
        if action not in self.failed_actions:
            self.failed_actions.append(action)

    def is_known_failure(self, action: str) -> bool:
        return action in self.failed_actions


@dataclass
class AgentAction:
    """Represents a single action taken by an agent."""
    name:        str
    category:    str
    success:     bool
    damage:      int        # 0-100 damage/defense score
    description: str
    timestamp:   datetime = field(default_factory=datetime.utcnow)
    mitigated:   bool = False


class BaseAgent(ABC):
    """
    Abstract base class for all DUALOPS.AI agents.
    Both RedTeamAgent and BlueTeamAgent inherit from this.
    """

    def __init__(self, agent_id: str, name: str, skill_level: int = 50):
        self.agent_id    = agent_id
        self.name        = name
        self.skill_level = max(1, min(100, skill_level))  # 1-100
        self.state       = AgentState.IDLE
        self.memory      = AgentMemory()
        self.health      = 100   # 0-100, drops when attacked
        self.energy      = 100   # 0-100, depletes with actions
        self.score       = 0
        self.action_log: List[AgentAction] = []

    @abstractmethod
    def decide_action(self, context: Dict) -> str:
        """AI decision engine — choose next action based on context."""
        pass

    @abstractmethod
    def execute_action(self, action_name: str, context: Dict) -> AgentAction:
        """Execute the chosen action and return result."""
        pass

    def learn_from_action(self, action: AgentAction):
        """Update memory based on action outcome — simple reinforcement."""
        if action.success:
            self.memory.remember_success(action.name)
            self.score += action.damage
        else:
            self.memory.remember_failure(action.name)

        self.action_log.append(action)

        # Deplete energy
        self.energy = max(0, self.energy - random.randint(5, 15))
        if self.energy < 10:
            self.state = AgentState.EXHAUSTED

    def recover_energy(self):
        """Recover some energy between rounds."""
        self.energy = min(100, self.energy + random.randint(10, 25))
        if self.energy > 20:
            self.state = AgentState.IDLE

    def take_damage(self, amount: int):
        """Agent takes damage from opponent."""
        self.health = max(0, self.health - amount)

    def is_alive(self) -> bool:
        return self.health > 0 and self.energy > 0

    def get_status(self) -> Dict:
        return {
            "agent_id":    self.agent_id,
            "name":        self.name,
            "state":       self.state,
            "health":      self.health,
            "energy":      self.energy,
            "score":       self.score,
            "skill_level": self.skill_level,
            "actions_taken": len(self.action_log),
        }
