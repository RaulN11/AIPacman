import pygame
from utils import *
from ghost import *


class Blinky(Ghost):
    def __init__(self, x, y, spritesheet):
        super().__init__(x, y, "Scatter")
        self.state_timer = 0
        self.scared_timer = 0

        RIGHT_1 = pygame.transform.scale(
            spritesheet.image_at((1, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        RIGHT_2 = pygame.transform.scale(
            spritesheet.image_at((18, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_1 = pygame.transform.scale(
            spritesheet.image_at((103, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_2 = pygame.transform.scale(
            spritesheet.image_at((120, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_1 = pygame.transform.scale(
            spritesheet.image_at((35, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_2 = pygame.transform.scale(
            spritesheet.image_at((52, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        LEFT_1 = pygame.transform.flip(RIGHT_1, True, False)
        LEFT_2 = pygame.transform.flip(RIGHT_2, True, False)
        EATEN_RIGHT = pygame.transform.scale(
            spritesheet.image_at((201, 269, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_UP = pygame.transform.scale(
            spritesheet.image_at((269, 269, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_DOWN = pygame.transform.scale(
            spritesheet.image_at((235, 269, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_LEFT = pygame.transform.flip(EATEN_RIGHT, True, False)
        SCARED_1 = pygame.transform.scale(
            spritesheet.image_at((201, 168, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        SCARED_2 = pygame.transform.scale(
            spritesheet.image_at((218, 168, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )

        self.sprites = {
            "right": [RIGHT_1, RIGHT_2],
            "left": [LEFT_1, LEFT_2],
            "up": [UP_1, UP_2],
            "down": [DOWN_1, DOWN_2],
            "stationary": [LEFT_1, LEFT_2],
            "eaten right": [EATEN_RIGHT],
            "eaten down": [EATEN_DOWN],
            "eaten up": [EATEN_UP],
            "eaten left": [EATEN_LEFT],
            "scared right": [SCARED_1, SCARED_2],
            "scared up": [SCARED_1, SCARED_2],
            "scared down": [SCARED_1, SCARED_2],
            "scared left": [SCARED_1, SCARED_2],
        }
        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = ANIMATION_SPEED

    def find_target(self, pacman):
        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT
        current_pos = (tile_x, tile_y)
        pacman_x = pacman.x
        pacman_y = pacman.y
        tile_x_pacman = pacman_x // TILE_WIDTH
        tile_y_pacman = pacman_y // TILE_HEIGHT
        pacman_pos = (tile_x_pacman, tile_y_pacman)

        if self.state == Ghost.ghost_state.Scatter:
            self.resting = False

            if self.start_patrolling == False:
                if current_pos != (26, 1):
                    return (26, 1)
                if current_pos == (26, 1):
                    self.start_patrolling = True
                    return (26, 5)

            if self.start_patrolling == True:
                if current_pos == (26, 5):
                    return (21, 5)
                if current_pos == (21, 5):
                    return (21, 1)
                if current_pos == (21, 1):
                    return (26, 1)
                if current_pos == (26, 1):
                    return (26, 5)

        elif self.state == Ghost.ghost_state.Chase:
            self.resting = False
            self.start_patrolling = False
            return pacman_pos

        elif self.state == Ghost.ghost_state.Eaten:
            self.start_patrolling = False
            if current_pos == (14, 14):
                self.resting = True
            return (14, 14)
        elif self.state == Ghost.ghost_state.Scared:
            self.start_patrolling = False

        return None

    def exit_eaten_mode(self):
        if self.state == Ghost.ghost_state.Eaten:
            tile_x = self.x // TILE_WIDTH
            tile_y = self.y // TILE_HEIGHT
            current_pos = (tile_x, tile_y)
            if current_pos == (14, 14):
                self.state = Ghost.ghost_state.Chase
                self.state_timer = 0
                self.move_frequency = 7
                self.resting = False
