from board import boards
from utils import *


class Player:

    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.direction = direction
        self.move_counter = 0
        self.move_frequency = 6

    def position(self):
        tile_x = int(self.x // TILE_WIDTH)
        tile_y = int(self.y // TILE_HEIGHT)
        return (tile_x, tile_y)

    def can_move(self, x, y):
        tile_x = int(x // TILE_WIDTH)
        tile_y = int(y // TILE_HEIGHT)

        if (
            tile_y < 0
            or tile_y >= len(boards)
            or tile_x < 0
            or tile_x >= len(boards[0])
        ):
            return False

        return boards[tile_y][tile_x] == 0

    def move_left(self):

        # tunnel logic
        current_position = self.position()
        if current_position == (0, 14):
            new_x = self.x + 27 * TILE_WIDTH
            self.x = new_x
            return

        new_x = self.x - TILE_WIDTH
        if self.can_move(new_x, self.y):
            self.x = new_x
        else:
            print("Blocked:", new_x, self.y)

    def move_right(self):

        # tunnel logic
        current_position = self.position()
        if current_position == (27, 14):
            new_x = self.x - 27 * TILE_WIDTH
            self.x = new_x
            return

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
        self.move_counter += 1
        if self.move_counter >= self.move_frequency:
            self.move_counter = 0
            direction_parts = self.direction.split(" ")
            base_direction = direction_parts[-1]

            match base_direction:
                case "right":
                    self.move_right()
                case "left":
                    self.move_left()
                case "up":
                    self.move_up()
                case "down":
                    self.move_down()
