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

        self.pacman = Pacman(TILE_HEIGHT * 13, TILE_WIDTH * 23, spritesheet)
        self.blinky = Blinky(TILE_HEIGHT * 14, TILE_WIDTH * 11, spritesheet)
        self.pinky = Pinky(TILE_HEIGHT * 14, TILE_WIDTH * 11, spritesheet)
        self.inky = Inky(TILE_HEIGHT * 14, TILE_WIDTH * 13, spritesheet)
        self.clyde = Clyde(TILE_HEIGHT * 14, TILE_WIDTH * 14, spritesheet)

        self.pacman.move_frequency = 5
        self.blinky.move_frequency = 7
        self.pinky.move_frequency = 7
        self.inky.move_frequency = 7
        self.clyde.move_frequency = 7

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

        self.check_ghost_collision(self.blinky)
        self.check_ghost_collision(self.pinky)
        self.check_ghost_collision(self.inky)
        self.update_ghosts()

    def update_ghosts(self):
        # blinky updates
        if self.blinky.state in (
            Ghost.ghost_state.Scatter,
            Ghost.ghost_state.Chase,
            Ghost.ghost_state.Eaten,
        ):
            target = self.blinky.find_target(self.pacman)
            self.blinky.update_ghost(target)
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
            self.pinky.update_ghost(target)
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
            self.inky.update_ghost(target)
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
            self.clyde.update_ghost(target)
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
        self.blinky.draw(screen)
        self.pinky.draw(screen)
        self.inky.draw(screen)
        self.clyde.draw(screen)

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
                    self.reset_positions()

        return False

    def pacman_done(self):
        if self.score == 2660:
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
