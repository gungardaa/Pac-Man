import pygame
import sys
from map_data import get_fresh_maze, count_dots, ROWS, COLS
from pacman_entity import Pacman
from ghost_entity import Ghost

CELL_SIZE = 28
OFFSET_Y = 80
BLACK   = (0, 0, 0)
BLUE    = (33, 33, 255)
YELLOW  = (255, 255, 0)
WHITE   = (255, 255, 255)
RED     = (255, 0, 0)
CYAN    = (0, 255, 255)

class Game:
    def __init__(self, screen, clock, mode):
        self.screen = screen
        self.clock = clock
        self.mode = mode
        self.maze = get_fresh_maze()
        self.total_dots = count_dots(self.maze)
        self.pacman = Pacman(16, 10)
        self.ghosts = [
            Ghost(9, 9,  ghost_id=0),
            Ghost(9, 10, ghost_id=1),
            Ghost(9, 11, ghost_id=2),
            Ghost(10, 10, ghost_id=3),
        ]
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.win = False
        self.font_big = pygame.font.SysFont("monospace", 28, bold=True)
        self.font_med = pygame.font.SysFont("monospace", 20)
        self.font_small = pygame.font.SysFont("monospace", 14)
        self.start_timer = 120
        self.death_timer = 0
        self.flash_count = 0
        self.ghost_score_multi = 1
        self.algo_name = "BFS" if mode == "ai_bfs" else ("Dijkstra" if mode == "ai_dijkstra" else "Manual")

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"

                    if self.mode == "manual" and not self.game_over and not self.win:
                        if event.key == pygame.K_UP or event.key == pygame.K_w:
                            self.pacman.set_direction(-1, 0)
                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                            self.pacman.set_direction(1, 0)
                        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            self.pacman.set_direction(0, -1)
                        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            self.pacman.set_direction(0, 1)

                    if self.game_over or self.win:
                        if event.key == pygame.K_r:
                            self.__init__(self.screen, self.clock, self.mode)
                        elif event.key == pygame.K_m:
                            return "menu"

            if not self.game_over and not self.win:
                if self.start_timer > 0:
                    self.start_timer -= 1
                elif self.death_timer > 0:
                    self.death_timer -= 1
                    if self.death_timer == 0:
                        self._respawn()
                else:
                    self._update()

            self._draw()
            self.clock.tick(60)

    def _update(self):
        prev_ghost_positions = [(g.row, g.col) for g in self.ghosts]
        if self.mode == "manual":
            self.pacman.try_move(self.maze)
        elif self.mode == "ai_bfs":
            self.pacman.ai_move(self.maze, mode="bfs", ghosts=self.ghosts)
        elif self.mode == "ai_dijkstra":
            self.pacman.ai_move(self.maze, mode="dijkstra", ghosts=self.ghosts)

        self.pacman.update_power()
        self.pacman.update_animation()

        pts = self.pacman.eat(self.maze)
        if pts > 0:
            self.score += pts
            if pts == 50:
                self.ghost_score_multi = 1

        if count_dots(self.maze) == 0:
            self.win = True
            return

        for i, ghost in enumerate(self.ghosts):
            if ghost.state in ("dead", "in_house"):
                continue
            if self.pacman.row == ghost.row and self.pacman.col == ghost.col:
                if self.pacman.powered_up:
                    ghost.state = "dead"
                    ghost.path = []
                    ghost_pts = 200 * self.ghost_score_multi
                    self.score += ghost_pts
                    self.ghost_score_multi *= 2
                else:
                    self._pacman_dies()
                    return

        for ghost in self.ghosts:
            ghost.update(self.maze, self.pacman.row, self.pacman.col,
                         self.pacman.powered_up)

        for i, ghost in enumerate(self.ghosts):
            result = ghost.check_collision(self.pacman.row, self.pacman.col,
                                           self.pacman.powered_up)
            if result == "dead_pacman":
                self._pacman_dies()
                return
            elif result == "dead_ghost":
                ghost_pts = 200 * self.ghost_score_multi
                self.score += ghost_pts
                self.ghost_score_multi *= 2

            if result is None and ghost.state not in ("dead", "in_house"):
                if (ghost.row == self.pacman.row and ghost.col == self.pacman.col):
                    pass
                elif (prev_ghost_positions[i][0] == self.pacman.row and
                      prev_ghost_positions[i][1] == self.pacman.col):
                    if self.pacman.powered_up:
                        if ghost.state not in ("dead", "in_house"):
                            ghost.state = "dead"
                            ghost.path = []
                            ghost_pts = 200 * self.ghost_score_multi
                            self.score += ghost_pts
                            self.ghost_score_multi *= 2
                    else:
                        if ghost.state not in ("dead", "in_house", "frightened"):
                            self._pacman_dies()
                            return

    def _pacman_dies(self):
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            self.death_timer = 90

    def _respawn(self):
        self.pacman = Pacman(16, 10)
        self.ghosts = [
            Ghost(9, 9,  ghost_id=0),
            Ghost(9, 10, ghost_id=1),
            Ghost(9, 11, ghost_id=2),
            Ghost(10, 10, ghost_id=3),
        ]
        self.start_timer = 90

    def _draw(self):
        self.screen.fill(BLACK)
        self._draw_maze()
        
        for ghost in self.ghosts:
            ghost.draw(self.screen, OFFSET_Y, self.pacman.power_timer)

        self.pacman.draw(self.screen, OFFSET_Y)        
        self._draw_hud()

        if self.start_timer > 0:
            self._draw_overlay("READY!", YELLOW)

        if self.game_over:
            self._draw_overlay("GAME OVER", RED)
            hint = self.font_small.render("[R] Restart  [M] Menu  [ESC] Keluar", True, WHITE)
            self.screen.blit(hint, (600//2 - hint.get_width()//2, 400))

        if self.win:
            self._draw_overlay("YOU WIN!", CYAN)
            hint = self.font_small.render("[R] Restart  [M] Menu  [ESC] Keluar", True, WHITE)
            self.screen.blit(hint, (600//2 - hint.get_width()//2, 400))

        pygame.display.flip()

    def _draw_maze(self):
        for row in range(ROWS):
            for col in range(COLS):
                cell = self.maze[row][col]
                x = col * CELL_SIZE
                y = row * CELL_SIZE + OFFSET_Y

                if cell == 1:
                    pygame.draw.rect(self.screen, BLUE, (x+1, y+1, CELL_SIZE-2, CELL_SIZE-2))
                    pygame.draw.rect(self.screen, (0, 0, 180), (x, y, CELL_SIZE, CELL_SIZE), 1)
                elif cell == 2:
                    cx = x + CELL_SIZE // 2
                    cy = y + CELL_SIZE // 2
                    pygame.draw.circle(self.screen, (255, 220, 180), (cx, cy), 3)
                elif cell == 3:
                    cx = x + CELL_SIZE // 2
                    cy = y + CELL_SIZE // 2
                    blink = (pygame.time.get_ticks() // 300) % 2
                    if blink:
                        pygame.draw.circle(self.screen, WHITE, (cx, cy), 7)
                        pygame.draw.circle(self.screen, YELLOW, (cx, cy), 5)

    def _draw_hud(self):
        pygame.draw.rect(self.screen, (20, 20, 20), (0, 0, 600, OFFSET_Y))
        pygame.draw.line(self.screen, BLUE, (0, OFFSET_Y-2), (600, OFFSET_Y-2), 2)

        score_txt = self.font_med.render(f"SCORE: {self.score}", True, WHITE)
        self.screen.blit(score_txt, (10, 10))
        lives_txt = self.font_small.render("LIVES:", True, WHITE)
        self.screen.blit(lives_txt, (10, 40))
        for i in range(self.lives):
            pygame.draw.circle(self.screen, YELLOW, (75 + i * 22, 48), 8)

        lvl_txt = self.font_med.render(f"LEVEL {self.level}", True, YELLOW)
        self.screen.blit(lvl_txt, (600//2 - lvl_txt.get_width()//2, 10))

        if self.mode != "manual":
            algo_txt = self.font_small.render(f"AI MODE: {self.algo_name}", True, CYAN)
            self.screen.blit(algo_txt, (600 - algo_txt.get_width() - 10, 10))
            ghost_txt = self.font_small.render("Ghost: BFS/DFS", True, (255, 150, 150))
            self.screen.blit(ghost_txt, (600 - ghost_txt.get_width() - 10, 28))
        else:
            ctrl_txt = self.font_small.render("WASD / Arrow Keys", True, (150, 150, 150))
            self.screen.blit(ctrl_txt, (600 - ctrl_txt.get_width() - 10, 10))

        esc_txt = self.font_small.render("[ESC] Menu", True, (100, 100, 100))
        self.screen.blit(esc_txt, (600 - esc_txt.get_width() - 10, 60))

        if self.pacman.powered_up:
            pw_txt = self.font_small.render(f"POWER UP! {self.pacman.power_timer // 60 + 1}s", True, YELLOW)
            self.screen.blit(pw_txt, (300 - pw_txt.get_width()//2, 45))

    def _draw_overlay(self, text, color):
        overlay = pygame.Surface((600, 60), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 330))

        txt = self.font_big.render(text, True, color)
        self.screen.blit(txt, (600//2 - txt.get_width()//2, 340))
