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
        }

        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = ANIMATION_SPEED

    def update_animation(self):
        self.animation_timer += 1
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.frame_index = (self.frame_index + 1) % len(
                self.sprites[self.direction]
            )

    def draw(self, screen):
        screen.blit(
            self.sprites[self.direction][self.frame_index], (self.x - 5, self.y - 5)
        )
