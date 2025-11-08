import pygame
from spritesheet import *
from utils import *
from ghost import *

class Blinky(Ghost):
    def find_target(self):
        if self.state == self.state.Scatter:
            self.target = ()


    def __init__(self, x, y, state, target):
        super().__init__(x,y,'Scatter')
        self.target = self.find_target()

