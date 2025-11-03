"""
team33 Josh Raul
Generate and draw the Pac-Man board.
"""

import pygame
from board import boards
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 660
def print_background():
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    tile_size = 20
    width, height = background.get_size()
    c1 = (50, 50, 50)
    c2 = (64, 64, 64)

    for x in range((width + tile_size - 1) // tile_size):
        for y in range((height + tile_size - 1) // tile_size):
            rect = (x * tile_size, y * tile_size, tile_size, tile_size)
            color = c1 if (x + y) % 2 == 0 else c2
            pygame.draw.rect(background, color, rect)

    return background


def generate_board(screen):
    tile_width = 20
    tile_height = 20
    color='pink'
    for i, row in enumerate(boards):
        for j, cell in enumerate(row):
            if cell == 1:
                pygame.draw.circle(screen, 'white', (j * tile_height, i * tile_width), 4)
            if cell == 2:
                pygame.draw.circle(screen, 'white', (j * tile_height, i * tile_width), 8)
            if cell == 3:
                pygame.draw.line(screen, color, (j * tile_height , i * tile_width),
                                 (j * tile_height, i * tile_width + tile_width), 3)