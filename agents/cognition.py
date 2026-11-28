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
            agent.decision_source = "Internal needs"
            return Action.REST

        if goal == "search_food":
            visible_food = [
                tile for tile in observations if tile.food > 0
            ]

            for tile in visible_food:
                if tile.distance == 0:
                    agent.decision_source = "Perception"
                    return Action.EAT

            best_path = self.find_best_food_path(agent, visible_food, observations)

            if best_path:
                agent.decision_source = "Perception"
                return best_path[0]

            remembered_food = agent.memory.known_food()
            known_tiles = agent.memory.get_known_tiles()

            best_path = self.find_best_food_path(agent, remembered_food, known_tiles)

            if best_path:
                agent.decision_source = "Memory"
                return best_path[0]

        agent.decision_source = "Exploration"
        return self.explore(agent, observations)


    def random_explore(self, agent, observations) -> Action:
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

    def find_best_food_path(self, agent, food_sources, known_tiles):
        best_path = None

        for food in food_sources:
            path = self.planner.find_path((agent.x, agent.y), (food.x, food.y), known_tiles)

            if path and (best_path is None or len(path) < len(best_path)):
                best_path = path

        return best_path

    def explore(self, agent, observations) -> Action:
        frontiers = agent.memory.find_frontiers(
            agent.world_width,
            agent.world_height
        )

        known_tiles = agent.memory.get_known_tiles()
        best_path = None

        for frontier in frontiers:
            path = self.planner.find_path((agent.x, agent.y), (frontier.x, frontier.y), known_tiles)

            if path and (best_path is None or len(path) < len(best_path)):
                best_path = path

        if best_path:
            agent.decision_source = "Frontier"
            return best_path[0]

        agent.decision_source = "Exploration"
        return self.random_explore(agent, observations)


