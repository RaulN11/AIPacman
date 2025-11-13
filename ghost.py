from xmlrpc.client import FastParser

from player import Player
from enum import Enum
import pygame
from utils import *
from board import boards
from collections import deque
from queue import PriorityQueue


class Ghost(Player):
    ghost_state = Enum("State", ["Scatter", "Chase", "Scared", "Eaten"])

    def __init__(self, x, y, state):

        super().__init__(x, y, "left")
        self.state = self.ghost_state[state]
        self.target = None
        self.start_patrolling = False
        self.resting = False
        self.state_duration = {"Chase": 1200, "Scatter": 420}
        self.path = []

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

        cell = boards[tile_y][tile_x]
        return cell == 0 or cell == 9

    def update_ghost_bfs(self, target):
        self.target = target

        if target is None:
            self.move_player()
            return

        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT

        start = (tile_x, tile_y)
        end = target

        if start != end:
            queue = deque([start])
            visited = {start}
            came_from = {}
            while queue:
                current = queue.popleft()

                if current == end:

                    path = []
                    while came_from[current] != start:
                        path.append(current)
                        current = came_from[current]
                    path.append(start)
                    path.reverse()

                    self.path = path
                    if len(path) > 1:
                        dx = current[0] - start[0]
                        dy = current[1] - start[1]

                        if self.state == Ghost.ghost_state.Eaten:
                            if dx > 0:
                                self.direction = "eaten right"
                            elif dx < 0:
                                self.direction = "eaten left"
                            elif dy > 0:
                                self.direction = "eaten down"
                            elif dy < 0:
                                self.direction = "eaten up"
                            break

                        if dx > 0:
                            self.direction = "right"
                        elif dx < 0:
                            self.direction = "left"
                        elif dy > 0:
                            self.direction = "down"
                        elif dy < 0:
                            self.direction = "up"
                        break

                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    neighbor = (current[0] + dx, current[1] + dy)
                    nx, ny = neighbor
                    if (
                        neighbor not in visited
                        and 0 <= ny < len(boards)
                        and 0 <= nx < len(boards[0])
                        and boards[ny][nx] in (0, 9)
                    ):
                        visited.add(neighbor)
                        came_from[neighbor] = current
                        queue.append(neighbor)
        if not self.resting:
            self.move_player()

    def update_ghost_dfs(self, target):
        self.target = target

        if target is None:
            self.move_player()
            return

        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT

        start = (tile_x, tile_y)
        end = target

        if start != end:
            stack = [start]
            visited = {start}
            came_from = {}
            while stack:
                current = stack.pop()

                if current == end:

                    path = []
                    while came_from[current] != start:
                        path.append(current)
                        current = came_from[current]
                    path.append(start)
                    path.reverse()

                    self.path = path
                    if len(path) > 1:
                        dx = current[0] - start[0]
                        dy = current[1] - start[1]

                        if self.state == Ghost.ghost_state.Eaten:
                            if dx > 0:
                                self.direction = "eaten right"
                            elif dx < 0:
                                self.direction = "eaten left"
                            elif dy > 0:
                                self.direction = "eaten down"
                            elif dy < 0:
                                self.direction = "eaten up"
                            break

                        if dx > 0:
                            self.direction = "right"
                        elif dx < 0:
                            self.direction = "left"
                        elif dy > 0:
                            self.direction = "down"
                        elif dy < 0:
                            self.direction = "up"
                        break

                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    neighbor = (current[0] + dx, current[1] + dy)
                    nx, ny = neighbor
                    if (
                        neighbor not in visited
                        and 0 <= ny < len(boards)
                        and 0 <= nx < len(boards[0])
                        and boards[ny][nx] in (0, 9)
                    ):
                        visited.add(neighbor)
                        came_from[neighbor] = current
                        stack.append(neighbor)
        if not self.resting:
            self.move_player()

    def is_at_intersection(self):
        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT
        num_of_neighbors = 0

        if tile_x + 1 < len(boards[0]) and boards[tile_y][tile_x + 1] == 0:
            num_of_neighbors += 1
        if tile_x - 1 >= 0 and boards[tile_y][tile_x - 1] == 0:
            num_of_neighbors += 1
        if tile_y + 1 < len(boards) and boards[tile_y + 1][tile_x] == 0:
            num_of_neighbors += 1
        if tile_y - 1 >= 0 and boards[tile_y - 1][tile_x] == 0:
            num_of_neighbors += 1

        return num_of_neighbors >= 2

    def get_neighbors(self):
        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT
        neighbors = []
        if tile_x + 1 < len(boards[0]) and boards[tile_y][tile_x + 1] == 0:
            neighbors.append((tile_x + 1, tile_y))
        if tile_x - 1 >= 0 and boards[tile_y][tile_x - 1] == 0:
            neighbors.append((tile_x - 1, tile_y))
        if tile_y + 1 < len(boards) and boards[tile_y + 1][tile_x] == 0:
            neighbors.append((tile_x, tile_y + 1))
        if tile_y - 1 >= 0 and boards[tile_y - 1][tile_x] == 0:
            neighbors.append((tile_x, tile_y - 1))

        return neighbors

    def scared_move(self):
        import random

        tile_x = self.x // TILE_WIDTH
        tile_y = self.y // TILE_HEIGHT

        if self.is_at_intersection():
            neighbors = self.get_neighbors()
            if neighbors:
                next_tile = random.choice(neighbors)

                dx = next_tile[0] - tile_x
                dy = next_tile[1] - tile_y

                if dx > 0 and self.direction != "scared left":
                    self.direction = "scared right"
                elif dx < 0 and self.direction != "scared right":
                    self.direction = "scared left"
                elif dy > 0 and self.direction != "scared up":
                    self.direction = "scared down"
                elif dy < 0 and self.direction != "scared down":
                    self.direction = "scared up"

        self.move_player()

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

    def update_state(self):
        self.state_timer += 1
        if self.state == Ghost.ghost_state.Scatter:
            if self.state_timer >= self.state_duration["Scatter"]:
                self.state_timer = 0
                self.state = Ghost.ghost_state.Chase
        elif self.state == Ghost.ghost_state.Chase:
            if self.state_timer >= self.state_duration["Chase"]:
                self.state_timer = 0
                self.state = Ghost.ghost_state.Scatter

    def reset_state(self):
        self.state = Ghost.ghost_state.Scatter
        self.state_timer = 0
        self.scared_timer = 0
        self.start_patrolling = False
        self.resting = False

    def enter_scared_mode(self):
        if self.state != Ghost.ghost_state.Eaten:
            self.state = Ghost.ghost_state.Scared
            self.scared_timer = 480
            self.move_frequency = 12
            if "scared" not in self.direction:
                parts = self.direction.split(" ")
                base = parts[-1] if parts else "right"
                self.direction = f"scared {base}"

    def exit_scared_mode(self):
        if self.state == Ghost.ghost_state.Scared:
            self.move_frequency = 7
            self.scared_timer -= 1
            if self.scared_timer <= 0:
                self.state = Ghost.ghost_state.Chase
                self.scared_timer = 0
                self.start_patrolling = False

    def enter_eaten_mode(self):
        if self.state != Ghost.ghost_state.Eaten:
            self.state = Ghost.ghost_state.Eaten
            self.move_frequency = 3

    def h_manhattan_distance(self, p1: tuple[int, int], p2: tuple[int, int]) -> float:
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def update_ghost_astar(self, target):
        if target is None:
            self.move_player()
            return

        start = (self.x // TILE_WIDTH, self.y // TILE_HEIGHT)
        end = target

        if start == end:
            if not self.resting:
                self.move_player()
            return

        open_heap = PriorityQueue()
        count = 0
        open_heap.put((0, count, start))

        came_from = {}
        g_score = {start: 0}
        f_score = {start: self.h_manhattan_distance(start, end)}
        in_open = {start}

        while not open_heap.empty():
            current = open_heap.get()[2]
            in_open.remove(current)

            if current == end:
                # Reconstruct path
                path = []
                node = current
                while node in came_from:
                    path.append(node)
                    node = came_from[node]
                path.append(start)
                path.reverse()
                self.path = path

                # Determine first move for direction
                if len(path) > 1:
                    next_tile = path[1]
                    dx = next_tile[0] - start[0]
                    dy = next_tile[1] - start[1]

                    if self.state == Ghost.ghost_state.Eaten:
                        if dx > 0:
                            self.direction = "eaten right"
                        elif dx < 0:
                            self.direction = "eaten left"
                        elif dy > 0:
                            self.direction = "eaten down"
                        elif dy < 0:
                            self.direction = "eaten up"
                    else:
                        if dx > 0:
                            self.direction = "right"
                        elif dx < 0:
                            self.direction = "left"
                        elif dy > 0:
                            self.direction = "down"
                        elif dy < 0:
                            self.direction = "up"
                break

            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                neighbor = (current[0] + dx, current[1] + dy)
                nx, ny = neighbor

                if (
                    0 <= ny < len(boards)
                    and 0 <= nx < len(boards[0])
                    and boards[ny][nx] in (0, 9)
                ):
                    tentative_g = g_score[current] + 1
                    if tentative_g < g_score.get(neighbor, float("inf")):
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        f_score[neighbor] = tentative_g + self.h_manhattan_distance(
                            neighbor, end
                        )
                        if neighbor not in in_open:
                            count += 1
                            open_heap.put((f_score[neighbor], count, neighbor))
                            in_open.add(neighbor)

        if not self.resting:
            self.move_player()
