from agents.memory import SpatialMemory
from agents.perception import TileObservation
from world.tile import Terrain

memory = SpatialMemory()

observations = [
    TileObservation(3, 5, Terrain.GRASS, 3, 1),
    TileObservation(4, 5, Terrain.TREE, 0, 2)
]

memory.remember(observations, tick=1)

assert memory.count() == 2
assert len(memory.known_food()) == 1
assert memory.recall(3, 5).food == 3
assert memory.recall(9, 9) is None

memory.remember([
    TileObservation(3, 5, Terrain.GRASS, 0, 1)
], tick=10)

assert memory.count() == 2
assert len(memory.known_food()) == 0
assert memory.recall(3, 5).last_seen == 10

print("All memory tests passed!")