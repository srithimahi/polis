from agents.episodic_memory import Episode
from agents.actions import Action

class ExperienceEncoder:
    def record(self, agent, tick, event, description, importance):
        agent.episodic_memory.record(
            Episode(
                tick=tick,
                event=event,
                description=description,
                location=(agent.x, agent.y),
                importance=importance
            )
        )

    def encode(self, agent, action, success, tick):
        if not success:
            self.record(
                agent, 
                tick,
                "action_failed",
                (
                    f"{agent.name} attempted "
                    f"{action.name} but failed"
                ),
                0.5
            )

            return

        if action == Action.EAT:
            self.record(
                agent, 
                tick,
                "eat",
                (
                    f"{agent.name} ate food at "
                    f"({agent.x}, {agent.y}) "
                    f"Hunger decreased to {agent.hunger:.2f}"
                ),
                0.7
            )

        elif action == Action.REST:
            self.record(
                agent, 
                tick,
                "rest",
                (
                    f"{agent.name} rested and recovered "
                    f"energy at ({agent.x}, {agent.y}) "
                    f"Energy is now {agent.energy:.2f}"
                ),
                0.4
            )

    def encode_discovery(self, agent, newly_discovered, tick):
        if newly_discovered < 5:
            return

        self.record(
            agent,
            tick,
            "discovery",
            (
                f"{agent.name} discovered "
                f"{newly_discovered} previously unknown "
                f"tiles near ({agent.x}, {agent.y})"
            ),
            0.35
        )

    def encode_damage(self, agent, previous_health, tick):
        damage = previous_health - agent.health

        if damage <= 0: 
            return

        self.record(
            agent,
            tick,
            "damage",
            (
                f"{agent.name} lost {damage:.2f} health "
                f"Hunger: {agent.hunger:.2f} "
                f"Energy: {agent.energy:.2f}"
            ),
            0.9
        )

    def encode_death(self, agent, tick):
        self.record(
            agent,
            tick,
            "death",
            (
                f"{agent.name} died at "
                f"({agent.x}, {agent.y}) "
                f"Hunger: {agent.hunger:.2f} "
                f"Energy: {agent.energy:.2f}"
            ),
            1.0
        )