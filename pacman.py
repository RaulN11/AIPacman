from player import Player
from utils import *
import pygame


class Pacman(Player):
    def __init__(self, x, y, spritesheet):

        SPRITE_1 = pygame.transform.scale(
            spritesheet.image_at((503, 354, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        SPRITE_2 = pygame.transform.scale(
            spritesheet.image_at((503, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        SPRITE_3 = pygame.transform.scale(
            spritesheet.image_at((503, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_1 = pygame.transform.scale(
            spritesheet.image_at((401, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_2 = pygame.transform.scale(
            spritesheet.image_at((418, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_3 = pygame.transform.scale(
            spritesheet.image_at((435, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_4 = pygame.transform.scale(
            spritesheet.image_at((452, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_5 = pygame.transform.scale(
            spritesheet.image_at((469, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_6 = pygame.transform.scale(
            spritesheet.image_at((486, 320, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_7 = pygame.transform.scale(
            spritesheet.image_at((401, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_8 = pygame.transform.scale(
            spritesheet.image_at((418, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_9 = pygame.transform.scale(
            spritesheet.image_at((435, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_10 = pygame.transform.scale(
            spritesheet.image_at((452, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_11 = pygame.transform.scale(
            spritesheet.image_at((469, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        EATEN_12 = pygame.transform.scale(
            spritesheet.image_at((486, 337, 16, 16), (0, 0, 0)),
            (SCALE_FACTOR, SCALE_FACTOR),
        )
        super().__init__(x, y, "stationary")

        self.sprites = {
            "stationary": [SPRITE_1, SPRITE_2, SPRITE_3],
            "right": [SPRITE_1, SPRITE_2, SPRITE_3],
            "left": [
                pygame.transform.rotate(SPRITE_1, ROTATE_LEFT),
                pygame.transform.rotate(SPRITE_2, ROTATE_LEFT),
                pygame.transform.rotate(SPRITE_3, ROTATE_LEFT),
            ],
            "up": [
                pygame.transform.rotate(SPRITE_1, ROTATE_UP),
                pygame.transform.rotate(SPRITE_2, ROTATE_UP),
                pygame.transform.rotate(SPRITE_3, ROTATE_UP),
            ],
            "down": [
                pygame.transform.rotate(SPRITE_1, ROTATE_DOWN),
                pygame.transform.rotate(SPRITE_2, ROTATE_DOWN),
                pygame.transform.rotate(SPRITE_3, ROTATE_DOWN),
            ],
            "eaten": [
                EATEN_1,
                EATEN_2,
                EATEN_3,
                EATEN_4,
                EATEN_5,
                EATEN_6,
                EATEN_7,
                EATEN_8,
                EATEN_9,
                EATEN_10,
                EATEN_11,
                EATEN_12,
            ],
        }

        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = ANIMATION_SPEED
        self.position_history = []
        self.max_history = 10

    def update_animation(self):
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.frame_index = (self.frame_index + 1) % len(
                self.sprites[self.direction]
            )

    def draw(self, screen):

        num_frames = len(self.sprites[self.direction])
        if num_frames > 0:
            safe_index = self.frame_index % num_frames
            screen.blit(
                self.sprites[self.direction][safe_index], (self.x - 8, self.y - 8)
            )
