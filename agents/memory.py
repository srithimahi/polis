from dataclasses import dataclass
from world.tile import Terrain

@dataclass
class TileMemory:
    x: int
    y: int
    terrain: Terrain
    food: int
    last_seen: int

class SpatialMemory:
    def __init__(self):
        self.tiles: dict[tuple[int, int], TileMemory] = {}

    def remember(self, observations, tick: int):
        for tile in observations:
            key = (tile.x, tile.y)

            self.tiles[key] = TileMemory(x=tile.x, y=tile.y, terrain=tile.terrain, food=tile.food, last_seen=tick)

    def recall(self, x:int, y:int):
        return self.tiles.get((x,y))

    def known_food(self):
        return [
            tile for tile in self.tiles.values() if tile.food > 0
        ]

    def count(self) -> int:
        return len(self.tiles)

    def get_known_tiles(self) -> list[TileMemory]:
        return list(self.tiles.values())

    def find_frontiers(self, width: int, height: int):
        frontiers = []

        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]

        for tile in self.tiles.values():
            if tile.terrain not in (Terrain.GRASS, Terrain.SAND):
                continue

            for dx, dy in directions:
                nx = tile.x + dx
                ny = tile.y + dy

                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                if (nx, ny) not in self.tiles:
                    frontiers.append(tile)
                    break

        return frontiers