from collections import deque
import heapq

def bfs_find_nearest_dot(maze, start_row, start_col):
    rows = len(maze)
    cols = len(maze[0])

    directions = [(-1,0), (1,0), (0,-1), (0,1)]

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
                    if maze[new_row][new_col] != 1:  # bukan tembok
                        visited.add((new_row, new_col))
                        queue.append((new_row, new_col, path + [(new_row, new_col)]))

    return []  # tidak ada dot tersisa


def bfs_find_path(maze, start_row, start_col, goal_row, goal_col, allow_house=False):
    rows = len(maze)
    cols = len(maze[0])

    directions = [(-1,0), (1,0), (0,-1), (0,1)]

    queue = deque()
    queue.append((start_row, start_col, []))

    visited = set()
    visited.add((start_row, start_col))

    while queue:
        row, col, path = queue.popleft()
        if row == goal_row and col == goal_col:
            return path + [(row, col)]

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                cell = maze[nr][nc]
                blocked = (cell == 1) or (cell == 4 and not allow_house)
                if (nr, nc) not in visited and not blocked:
                    visited.add((nr, nc))
                    queue.append((nr, nc, path + [(nr, nc)]))

    return []


def dfs_find_path(maze, start_row, start_col, goal_row, goal_col, max_depth=50):
    rows = len(maze)
    cols = len(maze[0])

    directions = [(-1,0), (1,0), (0,-1), (0,1)]

    stack = [(start_row, start_col, [], 0)]
    visited = set()
    visited.add((start_row, start_col))

    while stack:
        row, col, path, depth = stack.pop()
        if row == goal_row and col == goal_col:
            return path + [(row, col)]

        if depth >= max_depth:
            continue

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if (nr, nc) not in visited and maze[nr][nc] != 1 and maze[nr][nc] != 4:
                    visited.add((nr, nc))
                    stack.append((nr, nc, path + [(nr, nc)], depth + 1))

    return []


def dijkstra_find_nearest_dot(maze, start_row, start_col):
    rows = len(maze)
    cols = len(maze[0])

    directions = [(-1,0), (1,0), (0,-1), (0,1)]

    pq = [(0, start_row, start_col, [])]
    dist = {}
    dist[(start_row, start_col)] = 0

    while pq:
        cost, row, col, path = heapq.heappop(pq)
        if cost > dist.get((row, col), float('inf')):
            continue

        if maze[row][col] == 2 or maze[row][col] == 3:
            return path + [(row, col)]

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if maze[nr][nc] != 1:
                    new_cost = cost + 1  # semua edge = 1
                    if new_cost < dist.get((nr, nc), float('inf')):
                        dist[(nr, nc)] = new_cost
                        heapq.heappush(pq, (new_cost, nr, nc, path + [(nr, nc)]))

    return []