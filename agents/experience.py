from agents.episodic_memory import Episode
from agents.actions import Action

class ExperienceEncoder:
    def encode(self, agent, action, success, tick):
        if action == Action.EAT and success:
            agent.episodic_memory.record(
                Episode(
                    tick=tick,
                    event="eat",
                    description=(
                        f"{agent.name} ate food at "
                        f"({agent.x}, {agent.y}). "
                        f"Hunger is now {agent.hunger:.2f}."
                    ),
                    location=(agent.x, agent.y),
                    importance=0.7
                )
            )

        elif not success:
            agent.episodic_memory.record(
                Episode(
                    tick=tick,
                    event="action_failed",
                    description=(
                        f"{agent.name} attempted "
                        f"{action.name} but failed."
                    ),
                    location=(agent.x, agent.y),
                    importance=0.5
                )
            )