import random
from agents.planning import Planner
from agents.actions import MOVEMENT_VECTORS
from world.tile import Terrain
from agents.actions import Action

class RandomPolicy:
    def decide(self) -> Action:
        return random.choice(list(Action))

class UtilityPolicy:
    def __init__(self):
        self.planner = Planner()

    def calculate_utilities(self, agent):
        utilities = {
            "search_food": agent.hunger / 10.0,
            "rest": 1.0 - agent.energy / 10.0,
            "explore": 0.3
        }

        return utilities

    def choose_goal(self, agent):
        utilities = self.calculate_utilities(agent)
        agent.utilities = utilities

        goal = max(utilities, key=utilities.get)
        agent.current_goal = goal
        return goal

    def decide(self, agent, observations) -> Action:
        goal = self.choose_goal(agent)

        if goal == "rest":
            return Action.REST

        if goal == "search_food":
            food_sources = [tile for tile in observations if tile.food > 0]

            for tile in food_sources:
                if tile.distance == 0:
                    return Action.EAT

            best_path = None

            for food in food_sources:
                path = self.planner.find_path((agent.x, agent.y), (food.x, food.y), observations)

                if path and (best_path is None or len(path) < len(best_path)):
                    best_path = path

            if best_path:
                return best_path[0]

        return self.explore(agent, observations)

    def explore(self, agent, observations) -> Action:
        valid_actions = []

        walkable={(tile.x, tile.y) for tile in observations if tile.terrain in (Terrain.GRASS, Terrain.SAND)}

        for action, (dx, dy) in MOVEMENT_VECTORS.items():
            new_x = agent.x + dx
            new_y = agent.y + dy

            if (new_x, new_y) in walkable:
                valid_actions.append(action)

        if valid_actions:
            return random.choice(valid_actions)

        return Action.IDLE
