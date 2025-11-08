"""
team33 Josh Raul
Generate and draw the Pac-Man board.
"""

import pygame
from board import boards, pellets
from utils import *


def print_background():
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    width, height = background.get_size()
    c1 = (50, 50, 50)
    c2 = (64, 64, 64)

    # generating grid like backround
    for x in range((width + TILE_WIDTH - 1) // TILE_WIDTH):
        for y in range((height + TILE_HEIGHT - 1) // TILE_HEIGHT):
            rect = (x * TILE_WIDTH, y * TILE_HEIGHT, TILE_WIDTH, TILE_HEIGHT)
            color = c1 if (x + y) % 2 == 0 else c2
            pygame.draw.rect(background, color, rect)

    return background


def generate_board(screen):
    wall_thickness = 3
    color = "pink"
    for i, row in enumerate(boards):
        for j, cell in enumerate(row):
            x, y = j * TILE_WIDTH, i * TILE_HEIGHT

            # 3: Vertical Wall
            if cell == 3:
                pygame.draw.line(
                    screen,
                    color,
                    (x + HW, y),
                    (x + HW, y + TILE_HEIGHT),
                    wall_thickness,
                )

            # 4: Horizontal Wall
            if cell == 4:
                pygame.draw.line(
                    screen, color, (x, y + HH), (x + TILE_WIDTH, y + HH), wall_thickness
                )

            # 5: Corner - Top Right
            if cell == 5:
                # Top segment
                pygame.draw.line(
                    screen, color, (x + HW, y + HH), (x, y + HH), wall_thickness
                )
                # Right segment
                pygame.draw.line(
                    screen,
                    color,
                    (x + HW, y + HH),
                    (x + HW, y + TILE_HEIGHT),
                    wall_thickness,
                )

            # 6: Corner - Top Left
            if cell == 6:
                # Top segment
                pygame.draw.line(
                    screen,
                    color,
                    (x + HW, y + HH),
                    (x + TILE_WIDTH, y + HH),
                    wall_thickness,
                )
                # Left segment
                pygame.draw.line(
                    screen,
                    color,
                    (x + HW, y + HH),
                    (x + HW, y + TILE_HEIGHT),
                    wall_thickness,
                )

            # 7: Corner - Bottom Left
            if cell == 7:
                # Bottom segment
                pygame.draw.line(
                    screen,
                    color,
                    (x + HW, y + HH),
                    (x + TILE_WIDTH, y + HH),
                    wall_thickness,
                )
                # Left segment
                pygame.draw.line(
                    screen, color, (x + HH, y), (x + HH, y + HH), wall_thickness
                )

            # 8: Corner - Bottom Right
            if cell == 8:
                # Bottom segment
                pygame.draw.line(
                    screen, color, (x, y + HH), (x + HW, y + HH), wall_thickness
                )
                # Right segment
                pygame.draw.line(
                    screen, color, (x + HW, y), (x + HW, y + HH), wall_thickness
                )

            # 9: Ghost house gate
            if cell == 9:
                pygame.draw.line(
                    screen,
                    "cyan",
                    (x, y + HH),
                    (x + TILE_WIDTH, y + HH),
                    wall_thickness,
                )


def print_pellets(screen):
    for i, row in enumerate(pellets):
        for j, cell in enumerate(row):
            x, y = j * TILE_WIDTH, i * TILE_HEIGHT
            center_x, center_y = x + HW, y + HH

            if cell == 1:
                # Small pellet
                pygame.draw.circle(screen, "white", (center_x, center_y), 4)
            if cell == 2:
                # Power pellet
                pygame.draw.circle(screen, "white", (center_x, center_y), 8)
