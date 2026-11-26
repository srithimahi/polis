from world.environment import Environment
from agents.cognition import UtilityPolicy
from agents.perception import Perception

class Simulation:
    def __init__(self, world: Environment):
        self.world = world
        self.tick_count = 0
        self.paused = False

        self.policy = UtilityPolicy()
        self.perception = Perception()

    def tick(self):
        if self.paused:
            return

        self.tick_count += 1

        for agent in self.world.agents:
            agent.update()

            if agent.health <= 0:
                continue

            observations = self.perception.observe(agent, self.world)
            action = self.policy.decide(agent, observations)
            agent.current_action = action

            agent.last_action_success = self.world.execute_action(agent, action)
