from player import Player
from enum import Enum
import pygame
from utils import *
from board import boards
from collections import deque


class Ghost(Player):
    ghost_state = Enum('State', ['Scatter', 'Chase', 'Scared', 'Eaten'])

    def __init__(self, x, y, state):
        super().__init__(x, y, "right")
        self.state = self.ghost_state[state]
        self.target = None
        self.start_patrolling = False

    def can_move(self, x, y):
        """Override to allow ghosts to move through ghost house gate"""
        tile_x = int(x // TILE_WIDTH)
        tile_y = int(y // TILE_HEIGHT)

        if tile_y < 0 or tile_y >= len(boards) or tile_x < 0 or tile_x >= len(boards[0]):
            return False

        cell = boards[tile_y][tile_x]
        return cell == 0 or cell == 9

    def update_ghost(self, target):
        """BFS pathfinding and movement in one function"""
        self.target = target

        if target is None:
            self.move_player()
            return

        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT

        if self.x == tile_x * TILE_WIDTH and self.y == tile_y * TILE_HEIGHT:
            # BFS to find next direction
            start = (tile_x, tile_y)
            end = target

            if start != end:
                queue = deque([start])
                visited = {start}
                came_from = {}

                # BFS search
                while queue:
                    current = queue.popleft()

                    if current == end:
                        # Backtrack to find first step
                        while came_from[current] != start:
                            current = came_from[current]

                        # Convert first step to direction
                        dx = current[0] - start[0]
                        dy = current[1] - start[1]

                        if dx > 0:
                            self.direction = "right"
                        elif dx < 0:
                            self.direction = "left"
                        elif dy > 0:
                            self.direction = "down"
                        elif dy < 0:
                            self.direction = "up"
                        break

                    # Check 4 neighbors
                    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        neighbor = (current[0] + dx, current[1] + dy)
                        nx, ny = neighbor

                        # Validate neighbor
                        if (neighbor not in visited and
                                0 <= ny < len(boards) and
                                0 <= nx < len(boards[0]) and
                                boards[ny][nx] in (0, 9)):
                            visited.add(neighbor)
                            came_from[neighbor] = current
                            queue.append(neighbor)

        self.move_player()