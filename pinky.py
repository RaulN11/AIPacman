import pygame
from utils import *
from ghost import *


class Pinky(Ghost):
    def __init__(self, x, y, spritesheet):
        super().__init__(x, y, "Scatter")
        self.state_timer = 0
        self.scared_timer = 0

        RIGHT_1 = pygame.transform.scale(
            spritesheet.image_at((201, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        RIGHT_2 = pygame.transform.scale(
            spritesheet.image_at((218, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_1 = pygame.transform.scale(
            spritesheet.image_at((286, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_2 = pygame.transform.scale(
            spritesheet.image_at((303, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_1 = pygame.transform.scale(
            spritesheet.image_at((235, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_2 = pygame.transform.scale(
            spritesheet.image_at((252, 83, 16, 16), (0, 0, 0)),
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

    def find_target(self, pacman, board):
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
                if current_pos != (1, 1):
                    return (1, 1)
                if current_pos == (1, 1):
                    self.start_patrolling = True
                    return (1, 5)

            if self.start_patrolling == True:
                if current_pos == (1, 5):
                    return (6, 5)
                if current_pos == (6, 5):
                    return (6, 1)
                if current_pos == (6, 1):
                    return (1, 1)
                if current_pos == (1, 1):
                    return (1, 5)

        elif self.state == Ghost.ghost_state.Chase:
            self.resting = False
            self.start_patrolling = False
            match pacman.direction:
                case "right":
                    target_x = min(tile_x_pacman + 4, 26)
                    target_y = tile_y_pacman
                case "left":
                    target_x = max(tile_x_pacman - 4, 1)
                    target_y = tile_y_pacman
                case "down":
                    target_x = tile_x_pacman
                    target_y = min(tile_y_pacman + 4, 29)
                case "up":
                    target_x = max(tile_x_pacman - 4, 1)
                    target_y = max(tile_y_pacman - 4, 1)
                case _:
                    target_x = tile_x_pacman
                    target_y = tile_y_pacman

            if board[target_y][target_x] in [3, 4, 5, 6, 7, 8, 9]:
                return pacman_pos

            return (target_x, target_y)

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
