from pacman import Pacman
from utils import *
import pygame
from board import pellets, boards
from generate_board import print_background, generate_board, print_pellets
from blinky import Blinky
from inky import Inky
from pinky import Pinky
from clyde import Clyde
from ghost import Ghost


# lightweight game
class GameState:

    def __init__(self, game):
        import copy

        self.pellets = copy.deepcopy(game.pellets)
        self.score = game.score
        self.lives = game.lives

        self.pacman_x = game.pacman.x
        self.pacman_y = game.pacman.y
        self.pacman_direction = game.pacman.direction

        self.ghosts = []
        for ghost in [game.blinky, game.pinky, game.inky, game.clyde]:
            self.ghosts.append(
                {
                    "x": ghost.x,
                    "y": ghost.y,
                    "state": ghost.state,
                    "name": ghost.__class__.__name__.lower(),
                }
            )

    def get_pacman_tile_pos(self):
        return (self.pacman_x // TILE_WIDTH, self.pacman_y // TILE_HEIGHT)

    def apply_pacman_move(self, direction, boards):
        px, py = self.get_pacman_tile_pos()
        new_x, new_y = px, py

        if direction == "left":
            new_x -= 1
        elif direction == "right":
            new_x += 1
        elif direction == "up":
            new_y -= 1
        elif direction == "down":
            new_y += 1

        # Check if move is valid (not a wall)
        if 0 <= new_y < len(boards) and 0 <= new_x < len(boards[0]):
            cell = boards[new_y][new_x]
            if cell not in [3, 4, 5, 6, 7, 8]:  # not a wall
                self.pacman_x = new_x * TILE_WIDTH
                self.pacman_y = new_y * TILE_HEIGHT
                self.pacman_direction = direction

                # Collect pellets
                if self.pellets[new_y][new_x] == 1:
                    self.score += 10
                    self.pellets[new_y][new_x] = 0
                elif self.pellets[new_y][new_x] == 2:
                    self.score += 50
                    self.pellets[new_y][new_x] = 0
                    # Set all ghosts to scared
                    for ghost in self.ghosts:
                        if ghost["state"] != Ghost.ghost_state.Eaten:
                            ghost["state"] = Ghost.ghost_state.Scared

    def apply_ghost_moves_simple(self, boards):
        px, py = self.get_pacman_tile_pos()

        for ghost in self.ghosts:
            gx = ghost["x"] // TILE_WIDTH
            gy = ghost["y"] // TILE_HEIGHT

            # Skip eaten ghosts
            if ghost["state"] == Ghost.ghost_state.Eaten:
                continue

            # Find valid neighboring tiles
            possible_moves = []
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_gx, new_gy = gx + dx, gy + dy
                if 0 <= new_gy < len(boards) and 0 <= new_gx < len(boards[0]):
                    if boards[new_gy][new_gx] in (0, 9):  # walkable
                        possible_moves.append((new_gx, new_gy))

            if possible_moves:
                # Chase mode: move toward pacman
                if ghost["state"] in (
                    Ghost.ghost_state.Chase,
                    Ghost.ghost_state.Scatter,
                ):
                    best_move = min(
                        possible_moves,
                        key=lambda pos: abs(pos[0] - px) + abs(pos[1] - py),
                    )
                    ghost["x"] = best_move[0] * TILE_WIDTH
                    ghost["y"] = best_move[1] * TILE_HEIGHT
                # Scared mode: move away from pacman
                elif ghost["state"] == Ghost.ghost_state.Scared:
                    best_move = max(
                        possible_moves,
                        key=lambda pos: abs(pos[0] - px) + abs(pos[1] - py),
                    )
                    ghost["x"] = best_move[0] * TILE_WIDTH
                    ghost["y"] = best_move[1] * TILE_HEIGHT

    def check_collisions(self):
        px, py = self.get_pacman_tile_pos()

        for ghost in self.ghosts:
            gx = ghost["x"] // TILE_WIDTH
            gy = ghost["y"] // TILE_HEIGHT

            if (gx, gy) == (px, py):
                if ghost["state"] == Ghost.ghost_state.Scared:
                    self.score += 200
                    ghost["state"] = Ghost.ghost_state.Eaten
                elif ghost["state"] != Ghost.ghost_state.Eaten:
                    self.lives -= 1
                    return True  # Pacman died
        return False

    def is_terminal(self):
        if self.lives <= 0:
            return True

        # Check if all pellets collected
        for row in self.pellets:
            for pellet in row:
                if pellet in (1, 2):
                    return False
        return True

    def evaluate(self):

        # Game over check
        if self.lives <= 0:
            return -10000

        px, py = self.get_pacman_tile_pos()

        # Initialize scores (from your code)
        danger_score = 0
        scared_ghost_score = 0
        pellet_score = 0
        normal_pellet_score = 0

        # === YOUR GHOST SCORING LOGIC ===
        for ghost in self.ghosts:
            gx = ghost["x"] // TILE_WIDTH
            gy = ghost["y"] // TILE_HEIGHT

            # Only consider ghosts that are not eaten
            if ghost["state"] == Ghost.ghost_state.Eaten:
                continue

            dx = gx - px
            dy = gy - py
            distance = abs(dx) + abs(dy)

            # Penalize based on closeness if dangerous
            if ghost["state"] in (Ghost.ghost_state.Chase, Ghost.ghost_state.Scatter):
                # Instead of checking direction, just use distance
                danger_score -= 200 / (distance + 0.1)

            # Reward being close to scared ghosts
            elif ghost["state"] == Ghost.ghost_state.Scared:
                scared_ghost_score += 100 / (distance + 0.1)

        for direction_vector in [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
        ]:  # left, right, up, down
            for i in range(1, 6):
                nx = px + direction_vector[0] * i
                ny = py + direction_vector[1] * i

                if 0 <= ny < len(self.pellets) and 0 <= nx < len(self.pellets[0]):
                    if boards[ny][nx] in [3, 4, 5, 6, 7, 8]:
                        break

                    if self.pellets[ny][nx] == 2:  # power pellet
                        pellet_score += 150 / i
                    elif self.pellets[ny][nx] == 1:  # normal pellet
                        normal_pellet_score += 20 / i

        total_score = (
            danger_score
            + scared_ghost_score
            + pellet_score
            + normal_pellet_score
            + self.score * 10
        )

        pellet_count = sum(1 for row in self.pellets for p in row if p in (1, 2))
        total_score -= pellet_count * 2

        return total_score


class Game:
    def __init__(self, spritesheet, game_mode="manual"):
        self.pellets = pellets
        self.score = 0
        self.lives = 3
        self.font = pygame.font.SysFont("arial", 24, bold=True)
        self.game_mode = game_mode
        self.pacman_mode = "reflex agent"

        self.show_paths = False
        self.game_over = False
        self.game_over_font = pygame.font.SysFont("arial", 100, bold=True)

        self.pacman = Pacman(TILE_HEIGHT * 13, TILE_WIDTH * 23, spritesheet)
        self.blinky = Blinky(TILE_HEIGHT * 14, TILE_WIDTH * 11, spritesheet)
        self.pinky = Pinky(TILE_HEIGHT * 14, TILE_WIDTH * 11, spritesheet)
        self.inky = Inky(TILE_HEIGHT * 14, TILE_WIDTH * 13, spritesheet)
        self.clyde = Clyde(TILE_HEIGHT * 14, TILE_WIDTH * 14, spritesheet)

        self.pacman.move_frequency = 5
        self.blinky.move_frequency = 9
        self.pinky.move_frequency = 9
        self.inky.move_frequency = 9
        self.clyde.move_frequency = 9

        self.pacman_died = False
        self.death_stage = 0
        self.death_timer = 0

        self.path_finding_mode = "bfs"
        button_width = 100
        button_height = 35
        button_margin = 10

        # buttons
        self.button_font = pygame.font.SysFont("arial", 20, bold=True)
        self.bfs_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10,
            button_width,
            button_height,
        )
        self.dfs_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + button_height + button_margin,
            button_width,
            button_height,
        )
        self.astar_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 2 * (button_height + button_margin),
            button_width,
            button_height,
        )

        self.manual_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 5 * (button_height + button_margin),
            button_width,
            button_height,
        )
        self.autonomous_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 6 * (button_height + button_margin),
            button_width,
            button_height,
        )

        self.reflex_agent_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 8 * (button_height + button_margin),
            button_width,
            button_height,
        )

        self.minmax_agent_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 9 * (button_height + button_margin),
            button_width,
            button_height,
        )

        self.abpruning_agent_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 5,
            10 + 10 * (button_height + button_margin),
            button_width,
            button_height,
        )

    def update(self, keys):
        if self.game_over:
            return

        if self.pacman_died:
            self.start_death_sequence()
            return

        # pacman manual mode
        if self.game_mode == "manual":
            if keys[pygame.K_LEFT]:
                self.pacman.direction = "left"
            elif keys[pygame.K_RIGHT]:
                self.pacman.direction = "right"
            elif keys[pygame.K_UP]:
                self.pacman.direction = "up"
            elif keys[pygame.K_DOWN]:
                self.pacman.direction = "down"

        # autonomous mode
        else:
            if self.pacman_mode == "reflex agent":
                self.pacman_reflex_move(boards)
            if self.pacman_mode == "minmax agent":
                self.pacman_minimax_move(boards)
            if self.pacman_mode == "abpruning agent":
                self.pacman_alphabeta_move(boards)

        if keys[pygame.K_p]:
            self.show_paths = not self.show_paths

        # pacman updates
        self.check_pellet_collision()
        self.pacman.update_animation()
        self.pacman.move_player()

        self.check_ghost_collision(self.blinky)
        self.check_ghost_collision(self.pinky)
        self.check_ghost_collision(self.inky)
        self.update_ghosts()

    def start_death_sequence(self):
        self.death_timer += 1
        if self.death_stage == 1:
            if self.death_timer >= 120:
                self.death_stage = 2
                self.death_timer = 0
                self.pacman.direction = "eaten"
        elif self.death_stage == 2:
            self.pacman.update_animation()
            if self.death_timer >= 50:
                self.reset_positions()
                self.death_stage = 3
                self.death_timer = 0
        elif self.death_stage == 3:
            if self.death_timer >= 30:
                self.pacman_died = False
                self.death_stage = 0
                self.death_timer = 0

    def update_ghosts(self):
        if self.pacman_died:
            return
        # blinky updates
        if self.blinky.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.blinky.find_target(self.pacman)
            if self.path_finding_mode == "bfs":
                self.blinky.update_ghost_bfs(target)
            elif self.path_finding_mode == "dfs":
                self.blinky.update_ghost_dfs(target)
            elif self.path_finding_mode == "astar":
                self.blinky.update_ghost_astar(target)
        elif self.blinky.state == Ghost.ghost_state.Scared:
            self.blinky.scared_move()

        self.check_ghost_collision(self.blinky)

        # Always update animation and state after movement
        self.blinky.update_animation()
        self.blinky.update_state()
        self.blinky.exit_scared_mode()
        self.blinky.exit_eaten_mode()

        # Pinky updates
        if self.pinky.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.pinky.find_target(self.pacman, boards)
            if self.path_finding_mode == "bfs":
                self.pinky.update_ghost_bfs(target)
            elif self.path_finding_mode == "dfs":
                self.pinky.update_ghost_dfs(target)
            elif self.path_finding_mode == "astar":
                self.pinky.update_ghost_astar(target)
        elif self.pinky.state == Ghost.ghost_state.Scared:
            self.pinky.scared_move()

        self.check_ghost_collision(self.pinky)

        # Always update animation and state after movement
        self.pinky.update_animation()
        self.pinky.update_state()
        self.pinky.exit_scared_mode()
        self.pinky.exit_eaten_mode()

        # inky updates
        if self.inky.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.inky.find_target(self.pacman, self.blinky, boards)
            if self.path_finding_mode == "bfs":
                self.inky.update_ghost_bfs(target)
            elif self.path_finding_mode == "dfs":
                self.inky.update_ghost_dfs(target)
            elif self.path_finding_mode == "astar":
                self.inky.update_ghost_astar(target)
        elif self.inky.state == Ghost.ghost_state.Scared:
            self.inky.scared_move()

        self.check_ghost_collision(self.inky)

        # Always update animation and state after movement
        self.inky.update_animation()
        self.inky.update_state()
        self.inky.exit_scared_mode()
        self.inky.exit_eaten_mode()

        # clyde updates
        if self.clyde.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.clyde.find_target(self.pacman)
            if self.path_finding_mode == "bfs":
                self.clyde.update_ghost_bfs(target)
            elif self.path_finding_mode == "dfs":
                self.clyde.update_ghost_dfs(target)
            elif self.path_finding_mode == "astar":
                self.clyde.update_ghost_astar(target)
        elif self.clyde.state == Ghost.ghost_state.Scared:
            self.clyde.scared_move()

        self.check_ghost_collision(self.clyde)

        # Always update animation and state after movement
        self.clyde.update_animation()
        self.clyde.update_state()
        self.clyde.exit_scared_mode()
        self.clyde.exit_eaten_mode()

    def draw(self, screen):
        generate_board(screen)
        print_pellets(screen)
        self.pacman.draw(screen)
        if not self.pacman_died or self.death_stage == 1:
            self.blinky.draw(screen)
            self.pinky.draw(screen)
            self.inky.draw(screen)
            self.clyde.draw(screen)
        if self.show_paths:
            self.draw_ghost_paths(screen)
        self.draw_lives_and_score(screen)
        self.draw_buttons(screen)
        if self.game_over:
            game_over_text = self.game_over_font.render("GAME OVER", True, (255, 0, 0))
            text_rect = game_over_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            )
            screen.blit(game_over_text, text_rect)

    def put_ghosts_in_scare_mode(self):
        self.blinky.enter_scared_mode()
        self.pinky.enter_scared_mode()
        self.inky.enter_scared_mode()
        self.clyde.enter_scared_mode()

    def check_pellet_collision(self):
        tile_x = int(self.pacman.x // TILE_WIDTH)
        tile_y = int(self.pacman.y // TILE_HEIGHT)

        pellet_code = self.pellets[tile_y][tile_x]

        if pellet_code in (1, 2):
            if pellet_code == 1:
                self.pellets[tile_y][tile_x] = 0
                self.score += 10
            else:
                self.put_ghosts_in_scare_mode()
                self.pellets[tile_y][tile_x] = 0
                self.score += 50

    def check_ghost_collision(self, ghost):
        ghost_pos = (ghost.x // TILE_WIDTH, ghost.y // TILE_HEIGHT)
        pacman_pos = (self.pacman.x // TILE_WIDTH, self.pacman.y // TILE_HEIGHT)

        if ghost_pos == pacman_pos:
            if ghost.state == Ghost.ghost_state.Scared:
                self.score += 200
                ghost.enter_eaten_mode()
            elif ghost.state != Ghost.ghost_state.Eaten:
                self.lives -= 1
                if self.lives <= 0:
                    return True
                else:
                    self.pacman_died = True
                    self.death_stage = 1
                    self.death_timer = 0

        return False

    def pacman_done(self):
        if self.pellets_empty() >= 2660:
            return True

        if self.lives <= 0:
            return True

        return False

    def pellets_empty(self):
        for row in self.pellets:
            for pellet in row:
                if pellet in (1, 2):
                    return False
        return True

    def reset_positions(self):
        self.pacman.x = TILE_HEIGHT * 13
        self.pacman.y = TILE_WIDTH * 23
        self.pacman.direction = "stationary"

        self.blinky.x = TILE_HEIGHT * 14
        self.blinky.y = TILE_WIDTH * 11

        self.pinky.x = TILE_HEIGHT * 14
        self.pinky.y = TILE_WIDTH * 11

        self.inky.x = TILE_HEIGHT * 14
        self.inky.y = TILE_WIDTH * 13

        self.clyde.x = TILE_HEIGHT * 14
        self.clyde.y = TILE_WIDTH * 14

        # Reset ghost states
        self.blinky.reset_state()
        self.pinky.reset_state()
        self.inky.reset_state()
        self.clyde.reset_state()

    def draw_lives_and_score(self, screen):
        score_text = self.font.render(f"SCORE: {self.score}", True, (255, 255, 255))
        screen.blit(score_text, (400, TILE_HEIGHT * 31))
        life_icon = self.pacman.sprites["right"][1]
        start_x = 50
        y_pos = TILE_HEIGHT * 31
        spacing = 40
        for i in range(self.lives):
            screen.blit(life_icon, (start_x + i * spacing, y_pos))

    def draw_buttons(self, screen):
        # Define button colors
        path_colors = {
            "bfs": (0, 200, 255),
            "dfs": (255, 100, 100),
            "astar": (100, 255, 100),
        }

        agent_colors = {
            "reflex agent": (0, 200, 200),
            "minmax agent": (0, 200, 200),
            "abpruning agent": (0, 200, 200),
        }

        default_gray = (150, 150, 150)

        # Draw pathfinding buttons
        for mode, rect in [
            ("bfs", self.bfs_button_rect),
            ("dfs", self.dfs_button_rect),
            ("astar", self.astar_button_rect),
        ]:
            color = (
                path_colors[mode] if self.path_finding_mode == mode else default_gray
            )
            pygame.draw.rect(screen, color, rect, border_radius=8)

        # Draw agent buttons
        pygame.draw.rect(
            screen,
            (
                agent_colors["reflex agent"]
                if self.pacman_mode == "reflex agent"
                else default_gray
            ),
            self.reflex_agent_button_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            screen,
            (
                agent_colors["minmax agent"]
                if self.pacman_mode == "minmax agent"
                else default_gray
            ),
            self.minmax_agent_button_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            screen,
            (
                agent_colors["abpruning agent"]
                if self.pacman_mode == "abpruning agent"
                else default_gray
            ),
            self.abpruning_agent_button_rect,
            border_radius=8,
        )

        # Draw game mode buttons
        pygame.draw.rect(
            screen,
            (0, 200, 0) if self.game_mode == "manual" else default_gray,
            self.manual_button_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            screen,
            (0, 200, 0) if self.game_mode != "manual" else default_gray,
            self.autonomous_button_rect,
            border_radius=8,
        )

        # Render texts using a list of tuples instead of a dict
        button_texts = [
            (self.bfs_button_rect, "BFS"),
            (self.dfs_button_rect, "DFS"),
            (self.astar_button_rect, "A*"),
            (self.manual_button_rect, "Manual"),
            (self.autonomous_button_rect, "Autonomous"),
            (self.reflex_agent_button_rect, "Reflex Agent"),
            (self.minmax_agent_button_rect, "Min-Max"),
            (self.abpruning_agent_button_rect, "AB Pruning"),
        ]

        for rect, label in button_texts:
            text_surf = self.button_font.render(label, True, (255, 255, 255))
            screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def draw_ghost_paths(self, screen):
        tile_size = TILE_WIDTH
        ghost_colors = {
            "blinky": (255, 0, 0, 100),
            "pinky": (255, 105, 180, 100),
            "inky": (0, 255, 255, 100),
            "clyde": (255, 165, 0, 100),
        }

        for ghost, color in [
            (self.blinky, ghost_colors["blinky"]),
            (self.pinky, ghost_colors["pinky"]),
            (self.inky, ghost_colors["inky"]),
            (self.clyde, ghost_colors["clyde"]),
        ]:
            if hasattr(ghost, "path") and ghost.path:
                for tx, ty in ghost.path:
                    rect = pygame.Rect(
                        tx * tile_size, ty * tile_size, tile_size, tile_size
                    )
                    surface = pygame.Surface((tile_size, tile_size), pygame.SRCALPHA)
                    surface.fill(color)
                    screen.blit(surface, rect.topleft)

    def handle_button_click(self, mouse_pos):
        if self.bfs_button_rect.collidepoint(mouse_pos):
            self.path_finding_mode = "bfs"
            print(self.path_finding_mode)
        elif self.dfs_button_rect.collidepoint(mouse_pos):
            self.path_finding_mode = "dfs"
            print(self.path_finding_mode)
        elif self.astar_button_rect.collidepoint(mouse_pos):
            self.path_finding_mode = "astar"
            print(self.path_finding_mode)
        elif self.manual_button_rect.collidepoint(mouse_pos):
            self.game_mode = "manual"
            print(self.game_mode)
        elif self.autonomous_button_rect.collidepoint(mouse_pos):
            self.game_mode = "autonomous"
            print(self.game_mode)
        elif self.reflex_agent_button_rect.collidepoint(mouse_pos):
            self.pacman_mode = "reflex agent"
            print(self.pacman_mode)
        elif self.minmax_agent_button_rect.collidepoint(mouse_pos):
            self.pacman_mode = "minmax agent"
            print(self.pacman_mode)
        elif self.abpruning_agent_button_rect.collidepoint(mouse_pos):
            self.pacman_mode = "abpruning agent"
            print(self.pacman_mode)

        # -=--------------PACMAN AUTONOMOUS MOVEMENT --------------=-

    def evaluate_state(self, boards):
        directions = ["left", "right", "up", "down"]
        scored_directions = []

        ghosts = [self.pinky, self.inky, self.blinky, self.clyde]

        px = self.pacman.x // TILE_WIDTH
        py = self.pacman.y // TILE_HEIGHT

        for direction in directions:
            danger_score = 0
            scared_ghost_score = 0
            pellet_score = 0
            normal_pellet_score = 0
            can_move_score = 0
            revisit_penalty = 0

            # Check if the direction is valid (not a wall)
            test_x, test_y = px, py
            if direction == "left":
                test_x -= 1
            elif direction == "right":
                test_x += 1
            elif direction == "up":
                test_y -= 1
            elif direction == "down":
                test_y += 1

            if 0 <= test_y < len(boards) and 0 <= test_x < len(boards[0]):
                if boards[test_y][test_x] in (
                    0,
                    1,
                    2,
                    9,
                ):  # walkable (0=empty, 1=pellet, 2=power, 9=house)
                    can_move_score = 10  # strongly prefer valid moves

            for ghost in ghosts:
                gx = ghost.x // TILE_WIDTH
                gy = ghost.y // TILE_HEIGHT

                # Only consider ghosts that are not eaten
                if ghost.state == Ghost.ghost_state.Eaten:
                    continue

                dx = gx - px
                dy = gy - py

                # penalize based on closeness and direction if not eaten
                if ghost.state in (
                    Ghost.ghost_state.Chase,
                    Ghost.ghost_state.Scatter,
                ):
                    if direction == "left" and gy == py and gx < px:
                        danger_score -= 200 / (abs(dx) + 0.1)
                    elif direction == "right" and gy == py and gx > px:
                        danger_score -= 200 / (abs(dx) + 0.1)
                    elif direction == "up" and gx == px and gy < py:
                        danger_score -= 200 / (abs(dy) + 0.1)
                    elif direction == "down" and gx == px and gy > py:
                        danger_score -= 200 / (abs(dy) + 0.1)

                # scared ghosts = reward moving toward them
                elif ghost.state == Ghost.ghost_state.Scared:
                    if direction == "left" and gy == py and gx < px:
                        scared_ghost_score += 100 / (abs(dx) + 0.1)
                    elif direction == "right" and gy == py and gx > px:
                        scared_ghost_score += 100 / (abs(dx) + 0.1)
                    elif direction == "up" and gx == px and gy < py:
                        scared_ghost_score += 100 / (abs(dy) + 0.1)
                    elif direction == "down" and gx == px and gy > py:
                        scared_ghost_score += 100 / (abs(dy) + 0.1)

            # next position checking for power self.pellets looking up to 5 tiles ahead
            for i in range(1, 6):
                nx, ny = px, py
                if direction == "left":
                    nx -= i
                elif direction == "right":
                    nx += i
                elif direction == "up":
                    ny -= i
                elif direction == "down":
                    ny += i

                if 0 <= ny < len(boards) and 0 <= nx < len(boards[0]):
                    if boards[ny][nx] in [3, 4, 5, 6, 7, 8]:  # wall
                        break  # stop checking further in this direction

                    if self.pellets[ny][nx] == 2:  # power pellet
                        pellet_score += (
                            150 / i
                        )  # closer power self.pellets are weighted more
                    elif self.pellets[ny][nx] == 1:  # normal pellet
                        normal_pellet_score += (
                            20 / i
                        )  # closer normal self.pellets are weighted more

            if 0 <= test_y < len(boards) and 0 <= test_x < len(boards[0]):
                test_pos = (test_x, test_y)
                if test_pos in self.pacman.position_history[-5:]:
                    revisit_penalty = -100

            total_score = (
                danger_score
                + scared_ghost_score
                + pellet_score
                + normal_pellet_score
                + can_move_score
                + revisit_penalty
            )

            scored_directions.append((direction, total_score))
            print(f"Direction: {direction}, Score: {total_score}")

        current_pos = (px, py)
        self.pacman.position_history.append(current_pos)
        if len(self.pacman.position_history) > self.pacman.max_history:
            self.pacman.position_history.pop(0)

        return max(scored_directions, key=lambda x: x[1])

    def pacman_reflex_move(self, boards):
        # Get the best move based on current board state
        best_move = self.evaluate_state(boards)

        if best_move:
            self.pacman.direction = best_move[0]  # 'left', 'right', 'up', 'down'

    def pacman_minimax_move(self, boards):
        state = GameState(self)
        best_direction = self.minimax(state, 3, True, boards)  # depth of 3

        if best_direction:
            self.pacman.direction = best_direction

    def minimax(self, state, depth, maximizing_player, boards):
        import copy

        if depth == 0 or state.is_terminal():
            return state.evaluate()

        if maximizing_player:

            max_eval = float("-inf")
            best_direction = None

            for direction in ["left", "right", "up", "down"]:
                # Create new state with this move
                new_state = copy.deepcopy(state)
                old_pos = new_state.get_pacman_tile_pos()
                new_state.apply_pacman_move(direction, boards)
                new_pos = new_state.get_pacman_tile_pos()

                if old_pos == new_pos:
                    continue

                # Recursively evaluate this move
                eval_score = self.minimax(new_state, depth - 1, False, boards)

                if eval_score > max_eval:
                    max_eval = eval_score
                    best_direction = direction

            # Return direction at top level, score at deeper levels
            return best_direction if depth == 3 else max_eval
        else:
            new_state = copy.deepcopy(state)
            new_state.apply_ghost_moves_simple(boards)
            died = new_state.check_collisions()

            if died:
                return -5000

            return self.minimax(new_state, depth - 1, True, boards)

    def pacman_alphabeta_move(self, boards):
        state = GameState(self)
        alpha = float("-inf")
        beta = float("inf")

        best_direction = self.alphabeta(state, 3, True, alpha, beta, boards)

        if best_direction:
            self.pacman.direction = best_direction

    def alphabeta(self, state, depth, maximizing_player, alpha, beta, boards):
        import copy

        if depth == 0 or state.is_terminal():
            return state.evaluate()

        if maximizing_player:
            max_eval = float("-inf")
            best_direction = None

            for direction in ["left", "right", "up", "down"]:
                # Create new state with this move
                new_state = copy.deepcopy(state)
                old_pos = new_state.get_pacman_tile_pos()
                new_state.apply_pacman_move(direction, boards)
                new_pos = new_state.get_pacman_tile_pos()

                if old_pos == new_pos:
                    continue

                eval_score = self.alphabeta(
                    new_state, depth - 1, False, alpha, beta, boards
                )

                if eval_score > max_eval:
                    max_eval = eval_score
                    best_direction = direction

                # Alpha-beta pruning
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff - no need to check remaining moves

            # Return direction at top level, score at deeper levels
            return best_direction if depth == 3 else max_eval

        else:
            # Ghosts' turn - minimize score
            min_eval = float("inf")

            new_state = copy.deepcopy(state)
            new_state.apply_ghost_moves_simple(boards)
            died = new_state.check_collisions()

            if died:
                return -5000  # Heavy penalty for dying

            eval_score = self.alphabeta(new_state, depth - 1, True, alpha, beta, boards)
            min_eval = min(min_eval, eval_score)

            # Alpha-beta pruning
            beta = min(beta, eval_score)
            # Note: We only simulate one ghost configuration, so no loop to prune

            return min_eval
