import pygame
from utils import *
from ghost import *


class Inky(Ghost):
    def __init__(self, x, y, spritesheet):
        super().__init__(x, y, "Scatter")
        self.state_timer = 0
        self.scared_timer = 0
        self.state_duration = {"Chase": 200, "Scatter": 150}

        RIGHT_1 = pygame.transform.scale(
            spritesheet.image_at((401, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        RIGHT_2 = pygame.transform.scale(
            spritesheet.image_at((418, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_1 = pygame.transform.scale(
            spritesheet.image_at((486, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        UP_2 = pygame.transform.scale(
            spritesheet.image_at((503, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_1 = pygame.transform.scale(
            spritesheet.image_at((435, 83, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        DOWN_2 = pygame.transform.scale(
            spritesheet.image_at((452, 83, 16, 16), (0, 0, 0)),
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

    def find_target(self, pacman, blinky, board):
        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT
        current_pos = (tile_x, tile_y)
        pacman_x = pacman.x
        pacman_y = pacman.y
        tile_x_pacman = pacman_x // TILE_WIDTH
        tile_y_pacman = pacman_y // TILE_HEIGHT
        tile_x_blinky = int(blinky.x // TILE_WIDTH)
        tile_y_blinky = int(blinky.y // TILE_HEIGHT)
        pacman_pos = (tile_x_pacman, tile_y_pacman)

        if self.state == Ghost.ghost_state.Scatter:
            self.resting = False

            if self.start_patrolling == False:
                if current_pos != (26, 29):
                    return (26, 29)
                if current_pos == (26, 29):
                    self.start_patrolling = True
                    return (12, 29)

            if self.start_patrolling == True:
                if current_pos == (12, 29):
                    return (15, 29)
                if current_pos == (15, 29):
                    return (15, 26)
                if current_pos == (15, 26):
                    return (18, 26)
                if current_pos == (18, 26):
                    return (18, 23)
                if current_pos == (18, 23):
                    return (21, 23)
                if current_pos == (21, 23):
                    return (21, 26)
                if current_pos == (21, 26):
                    return (26, 26)
                if current_pos == (26, 26):
                    return (26, 29)
                if current_pos == (26, 29):
                    return (12, 29)

        elif self.state == Ghost.ghost_state.Chase:
            self.resting = False
            self.start_patrolling = False
            if pacman.direction == "up":
                intermediate_tile = (tile_x_pacman - 2, tile_y_pacman - 2)
            elif pacman.direction == "down":
                intermediate_tile = (tile_x_pacman, tile_y_pacman + 2)
            elif pacman.direction == "left":
                intermediate_tile = (tile_x_pacman - 2, tile_y_pacman)
            elif pacman.direction == "right":
                intermediate_tile = (tile_x_pacman + 2, tile_y_pacman)
            else:
                intermediate_tile = (tile_x_pacman, tile_y_pacman)

            vector_x = intermediate_tile[0] - tile_x_blinky
            vector_y = intermediate_tile[1] - tile_y_blinky

            target_x = tile_x_blinky + 2 * vector_x
            target_y = tile_y_blinky + 2 * vector_y

            target_x = max(0, min(target_x, 27))
            target_y = max(0, min(target_y, 30))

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
