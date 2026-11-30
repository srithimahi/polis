from dataclasses import dataclass, field
from intelligence.retrieval import (MemoryRetriever, RetrievalResult)
from intelligence.hybrid_retrieval import (HybridMemoryRetriever)

@dataclass
class Reflection:
    tick: int
    goal: str
    query: str

    memories: list[RetrievalResult] = field(default_factory=list)
    summary: str = ""

class ReflectionEngine:
    def __init__(self):
        self.retriever = HybridMemoryRetriever(neural_weight=0.7)
        self.indexed_memory_count = -1

    def generate_query(self, agent) -> str:
        goal = agent.current_goal
        if goal == "search_food":
            return("Previous experiences finding food, " "eating and satisfying hunger")
        if goal == "rest":
            return("Previous experiences recovering energy " "and dealing with exhaustion")
        if goal == "explore":
            return("Previous experiences discovering unfamiliar " "territory and navigating the environment")
        return("Significant previous experiences and " "the outcomes of past actions")

    def update_index(self, agent):
        memory_count = agent.episodic_memory.count()
        if memory_count == self.indexed_memory_count:
            return

        episodes = agent.episodic_memory.episodes
        self.retriever.build_index(episodes)
        self.indexed_memory_count = memory_count

    def generate_summary(self, agent, memories: list[RetrievalResult]) -> str:
        if not memories:
            return(
                f"{agent.name} has no retrieved "
                f"experiences for its current goal"
            )

        relevant_memories = [result for result in memories if result.scores.relevance > 0]

        if not relevant_memories:
            return(
                f"{agent.name} recalled experiences, "
                "but none matched that query"
            )

        strongest_memory = relevant_memories[0]

        return(
            f"{agent.name} recalled "
            f"{len(relevant_memories)} relevant "
            f"experiences while pursueing "
            f"{agent.current_goal}. "
            f"Highest relevance at tick "
            f"{strongest_memory.episode.tick}"
        )

    def reflect(self, agent, current_tick: int, top_k: int = 5) -> Reflection:
        self.update_index(agent)
        query = self.generate_query(agent)
        memories = self.retriever.retrieve(query=query, current_tick=current_tick, top_k=top_k)
        summary = self.generate_summary(agent, memories)

        return Reflection(tick=current_tick, goal=agent.current_goal, query=query, memories=memories, summary=summary)