import pygame
# from animations import pacman_right
from generate_board import print_background, generate_board, print_pellets
import spritesheet
from utils import *


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")

animation_sprites = spritesheet.spritesheet("./sprites/character-spritesheet.png")

pacman_right = pygame.transform.scale(animation_sprites.image_at((503, 337, 16, 16), (0, 0, 0)), (30,30))

background = print_background()
screen.blit(background, (0, 0))
generate_board(screen)
pygame.display.flip()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # screen.blit(pacman_right, (30,30))
    generate_board(screen)
    print_pellets(screen)

    pygame.display.flip()

pygame.quit()
