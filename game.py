from pacman import Pacman
from utils import *
import pygame
from board import pellets
from generate_board import print_background, generate_board, print_pellets
from blinky import Blinky
from ghost import Ghost


class Game:
    def __init__(self, spritesheet):
        self.score = 0
        self.lives = 3

        self.pacman = Pacman(TILE_HEIGHT * 13, TILE_WIDTH * 23, spritesheet)
        self.blinky = Blinky(TILE_HEIGHT * 14, TILE_WIDTH * 11, spritesheet)

    def update(self, keys):

        if keys[pygame.K_LEFT]:
            self.pacman.direction = "left"
        elif keys[pygame.K_RIGHT]:
            self.pacman.direction = "right"
        elif keys[pygame.K_UP]:
            self.pacman.direction = "up"
        elif keys[pygame.K_DOWN]:
            self.pacman.direction = "down"

        # pacman updates
        self.check_pellet_collision()
        self.pacman.update_animation()
        self.pacman.move_player()

        # blinky updates
        if self.blinky.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.blinky.find_target(self.pacman.x, self.pacman.y)
            self.blinky.update_ghost(target)
        elif self.blinky.state == Ghost.ghost_state.Scared:
            self.blinky.scared_move()

        # Always update animation and state after movement
        self.blinky.update_animation()
        self.blinky.update_state()
        self.blinky.exit_scared_mode()
        self.blinky.exit_eaten_mode()

    def draw(self, screen):
        generate_board(screen)
        print_pellets(screen)
        self.pacman.draw(screen)
        self.blinky.draw(screen)

    def check_pellet_collision(self):
        tile_x = int(self.pacman.x // TILE_WIDTH)
        tile_y = int(self.pacman.y // TILE_HEIGHT)

        pellet_code = pellets[tile_y][tile_x]

        if pellet_code in (1, 2):
            if pellet_code == 1:
                pellets[tile_y][tile_x] = 0
                self.score += 10
            else:
                self.blinky.enter_scared_mode()
                pellets[tile_y][tile_x] = 0
                self.score += 50

    def pacman_done(self):
        blinky_pos = (self.blinky.x // TILE_WIDTH, self.blinky.y // TILE_HEIGHT)
        pacman_pos = (self.pacman.x // TILE_WIDTH, self.pacman.y // TILE_HEIGHT)
        if self.score == 2660:
            return True
        if blinky_pos == pacman_pos:
            if self.blinky.state == Ghost.ghost_state.Scared:
                self.score += 200
                self.blinky.enter_eaten_mode()
            print("Lives: ", self.lives + 1)
            if not self.lives:
                return True

        return False
