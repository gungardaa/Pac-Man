import pygame
from algorithms import bfs_find_nearest_dot, dijkstra_find_nearest_dot
import heapq
import math

CELL_SIZE = 28

def _bfs_avoid_ghosts(maze, start_row, start_col, ghost_positions, danger_radius=3):
    rows = len(maze)
    cols = len(maze[0])
    danger_cells = set()
    for gr, gc in ghost_positions:
        for dr in range(-danger_radius, danger_radius + 1):
            for dc in range(-danger_radius, danger_radius + 1):
                if abs(dr) + abs(dc) <= danger_radius:
                    nr, nc = gr + dr, gc + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        danger_cells.add((nr, nc))

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    from collections import deque
    queue = deque()
    queue.append((start_row, start_col, []))
    visited = set()
    visited.add((start_row, start_col))

    while queue:
        row, col, path = queue.popleft()
        if maze[row][col] == 2 or maze[row][col] == 3:
            return path + [(row, col)]

        for dr, dc in directions:
            new_row = row + dr
            new_col = col + dc

            if 0 <= new_row < rows and 0 <= new_col < cols:
                if (new_row, new_col) not in visited:
                    if maze[new_row][new_col] != 1:
                        if (new_row, new_col) not in danger_cells:
                            visited.add((new_row, new_col))
                            queue.append((new_row, new_col, path + [(new_row, new_col)]))

    return bfs_find_nearest_dot(maze, start_row, start_col)


def _dijkstra_avoid_ghosts(maze, start_row, start_col, ghost_positions, danger_radius=3, penalty=20):
    rows = len(maze)
    cols = len(maze[0])
    danger_cost = {}
    for gr, gc in ghost_positions:
        for dr in range(-danger_radius, danger_radius + 1):
            for dc in range(-danger_radius, danger_radius + 1):
                dist = abs(dr) + abs(dc)
                if dist <= danger_radius:
                    nr, nc = gr + dr, gc + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        cell_penalty = penalty * (danger_radius - dist + 1)
                        if (nr, nc) not in danger_cost or danger_cost[(nr, nc)] < cell_penalty:
                            danger_cost[(nr, nc)] = cell_penalty

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    pq = [(0, start_row, start_col, [])]
    dist_map = {}
    dist_map[(start_row, start_col)] = 0

    while pq:
        cost, row, col, path = heapq.heappop(pq)
        if cost > dist_map.get((row, col), float('inf')):
            continue

        if maze[row][col] == 2 or maze[row][col] == 3:
            return path + [(row, col)]

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if maze[nr][nc] != 1:
                    step_cost = 1 + danger_cost.get((nr, nc), 0)
                    new_cost = cost + step_cost
                    if new_cost < dist_map.get((nr, nc), float('inf')):
                        dist_map[(nr, nc)] = new_cost
                        heapq.heappush(pq, (new_cost, nr, nc, path + [(nr, nc)]))

    return []

class Pacman:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * CELL_SIZE + CELL_SIZE // 2
        self.y = row * CELL_SIZE + CELL_SIZE // 2
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.speed = 3
        self.move_timer = 0
        self.move_delay = 8
        self.alive = True
        self.powered_up = False
        self.power_timer = 0
        self.power_duration = 300
        self.mouth_angle = 45
        self.mouth_open = True
        self.anim_timer = 0
        self.ai_path = []
        self.ai_recalculate = True

    def set_direction(self, dr, dc):
        self.next_direction = (dr, dc)

    def try_move(self, maze):
        self.move_timer += 1
        if self.move_timer < self.move_delay:
            return False

        self.move_timer = 0
        rows = len(maze)
        cols = len(maze[0])
        moved = False
        if self.next_direction != (0, 0):
            nr = self.row + self.next_direction[0]
            nc = self.col + self.next_direction[1]
            nc = nc % cols
            if maze[nr][nc] != 1:
                self.direction = self.next_direction
                self.row = nr
                self.col = nc
                moved = True

        if not moved and self.direction != (0, 0):
            nr = self.row + self.direction[0]
            nc = self.col + self.direction[1]
            nc = nc % cols
            if 0 <= nr < rows and maze[nr][nc] != 1:
                self.row = nr
                self.col = nc
                moved = True

        target_x = self.col * CELL_SIZE + CELL_SIZE // 2
        target_y = self.row * CELL_SIZE + CELL_SIZE // 2
        self.x = target_x
        self.y = target_y

        return moved

    def ai_move(self, maze, mode="bfs", ghosts=None):
        self.move_timer += 1
        if self.move_timer < self.move_delay:
            return False

        self.move_timer = 0
        ghost_positions = []
        if ghosts:
            for g in ghosts:
                if g.state not in ("dead", "in_house", "frightened"):
                    ghost_positions.append((g.row, g.col))

        if not self.ai_path or self.ai_recalculate:
            if ghost_positions:
                if mode == "bfs":
                    path = _bfs_avoid_ghosts(maze, self.row, self.col, ghost_positions)
                else:
                    path = _dijkstra_avoid_ghosts(maze, self.row, self.col, ghost_positions)
            else:
                if mode == "bfs":
                    path = bfs_find_nearest_dot(maze, self.row, self.col)
                else:
                    path = dijkstra_find_nearest_dot(maze, self.row, self.col)

            self.ai_path = path
            self.ai_recalculate = False

        if not self.ai_path:
            return False

        next_pos = self.ai_path.pop(0)
        next_row, next_col = next_pos
        if next_row == self.row and next_col == self.col:
            if self.ai_path:
                next_pos = self.ai_path.pop(0)
                next_row, next_col = next_pos
            else:
                return False

        dr = next_row - self.row
        dc = next_col - self.col
        self.direction = (dr, dc)
        self.row = next_row
        self.col = next_col
        self.x = self.col * CELL_SIZE + CELL_SIZE // 2
        self.y = self.row * CELL_SIZE + CELL_SIZE // 2

        return True

    def eat(self, maze):
        cell = maze[self.row][self.col]
        score = 0
        if cell == 2:
            maze[self.row][self.col] = 0
            score = 10
            self.ai_recalculate = True
        elif cell == 3:
            maze[self.row][self.col] = 0
            score = 50
            self.powered_up = True
            self.power_timer = self.power_duration
            self.ai_recalculate = True

        return score

    def update_power(self):
        if self.powered_up:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.powered_up = False

    def update_animation(self):
        self.anim_timer += 1
        if self.anim_timer > 5:
            self.anim_timer = 0
            if self.mouth_open:
                self.mouth_angle -= 10
                if self.mouth_angle <= 5:
                    self.mouth_open = False
            else:
                self.mouth_angle += 10
                if self.mouth_angle >= 45:
                    self.mouth_open = True

    def draw(self, surface, offset_y=0):
        x = self.x
        y = self.y + offset_y
        radius = CELL_SIZE // 2 - 2

        color = (255, 255, 0)
        if self.powered_up:
            if self.power_timer > 60 or (self.power_timer // 10) % 2 == 0:
                color = (255, 200, 0)

        base_angle = 0
        if self.direction == (0, 1):    base_angle = 0     # kanan
        elif self.direction == (0, -1): base_angle = 180   # kiri
        elif self.direction == (-1, 0): base_angle = 90    # atas
        elif self.direction == (1, 0):  base_angle = 270   # bawah

        start_angle = math.radians(base_angle + self.mouth_angle)
        end_angle = math.radians(base_angle - self.mouth_angle)
        points = [(x, y)]
        steps = 30
        for i in range(steps + 1):
            angle = start_angle + (end_angle - start_angle) * i / steps
            px = x + radius * math.cos(angle)
            py = y - radius * math.sin(angle)
            points.append((px, py))

        if len(points) >= 3:
            pygame.draw.polygon(surface, color, points)

        eye_offset_angle = math.radians(base_angle + 60)
        eye_x = x + (radius * 0.5) * math.cos(eye_offset_angle)
        eye_y = y - (radius * 0.5) * math.sin(eye_offset_angle)
        pygame.draw.circle(surface, (0, 0, 0), (int(eye_x), int(eye_y)), 2)