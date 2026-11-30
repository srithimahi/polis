from world.environment import Environment
from agents.actions import Action
from agents.cognition import UtilityPolicy
from agents.perception import Perception
from agents.experience import ExperienceEncoder

class Simulation:
    def __init__(self, world: Environment):
        self.world = world
        self.tick_count = 0
        self.paused = False

        self.policy = UtilityPolicy()
        self.perception = Perception()
        self.experience_encoder = ExperienceEncoder()

    def tick(self):
        if self.paused:
            return

        self.tick_count += 1
        self.world.regenerate_resources()

        for agent in self.world.agents:
            if agent.health <= 0:
                continue

            previous_health = agent.health

            agent.update()

            self.experience_encoder.encode_damage(agent, previous_health, self.tick_count)
            if agent.health <= 0:
                self.experience_encoder.encode_death(agent, self.tick_count)

                continue

            agent.world_width = self.world.width
            agent.world_height = self.world.height

            observations = self.perception.observe(agent, self.world)

            agent.visible_tiles = ((tile.x, tile.y) for tile in observations)
            previous_memory_count = agent.memory.count()

            agent.memory.remember(observations, self.tick_count)

            newly_discovered = (agent.memory.count() - previous_memory_count)
            self.experience_encoder.encode_discovery(agent, newly_discovered, self.tick_count)

            previous_goal = agent.current_goal

            action = self.policy.decide(agent, observations)
            agent.current_action = action
            agent.last_action_success = (self.world.execute_action(agent, action))

            self.experience_encoder.encode(agent, action, agent.last_action_success, self.tick_count)

            if(action == Action.EAT and agent.last_action_success):
                print(agent.episodic_memory.recent(1)[0].description)

            should_reflect = (agent.last_reflection is None 
                or previous_goal != agent.current_goal
                or (self.tick_count - agent.last_reflection_tick >= agent.reflection_interval)
            )

            if should_reflect:
                agent.last_reflection = (agent.reflection_engine.reflect(agent, self.tick_count))
                agent.last_reflection_tick = (self.tick_count)
                print("\n--- Reflection ---")
                print(agent.last_reflection.summary)

                print("Query: ", agent.last_reflection.query)

                for result in agent.last_reflection.memories:
                    print(
                        f"[{result.rank}] | "
                        f"Score: {result.scores.total:.3f} | "
                        f"{result.episode.description}"
                    )

                    if hasattr(result, "neural_similarity"):
                        print(
                            f"    Lexical: "
                            f"{result.lexical_similarity:.3f} | "
                            f"Neural: "
                            f"{result.neural_similarity:.3f}"
                        )

                print("----------------\n")