from dataclasses import dataclass

@dataclass 
class Episode:
    tick: int
    event: str
    description: str
    location: tuple[int, int]
    importance: float

class EpisodicMemory:
    def __init__(self):
        self.episodes: list[Episode] = []

    def record(self, episode: Episode):
        self.episodes.append(episode)

    def recent(self, limit: int = 5):
        if limit <= 0:
            return []

        return self.episodes[-limit:]

    def retrieve_by_event(self, event: str):
        return [
            episode for episode in self.episodes if episode.event == event
        ]

    def important(self, threshold: float = 0.7):
        return [
            episode for episode in self.episodes if episode.importance >= threshold
        ]

    def count(self):
        return len(self.episodes)