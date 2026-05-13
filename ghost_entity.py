import pygame
import random
from collections import deque

CELL_SIZE = 28

GHOST_COLORS = [
    (255, 0, 0),
    (255, 182, 255),
    (0, 255, 255),
    (255, 165, 0),
]

FRIGHTENED_COLOR = (0, 0, 180)
FRIGHTENED_FLASH = (200, 200, 255)
DOOR_ROW = 8
DOOR_COL = 10

def _bfs(maze, sr, sc, gr, gc, block_house=True):
    rows, cols = len(maze), len(maze[0])
    q = deque([(sr, sc, [])])
    vis = {(sr, sc)}
    dirs = [(-1,0),(1,0),(0,-1),(0,1)]
    while q:
        r, c, path = q.popleft()
        if r == gr and c == gc:
            return path + [(r, c)]
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in vis:
                cell = maze[nr][nc]
                if cell == 1:
                    continue
                if cell == 4 and block_house:
                    continue
                vis.add((nr, nc))
                q.append((nr, nc, path + [(nr, nc)]))
    return []


def _dfs(maze, sr, sc, gr, gc, max_depth=40):
    rows, cols = len(maze), len(maze[0])
    stack = [(sr, sc, [], 0)]
    vis = {(sr, sc)}
    dirs = [(-1,0),(1,0),(0,-1),(0,1)]
    while stack:
        r, c, path, depth = stack.pop()
        if r == gr and c == gc:
            return path + [(r, c)]
        if depth >= max_depth:
            continue
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in vis:
                cell = maze[nr][nc]
                if cell == 1 or cell == 4:
                    continue
                vis.add((nr, nc))
                stack.append((nr, nc, path + [(nr, nc)], depth + 1))
    return []


class Ghost:
    def __init__(self, row, col, ghost_id=0):
        self.row = row
        self.col = col
        self.start_row = row
        self.start_col = col
        self.ghost_id = ghost_id
        self.color = GHOST_COLORS[ghost_id % len(GHOST_COLORS)]
        self.x = col * CELL_SIZE + CELL_SIZE // 2
        self.y = row * CELL_SIZE + CELL_SIZE // 2
        self.state = "in_house"
        self.state_timer = 0
        self.exit_delay = ghost_id * 60
        self.path = []
        self.direction = (0, 1)
        self.move_delay = 10
        self.move_timer = 0
        corners = [(1, 19), (1, 1), (20, 19), (20, 1)]
        self.scatter_target = corners[ghost_id % 4]

    def update(self, maze, pac_row, pac_col, pac_powered):
        self.state_timer += 1
        if self.state == "scatter" and self.state_timer > 200:
            self.state = "chase"
            self.state_timer = 0
            self.path = []
        elif self.state == "chase" and self.state_timer > 500:
            self.state = "scatter"
            self.state_timer = 0
            self.path = []

        if pac_powered and self.state not in ("dead", "in_house"):
            if self.state != "frightened":
                self.state = "frightened"
                self.path = []
        if not pac_powered and self.state == "frightened":
            self.state = "chase"
            self.state_timer = 0
            self.path = []

        self.move_timer += 1
        if self.move_timer < self.move_delay:
            return
        self.move_timer = 0

        self._step(maze, pac_row, pac_col)

    def _step(self, maze, pac_row, pac_col):
        if self.state == "in_house":
            if self.state_timer < self.exit_delay:
                return
            if not self.path:
                self.path = _bfs(maze, self.row, self.col, DOOR_ROW, DOOR_COL, block_house=False)
            if self.path:
                nr, nc = self.path.pop(0)
                if (nr, nc) != (self.row, self.col):
                    self.row, self.col = nr, nc
            if self.row == DOOR_ROW and self.col == DOOR_COL:
                self.state = "scatter"
                self.state_timer = 0
                self.path = []
            self._sync_pixel()
            return

        if self.state == "dead":
            if not self.path:
                self.path = _bfs(maze, self.row, self.col, self.start_row, self.start_col, block_house=False)
            if self.path:
                nr, nc = self.path.pop(0)
                if (nr, nc) != (self.row, self.col):
                    self.row, self.col = nr, nc
            if self.row == self.start_row and self.col == self.start_col:
                self.state = "in_house"
                self.state_timer = 0
                self.path = []
                self.exit_delay = 60
            self._sync_pixel()
            return

        if self.state == "frightened":
            self._random_step(maze)
            self._sync_pixel()
            return

        if self.state == "chase":
            if not self.path:
                if self.ghost_id == 0:
                    self.path = _bfs(maze, self.row, self.col, pac_row, pac_col)
                else:
                    depth = 30 + self.ghost_id * 10
                    self.path = _dfs(maze, self.row, self.col, pac_row, pac_col, depth)
            self._follow_path(maze)

        elif self.state == "scatter":
            sr, sc = self.scatter_target
            if not self.path:
                self.path = _bfs(maze, self.row, self.col, sr, sc)
            if self.path:
                self._follow_path(maze)
            else:
                self._random_step(maze)

        self._sync_pixel()

    def _follow_path(self, maze):
        if not self.path:
            self._random_step(maze)
            return
        nr, nc = self.path.pop(0)
        if (nr, nc) == (self.row, self.col):
            if self.path:
                nr, nc = self.path.pop(0)
            else:
                return
        if maze[nr][nc] != 1:
            self.direction = (nr - self.row, nc - self.col)
            self.row, self.col = nr, nc

    def _random_step(self, maze):
        rows, cols = len(maze), len(maze[0])
        dirs = [(-1,0),(1,0),(0,-1),(0,1)]
        opp = (-self.direction[0], -self.direction[1])
        choices = [d for d in dirs if d != opp]
        random.shuffle(choices)
        for dr, dc in choices:
            nr, nc = self.row + dr, self.col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if maze[nr][nc] not in (1, 4):
                    self.direction = (dr, dc)
                    self.row, self.col = nr, nc
                    return
        for dr, dc in dirs:
            nr, nc = self.row + dr, self.col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if maze[nr][nc] not in (1, 4):
                    self.direction = (dr, dc)
                    self.row, self.col = nr, nc
                    return

    def _sync_pixel(self):
        self.x = self.col * CELL_SIZE + CELL_SIZE // 2
        self.y = self.row * CELL_SIZE + CELL_SIZE // 2

    def check_collision(self, pac_row, pac_col, pac_powered):
        if self.state in ("dead", "in_house"):
            return None
        if self.row == pac_row and self.col == pac_col:
            if pac_powered:
                self.state = "dead"
                self.path = []
                return "dead_ghost"
            else:
                return "dead_pacman"
        return None

    def draw(self, surface, offset_y=0, power_timer=0):
        x, y = self.x, self.y + offset_y
        r = CELL_SIZE // 2 - 2

        if self.state == "frightened":
            color = FRIGHTENED_FLASH if (power_timer < 80 and (power_timer // 12) % 2 == 0) else FRIGHTENED_COLOR
        elif self.state == "dead":
            color = (70, 70, 70)
        else:
            color = self.color

        pygame.draw.ellipse(surface, color, (x-r, y-r, r*2, r*2))
        pygame.draw.rect(surface, color, (x-r, y, r*2, r))

        pts = []
        nw = 3
        for i in range(nw*2+1):
            wx = x - r + i * r * 2 / (nw * 2)
            wy = (y + r) if i % 2 == 0 else (y + r - 4)
            pts.append((wx, wy))
        pts += [(x+r, y+r+1), (x-r, y+r+1)]
        pygame.draw.polygon(surface, color, pts)

        if self.state == "dead":
            pygame.draw.line(surface, (255,255,255), (x-6,y-4),(x-2,y), 2)
            pygame.draw.line(surface, (255,255,255), (x-2,y-4),(x-6,y), 2)
            pygame.draw.line(surface, (255,255,255), (x+2,y-4),(x+6,y), 2)
            pygame.draw.line(surface, (255,255,255), (x+6,y-4),(x+2,y), 2)
        elif self.state == "frightened":
            pygame.draw.circle(surface, (100,200,255), (x-5, y-3), 3)
            pygame.draw.circle(surface, (100,200,255), (x+5, y-3), 3)
        else:
            pygame.draw.circle(surface, (255,255,255), (x-5, y-3), 4)
            pygame.draw.circle(surface, (255,255,255), (x+5, y-3), 4)
            dr, dc = self.direction if self.direction != (0,0) else (0,1)
            pygame.draw.circle(surface, (0,0,180), (x-5+dc*2, y-3+dr*2), 2)
            pygame.draw.circle(surface, (0,0,180), (x+5+dc*2, y-3+dr*2), 2)