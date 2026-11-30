import pygame
import random
from world.generator import TerrainGenerator
from world.environment import Environment
from world.tile import Terrain
from agents.agent import Agent
from simulation.engine import Simulation

TERRAIN_COLORS = {
    Terrain.GRASS: (181, 205, 150),
    Terrain.WATER: (134, 182, 207),
    Terrain.TREE: (82, 124, 77),
    Terrain.SAND: (233, 214, 166),
}

class Renderer:
    def __init__(self, world: Environment, tile_size: int = 40):
        self.world = world
        self.tile_size = tile_size

        pygame.init()

        self.font = pygame.font.SysFont("consolas", 16)
        self.title_font = pygame.font.SysFont("consolas", 24, bold=True)

        self.panel_width = 200
        self.world_width = world.width * tile_size
        self.world_height = world.height * tile_size

        self.screen = pygame.display.set_mode((self.world_width + self.panel_width, self.world_height))

        pygame.display.set_caption("heylo")

        self.clock = pygame.time.Clock()
        self.simulation = Simulation(world)
        self.accumulator = 0.0
        self.tick_interval = 0.25

        self.panel_width = 280
        self.world_width = world.width * tile_size
        self.world_height = world.height * tile_size

        self.fog_enabled = False
        self.fog_surface = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)

        self.journal_enabled = False

        self.reflection_enabled = False

        self.search_enabled = False
        self.search_query = ""
        self.search_results = []
        self.search_submitted_query = ""

    def draw_tile(self, tile):
        color = TERRAIN_COLORS[tile.terrain]

        rect = pygame.Rect(
            tile.x * self.tile_size,
            tile.y * self.tile_size,
            self.tile_size,
            self.tile_size
        )

        pygame.draw.rect(self.screen, color, rect)

    def draw_world(self):
        for row in self.world.tiles:
            for tile in row:
                self.draw_tile(tile)

                if tile.food > 0:
                    self.draw_food(tile)

    def run(self):
        running = True

        while running:
            dt = self.clock.tick(60) / 1000.0
            self.accumulator += dt

            while self.accumulator >= self.tick_interval:
                self.simulation.tick()
                self.accumulator -= self.tick_interval

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if self.search_enabled:
                        if event.key == pygame.K_ESCAPE:
                            self.search_enabled = False

                        elif event.key == pygame.K_BACKSPACE:
                            self.search_query = self.search_query[:-1]

                        elif event.key == pygame.K_RETURN:
                            self.search_memories()

                        elif event.unicode.isprintable():
                            if len(self.search_query) < 160:
                                self.search_query += event.unicode

                        continue

                    if event.key == pygame.K_k:
                        self.search_enabled = True
                        self.journal_enabled = False
                        self.reflection_enabled = False

                        continue
                        
                    if event.type == pygame.K_r:
                        seed = random.randint(1, 1000000)
                        generator = TerrainGenerator(seed=seed)
                        generator.generate(self.world)

                        print(f"Generated world with seed: {seed}")

                    if event.key == pygame.K_f:
                        self.fog_enabled = not self.fog_enabled

                    if event.key == pygame.K_j:
                        self.journal_enabled = not self.journal_enabled

                    if event.key == pygame.K_m:
                        self.reflection_enabled = not self.reflection_enabled
                        if self.reflection_enabled:
                            self.journal_enabled = False

            self.draw_world()
            self.draw_fog()
            self.draw_agents()
            self.draw_inspector()
            self.draw_journal()
            self.draw_reflection()
            self.draw_memory_search()

            pygame.display.flip()
        pygame.quit()

    def draw_agent(self, agent: Agent):
        center_x = agent.x * self.tile_size + self.tile_size // 2
        center_y = agent.y * self.tile_size + self.tile_size // 2

        pygame.draw.circle(
            self.screen,
            (160, 132, 191),
            (center_x, center_y),
            self.tile_size // 3
        )

        bar_x = agent.x * self.tile_size + 3
        bar_y = max(0, agent.y * self.tile_size - 18)

        self.draw_bar(
            bar_x, bar_y,
            agent.health, (78, 152, 89)
        )

        self.draw_bar(
            bar_x, bar_y + 6,
            agent.energy, (204, 42, 217)
        )

        self.draw_bar(
            bar_x, bar_y + 12,
            agent.hunger, (232, 41, 126)
        )


    def draw_agents(self):
        for agent in self.world.agents:
            self.draw_agent(agent)

    def draw_bar(self, x, y, value, color):
        width = self.tile_size - 6
        height = 4

        ratio = value / 10.0

        pygame.draw.rect(self.screen, (60, 60, 60), (x, y, width, height))
        pygame.draw.rect(self.screen, color, (x, y, int(width * ratio), height))

    def draw_food(self, tile):
        center_x = tile.x * self.tile_size + self.tile_size // 2
        center_y = tile.y * self.tile_size + self.tile_size // 2

        pygame.draw.circle(self.screen, (202, 101, 124), (center_x, center_y), self.tile_size // 7)

    def draw_text(self, text, x, y, color=(220, 230, 220), font=None):
        if font is None:
            font = self.font

        surface = font.render(str(text), True, color)
        self.screen.blit(surface, (x, y))

    def draw_inspector(self):
        panel_x = self.world_width

        pygame.draw.rect(self.screen, (41, 50, 44),
            (panel_x, 0, self.panel_width, self.world_height))
        x = panel_x + 15

        self.draw_text("Agent Inspector", x, 15)

        if not self.world.agents:
            self.draw_text("No agent available", x, 50)
            return

        agent = self.world.agents[0]

        self.draw_text(agent.name, x, 45, font=self.title_font)
        self.draw_text(f"Agent #{agent.id:03d}", x, 80)
        self.draw_text(f"Age: {agent.age} ticks", x, 105)
        self.draw_text("Biological state", x, 145)

        self.draw_text(f"Health: {agent.health:.2f}", x, 175)
        self.draw_text(f"Energy: {agent.energy:.2f}", x, 200)
        self.draw_text(f"Hunger: {agent.hunger:.2f}", x, 225)

        self.draw_text("Cognition", x, 265)
        self.draw_text(f"Goal: {agent.current_goal}", x, 295)
        self.draw_text(f"Action: {agent.current_action.name}", x, 320)

        self.draw_text(f"Source: {agent.decision_source}", x, 345)

        self.draw_text("Utility scores", x, 365)

        y = 395

        for goal, score in agent.utilities.items():
            self.draw_text(f"{goal}: {score:.2f}", x, y)
            y += 25

        self.draw_text("Memory", x, 480)
        self.draw_text(f"Known tiles: {agent.memory.count()}", x, 505)
        self.draw_text(f"Known food: {len(agent.memory.known_food())}", x, 530)

        frontiers = agent.memory.find_frontiers(self.world.width, self.world.height)

        self.draw_text(f"Frontiers: {len(frontiers)}", x, 550)

        self.draw_text(f"Tick: {self.simulation.tick_count}", x, self.world_height - 30)

    def draw_fog(self):
        if not self.fog_enabled:
            return

        if not self.world.agents:
            return

        agent = self.world.agents[0]

        for row in self.world.tiles:
            for tile in row:
                key = (tile.x, tile.y)

                if key in agent.visible_tiles:
                    continue

                remembered = agent.memory.recall(tile.x, tile.y)

                rect = pygame.Rect(tile.x * self.tile_size, tile.y * self.tile_size, self.tile_size, self.tile_size)

                if remembered is None:
                    pygame.draw.rect(self.screen, (32, 41, 35), rect)
                    continue

                self.draw_tile(remembered)
                if remembered.food > 0:
                    self.draw_food(remembered)

                self.fog_surface.fill(20, 25, 20, 140)
                self.screen.blit(self.fog_surface, rect.topleft)

    def wrap_text(self, text, max_width):
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            candidate = (current_line + " " + word).strip()

            if self.font.size(candidate)[0] <= max_width:
                current_line = candidate
            else:
                if current_line:
                    lines.append(current_line)

                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    def draw_journal(self):
        if not self.journal_enabled:
            return

        if not self.world.agents:
            return

        agent = self.world.agents[0]

        panel_x = 40
        panel_y = 30
        panel_width = self.world_width - 80
        panel_height = self.world_height - 60

        pygame.draw.rect(self.screen, (41, 50, 44), (panel_x, panel_y, panel_width, panel_height), border_radius=10)
        x = panel_x + 20
        y = panel_y + 20

        self.draw_text(
            f"{agent.name}'s logs", x, y, font=self.title_font
        )
        y += 35

        self.draw_text(f"Recorded experiences: {agent.episodic_memory.count()}", x, y)
        y += 25

        self.draw_text("[J] Exit logs", x, y)
        y += 35

        episodes = agent.episodic_memory.recent(5)

        if not episodes:
            self.draw_text("No logs yet", x, y)
            return

        for episode in reversed(episodes):
            lines = self.wrap_text(episode.description, panel_width - 60)
            card_height = 70 + len(lines) * 20

            if y + card_height > panel_y + panel_height - 15:
                break

            pygame.draw.rect(self.screen, (55, 68, 59), (x, y, panel_width - 40, card_height), border_radius=6)
            self.draw_text(f"Tick {episode.tick} | {episode.event.upper()}", x + 10, y+ 10)

            text_y = y + 35

            for line in lines:
                self.draw_text(line, x+ 10, text_y)
                text_y += 20

            self.draw_text(f"Importance: {episode.importance:.2f}", x + 10, text_y + 5)
            y += card_height + 10

    def draw_score_bar(self, label, value, x, y, width=180, color=(160, 132, 191)):
        value = max(0.0, min(1.0, value))

        self.draw_text(label, x, y)

        bar_x = x + 110
        bar_y = y + 5

        pygame.draw.rect(
            self.screen,
            (75, 88, 79),
            (bar_x, bar_y, width, 10),
            border_radius=4
        )

        fill_width = int(width * value)

        if fill_width > 0:
            pygame.draw.rect(
                self.screen,
                color,
                (bar_x, bar_y, fill_width, 10),
                border_radius=4
            )

        self.draw_text(
            f"{value:.3f}",
            bar_x + width + 10,
            y
        )

    def draw_reflection(self):
        if not self.reflection_enabled:
            return
        if not self.world.agents:
            return

        agent = self.world.agents[0]

        panel_x = 30
        panel_y = 20

        panel_width = self.world_width - 60
        panel_height = self.world_height - 40

        pygame.draw.rect(
            self.screen,
            (41, 50, 44),
            (panel_x, panel_y, panel_width, panel_height),
            border_radius=10
        )

        x = panel_x + 20
        y = panel_y + 15

        self.draw_text(
            f"how my baby {agent.name} thinks",
            x, y, font=self.title_font
        )

        y += 35

        self.draw_text("[M] Close Context", x, y)

        y += 25

        reflection = agent.last_reflection

        if reflection is None:
            self.draw_text("No reflections yet", x, y)

            return

        self.draw_text(
            f"Reflection tick: {reflection.tick}", x, y
        )

        y += 25

        self.draw_text(
            f"Goal: {reflection.goal}", x, y
        )

        y += 25

        self.draw_text("Retrieval guery: ", x, y)

        y += 20

        query_lines = self.wrap_text(reflection.query, panel_width - 40)

        for line in query_lines:
            self.draw_text(line, x, y)
            y += 20

        y += 10

        if not reflection.memories:
            self.draw_text("No memories retrieved", x, y)
            return

        for result in reflection.memories:
            description_lines = self.wrap_text(result.episode.description, panel_width-65)
            card_height = (125 + len(description_lines) * 20)

            if(y + card_height > panel_y + panel_height - 10):
                break

            pygame.draw.rect(
                self.screen,
                (55, 68, 59),
                (
                    x,
                    y,
                    panel_width - 40,
                    card_height
                ),
                border_radius=6
            )

            card_x = x + 10
            card_y = y + 10

            self.draw_text(
                f"Memory #{result.rank} |"
                f"Score: {result.scores.total:.3f}",
                card_x, card_y
            )

            card_y += 25

            for line in description_lines:
                self.draw_text(line, card_x, card_y)
                card_y += 20

            self.draw_text(f"Tick: {result.episode.tick}", card_x, card_y)
            card_y += 20

            self.draw_score_bar(
                "Recency",
                result.scores.recency,
                card_x, 
                card_y,
                color=(131, 170, 117)
            )

            card_y += 20

            self.draw_score_bar(
                "Importance",
                result.scores.importance,
                card_x,
                card_y,
                color=(212, 173, 114)
            )

            card_y += 20

            self.draw_score_bar(
                "Relevance",
                result.scores.relevance,
                card_x,
                card_y,
                color=(160, 132, 191)
            )

            y += card_height + 10

    def search_memories(self):
        if not self.world.agents:
            return

        query = self.search_query.strip()

        if not query:
            self.search_results = []
            self.search_submitted_query = ""
            return

        agent = self.world.agents[0]

        engine = agent.reflection_engine
        engine.update_index(agent)

        self.search_results = engine.retriever.retrieve(query=query, current_tick=self.simulation.tick_count, top_k=5)
        self.search_submitted_query = query


    def draw_memory_search(self):
        if not self.search_enabled:
            return

        if not self.world.agents:
            return

        panel_x = 30
        panel_y = 20

        panel_width = self.world_width - 60
        panel_height = self.world_height - 40

        pygame.draw.rect(
            self.screen,
            (41, 50, 44),
            (panel_x, panel_y, panel_width, panel_height),
            border_radius=10
        )

        x = panel_x + 20
        y = panel_y + 15

        self.draw_text(
            "Search my baby's brain",
            x, y, font=self.title_font
        )

        y += 35

        self.draw_text(
            "[ENTER] search | [ESC] close",
            x, y
        )

        y += 30

        input_width = panel_width - 40

        pygame.draw.rect(
            self.screen,
            (55, 68, 59),
            (x, y, input_width, 40),
            border_radius=6
        )

        displayed_query = self.search_query + "|"

        while(self.font.size(displayed_query)[0] > input_width - 20):
            displayed_query = displayed_query[1:]

        self.draw_text(
            displayed_query,
            x + 10,
            y + 10,
        )

        y += 55

        if not self.search_submitted_query:
            self.draw_text(
                "Type a question about Pluto's experiences",
                x,
                y
            )

            return

        query_lines = self.wrap_text(f"Query: {self.search_submitted_query}", panel_width-40)

        for line in query_lines:
            self.draw_text(line, x, y)
            y += 20

        y += 10

        if not self.search_results:
            self.draw_text("No stored memories retrieved", x, y)
            return

        for result in self.search_results:
            lines = self.wrap_text(result.episode.description, panel_width-65)
            card_height = 115 + len(lines) * 20

            if(y + card_height > panel_y + panel_height - 15):
                break

            pygame.draw.rect(
                self.screen,
                (55, 68, 59),
                (x, y, panel_width-40, card_height),
                border_radius=6
            )

            card_x = x + 10
            card_y = y + 10

            self.draw_text(
                f"#{result.rank} | "
                f"Tick: {result.episode.tick} | "
                f"Score: {result.scores.total:.3f}",
                card_x,
                card_y
            )

            card_y += 25

            for line in lines:
                self.draw_text(line, card_x, card_y)
                card_y += 20

            if hasattr(result, "neural_similarity"):
                self.draw_score_bar("Lexical", result.lexical_similarity, card_x, card_y, color=(131, 170, 117))
                card_y += 25

                self.draw_score_bar("Neural", result.neural_similarity, card_x, card_y, color=(160, 132, 191))
                card_y += 25

            self.draw_score_bar("Relevance", result.scores.relevance, card_x, card_y, color=(212, 173, 114))
            y += card_height + 10