import pygame
from generate_board import print_background, generate_board, print_pellets
import spritesheet
from utils import *
from pacman import Pacman


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")


animation_sprites = spritesheet.spritesheet("./sprites/character-spritesheet.png")


background = print_background()
screen.blit(background, (0, 0))
generate_board(screen)
pygame.display.flip()


pacman = Pacman(TILE_HEIGHT, TILE_WIDTH, animation_sprites)



clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        pacman.direction = "left"
        pacman.move_left()
    elif keys[pygame.K_RIGHT]:
        pacman.direction = "right"
        pacman.move_right()
    elif keys[pygame.K_UP]:
        pacman.direction = "up"
        pacman.move_up()
    elif keys[pygame.K_DOWN]:
        pacman.direction = "down"
        pacman.move_down()

    screen.blit(background, (0, 0))
    generate_board(screen)
    print_pellets(screen)

    
    pacman.update_animation()
    pacman.draw(screen)

    pygame.display.flip()

    clock.tick(15) 

pygame.quit()
