from agents.agent import Agent
from agents.actions import Action
from agents.cognition import UtilityPolicy
from agents.perception import Perception
from world.environment import Environment

world = Environment(10, 5)
pluto = Agent(id=1, name="Pluto", x=1, y=2)

policy = UtilityPolicy()
perception = Perception()

world.get_tile(1, 2).food = 3

for x in range(1, 7):
    pluto.x = x
    observations = perception.observe(pluto, world)
    pluto.memory.remember(observations, tick=x)

pluto.hunger = 8.0
pluto.energy = 10.0

observations = perception.observe(pluto, world)
assert not any(tile.food > 0 for tile in observations)

action = policy.decide(pluto, observations)

print("Visible food: ", 0)
print("Remembered food: ", len(pluto.memory.known_food()))
print("Chosen action: ", action)

assert action == Action.MOVE_WEST

print("Memory planning test passed")