from agents.agent import Agent
from agents.cognition import UtilityPolicy
from agents.perception import Perception
from agents.actions import Action
from world.environment import Environment
from world.tile import Terrain

world = Environment(20, 15)
pluto = Agent(id=1, name="Pluto", x=3, y=3)

policy = UtilityPolicy()
perception = Perception()

world.get_tile(4, 3).food = 2
world.get_tile(3, 0).food = 2

pluto.hunger = 8.0
pluto.energy = 10.0

observations = perception.observe(pluto, world)
action = policy.decide(pluto, observations)

print("Test 1: ", action)
assert action == Action.MOVE_EAST

pluto.x = 4
pluto.y = 3

observations = perception.observe(pluto, world)
action = policy.decide(pluto, observations)

print("Test 2: ", action)
assert action == Action.EAT

pluto.hunger = 0.0
pluto.energy = 10.0

observations = perception.observe(pluto, world)
action = policy.decide(pluto, observations)

print("Test 4: ", action)

assert action in (Action.MOVE_NORTH, Action.MOVE_SOUTH, Action.MOVE_EAST, Action.MOVE_WEST)
print("All tests passed")