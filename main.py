import pygame
from generate_board import print_background, generate_board, SCREEN_WIDTH, SCREEN_HEIGHT

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")

background = print_background()
screen.blit(background, (0, 0))
generate_board(screen)
pygame.display.flip()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.blit(background, (0, 0))
    generate_board(screen)
    pygame.display.flip()

pygame.quit()
