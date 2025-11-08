from player import Player
from enum import Enum
import pygame
from utils import *
class Ghost(Player):
    ghost_state=Enum('State', ['Scatter', 'Chase', 'Scared', 'Eaten'])
    def __init__(self, x, y, state):
        super().__init__(x, y, "stationary")
        self.state = state
