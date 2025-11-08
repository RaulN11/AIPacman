from board import boards
from utils import *

class Player:

    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.direction = direction
    def position(self, x, y):
        tile_x = int(x // TILE_WIDTH)
        tile_y = int(y // TILE_HEIGHT)
    def can_move(self, x, y):
        tile_x = int(x // TILE_WIDTH)
        tile_y = int(y // TILE_HEIGHT)

        if tile_y < 0 or tile_y >= len(boards) or tile_x < 0 or tile_x >= len(boards[0]):
            return False

        return boards[tile_y][tile_x] == 0

    def move_left(self):
        new_x = self.x - TILE_WIDTH
        if self.can_move(new_x, self.y):
            self.x = new_x
        else:
            print("Blocked:", new_x, self.y)

    def move_right(self):
        new_x = self.x + TILE_WIDTH
        if self.can_move(new_x, self.y):
            self.x = new_x
        else:
            print("Blocked:", new_x, self.y)

    def move_up(self):
        new_y = self.y - TILE_HEIGHT
        if self.can_move(self.x, new_y):
            self.y = new_y
        else:
            print("Blocked:", new_y, self.y)

    def move_down(self):
        new_y = self.y + TILE_HEIGHT
        if self.can_move(self.x, new_y):
            self.y = new_y
        else:
            print("Blocked:", new_y, self.y)
    
    def move_player(self):
        match self.direction:
            case "right":
                self.move_right()
            case "left":
                self.move_left()
            case "up":
                self.move_up()
            case "down":
                self.move_down()
            case "eaten right":
                self.move_right()
            case "eaten left":
                self.move_left()
            case "eaten up":
                self.move_up()
            case "eaten down":
                self.move_down()


