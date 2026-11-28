from collections import deque
from agents.actions import Action, MOVEMENT_VECTORS
from agents.perception import TileObservation
from world.tile import Terrain
from agents.memory import TileMemory

class Planner:
    def find_path(self, start: tuple[int, int], goal: tuple[int, int], observations: list[TileObservation | TileMemory]) -> list[Action]:
        walkable = {(tile.x, tile.y) for tile in observations if tile.terrain in (Terrain.GRASS, Terrain.SAND)}
        queue = deque([(start, [])])
        visited = {start}

        while queue:
            position, path = queue.popleft()

            if position == goal:
                return path

            for action, (dx, dy) in MOVEMENT_VECTORS.items():
                neighbor = (position[0] + dx, position[1] + dy)

                if neighbor in  walkable and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [action]))

        return []