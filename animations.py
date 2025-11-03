import pygame
import spritesheet

animation_sprites = spritesheet.spritesheet("./sprites/character-spritesheet.png")

pacman_right = pygame.transform.scale(animation_sprites.image_at((502, 337, 8, 8), (0, 0, 0)), (30,30))