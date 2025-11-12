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


class Game:
    def __init__(self, spritesheet):
        self.score = 0
        self.lives = 3
        self.font = pygame.font.SysFont("arial", 24, bold=True)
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

    def update(self, keys):
        if self.game_over:
            return

        if self.pacman_died:
            self.start_death_sequence()
            return

        if keys[pygame.K_LEFT]:
            self.pacman.direction = "left"
        elif keys[pygame.K_RIGHT]:
            self.pacman.direction = "right"
        elif keys[pygame.K_UP]:
            self.pacman.direction = "up"
        elif keys[pygame.K_DOWN]:
            self.pacman.direction = "down"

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
        self.draw_pathfinding_buttons(screen)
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

        pellet_code = pellets[tile_y][tile_x]

        if pellet_code in (1, 2):
            if pellet_code == 1:
                pellets[tile_y][tile_x] = 0
                self.score += 10
            else:
                self.put_ghosts_in_scare_mode()
                pellets[tile_y][tile_x] = 0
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
        if self.score >= 2660:
            return True

        if self.lives <= 0:
            return True

        return False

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

    def draw_pathfinding_buttons(self, screen):
        if self.path_finding_mode == "bfs":
            bfs_color = (0, 200, 255)
            dfs_color = (100, 100, 100)
            astar_color = (100, 100, 100)
        elif self.path_finding_mode == "dfs":
            bfs_color = (100, 100, 100)
            dfs_color = (255, 100, 100)
            astar_color = (100, 100, 100)
        elif self.path_finding_mode == "astar":
            bfs_color = (100, 100, 100)
            dfs_color = (100, 100, 100)
            astar_color = (100, 255, 100)

        pygame.draw.rect(screen, bfs_color, self.bfs_button_rect, border_radius=8)
        pygame.draw.rect(screen, dfs_color, self.dfs_button_rect, border_radius=8)
        pygame.draw.rect(screen, astar_color, self.astar_button_rect, border_radius=8)

        bfs_text = self.button_font.render("BFS", True, (255, 255, 255))
        dfs_text = self.button_font.render("DFS", True, (255, 255, 255))
        astar_text = self.button_font.render("A*", True, (255, 255, 255))

        screen.blit(
            bfs_text,
            bfs_text.get_rect(center=self.bfs_button_rect.center),
        )
        screen.blit(
            dfs_text,
            dfs_text.get_rect(center=self.dfs_button_rect.center),
        )
        screen.blit(
            astar_text,
            astar_text.get_rect(center=self.astar_button_rect.center),
        )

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
