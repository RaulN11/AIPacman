from pacman import Pacman
from utils import *
import pygame
from board import pellets
from generate_board import print_background, generate_board, print_pellets


class Game: 
    def __init__(self, spritesheet):
        self.score = 0
        self.lives = 3
        self.game_over = False

        self.pacman = pacman = Pacman(TILE_HEIGHT * 13, TILE_WIDTH * 23, spritesheet)



    def update(self, keys):
        if self.game_over:
            return
            
        if keys[pygame.K_LEFT]:
            self.pacman.direction = "left"
            self.pacman.move_left()
        elif keys[pygame.K_RIGHT]:
            self.pacman.direction = "right"
            self.pacman.move_right()
        elif keys[pygame.K_UP]:
            self.pacman.direction = "up"
            self.pacman.move_up()
        elif keys[pygame.K_DOWN]:
            self.pacman.direction = "down"
            self.pacman.move_down()

        self.check_pellet_collision()
        self.pacman.update_animation()


    def draw(self, screen):
        generate_board(screen)
        print_pellets(screen)
        self.pacman.draw(screen)


    def check_pellet_collision(self):
        tile_x = int(self.pacman.x // TILE_WIDTH)
        tile_y = int(self.pacman.y // TILE_HEIGHT)

        pellet_code = pellets[tile_y][tile_x]

        if pellet_code in (1, 2):
            if pellet_code == 1:
                pellets[tile_y][tile_x] = 0
                self.score += 10
            else:
                pellets[tile_y][tile_x] = 0
                self.score += 50
            


