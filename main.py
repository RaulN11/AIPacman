import pygame
from generate_board import print_background
import spritesheet
from utils import *
from game import Game
from board import pellets

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")

animation_sprites = spritesheet.spritesheet("./sprites/character-spritesheet.png")
background = print_background()

game = Game(animation_sprites)

screen.blit(background, (0, 0))
pygame.display.flip()

clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            game.handle_button_click(mouse_pos)
    if game.pacman_done(pellets):
        game.game_over = True

    keys = pygame.key.get_pressed()

    game.update(keys)
    screen.blit(background, (0, 0))
    game.draw(screen)

    # print(game.score)

    pygame.display.flip()
    clock.tick(60)
