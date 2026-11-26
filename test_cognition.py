from agents.agent import Agent
from agents.cognition import UtilityPolicy

pluto = Agent(id=1, name="Pluto", x=0, y=0)

policy = UtilityPolicy()
pluto.hunger = 7.0
pluto.energy = 8.0

print(policy.calculate_utilities(pluto))
print("Selected goal: ", policy.choose_goal(pluto))