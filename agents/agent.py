from dataclasses import dataclass, field
from agents.actions import Action
from agents.memory import SpatialMemory
from agents.episodic_memory import EpisodicMemory
from agents.reflection import (Reflection, ReflectionEngine)

@dataclass
class Agent:
    id: int
    name: str
    x: int
    y: int

    health: float = 10.0
    energy: float = 10.0
    hunger: float = 0.0

    age: int = 0
    perception_radius: int = 3

    current_goal: str = "idle"
    current_action: Action = Action.IDLE

    utilities: dict[str, float] = field(default_factory=dict)
    last_action_success: bool = False

    decision_source: str = "None"

    world_width: int = 0
    world_height: int = 0

    memory: SpatialMemory = field(default_factory=SpatialMemory)
    visible_tiles: set[tuple[int, int]] = field(default_factory=set)

    episodic_memory: EpisodicMemory = field(default_factory=EpisodicMemory)

    reflection_engine: ReflectionEngine = field(default_factory=ReflectionEngine)
    last_reflection: Reflection | None = None
    reflection_interval: int = 50
    last_reflection_tick: int = -1

    def update(self):
        if self.health <= 0:
            return

        self.age += 1
        self.hunger = min(10.0, self.hunger + 0.05)
        self.energy = max(0.0, self.energy - 0.025)

        if self.hunger >= 10 or self.energy <= 0:
            self.health = max(0.0, self.health - 0.1)