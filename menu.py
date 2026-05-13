import pygame
import math

BLACK  = (0, 0, 0)
YELLOW = (255, 255, 0)
WHITE  = (255, 255, 255)
BLUE   = (33, 33, 255)
CYAN   = (0, 255, 255)
RED    = (255, 0, 0)
GRAY   = (150, 150, 150)
DARK   = (30, 30, 30)
GREEN  = (0, 220, 80)

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("monospace", 42, bold=True)
        self.font_big   = pygame.font.SysFont("monospace", 24, bold=True)
        self.font_med   = pygame.font.SysFont("monospace", 18)
        self.font_small = pygame.font.SysFont("monospace", 13)

        self.options = [
            ("manual",       "[ 1 ]  PLAY MANUAL",        WHITE),
            ("ai_bfs",       "[ 2 ]  AI MODE  -  BFS",    CYAN),
            ("ai_dijkstra",  "[ 3 ]  AI MODE  -  DIJKSTRA", GREEN),
            ("quit",         "[ Q ]  QUIT",                RED),
        ]

        self.selected = 0
        self.timer = 0

    def run(self):
        clock = pygame.time.Clock()
        while True:
            self.timer += 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        return self.options[self.selected][0]
                    elif event.key == pygame.K_1:
                        return "manual"
                    elif event.key == pygame.K_2:
                        return "ai_bfs"
                    elif event.key == pygame.K_3:
                        return "ai_dijkstra"
                    elif event.key == pygame.K_q:
                        return "quit"

            self._draw()
            clock.tick(60)

    def _draw(self):
        self.screen.fill(BLACK)
        for i in range(8):
            x = 30 + i * 75
            offset = math.sin(self.timer * 0.05 + i * 0.8) * 10
            pygame.draw.circle(self.screen, (40, 40, 40), (x, int(100 + offset)), 5)
            pygame.draw.circle(self.screen, (40, 40, 40), (x, int(580 + offset)), 5)

        t1 = self.font_title.render("PAC-MAN", True, YELLOW)
        shadow = self.font_title.render("PAC-MAN", True, (180, 130, 0))
        self.screen.blit(shadow, (600//2 - t1.get_width()//2 + 2, 52))
        self.screen.blit(t1, (600//2 - t1.get_width()//2, 50))
        sub = self.font_med.render("Design & Analysis of Algorithms  -  DAA Project", True, GRAY)
        self.screen.blit(sub, (600//2 - sub.get_width()//2, 105))

        pygame.draw.line(self.screen, BLUE, (40, 130), (560, 130), 2)
        y_desc = 145
        desc_lines = [
            ("Pacman AI  :", "BFS & Dijkstra", CYAN),
            ("Ghost AI   :", "BFS (Blinky) & DFS (lainnya)", RED),
        ]
        for label, desc, color in desc_lines:
            lbl = self.font_small.render(label, True, GRAY)
            dsc = self.font_small.render(desc, True, color)
            self.screen.blit(lbl, (50, y_desc))
            self.screen.blit(dsc, (170, y_desc))
            y_desc += 22

        pygame.draw.line(self.screen, BLUE, (40, y_desc + 5), (560, y_desc + 5), 2)
        y_start = 220
        for i, (key, label, color) in enumerate(self.options):
            is_selected = (i == self.selected)
            if is_selected:
                blink = math.sin(self.timer * 0.1) > 0
                box_color = (50, 50, 80) if blink else (30, 30, 60)
                pygame.draw.rect(self.screen, box_color, (60, y_start + i*60 - 8, 480, 44), border_radius=8)
                pygame.draw.rect(self.screen, color, (60, y_start + i*60 - 8, 480, 44), 2, border_radius=8)
            txt_color = color if is_selected else GRAY
            txt = self.font_big.render(label, True, txt_color)
            self.screen.blit(txt, (600//2 - txt.get_width()//2, y_start + i*60))

        pygame.draw.line(self.screen, BLUE, (40, 480), (560, 480), 2)
        ctrl_lines = [
            "Navigasi  :  W/S  atau  Arrow Up/Down",
            "Pilih     :  Enter / Spasi  atau  tekan angka langsung",
            "Dalam game:  WASD / Arrow Keys  (manual)  |  ESC  = kembali menu",
        ]
        for j, line in enumerate(ctrl_lines):
            ctrl = self.font_small.render(line, True, (100, 100, 100))
            self.screen.blit(ctrl, (600//2 - ctrl.get_width()//2, 490 + j*18))

        pac_x = 600//2 - 160 + int(math.sin(self.timer * 0.05) * 5)
        pac_y = 65
        mouth = abs(int(math.sin(self.timer * 0.15) * 35))
        import math as m
        points = [(pac_x, pac_y)]
        for step in range(31):
            angle = m.radians(mouth + (360 - 2*mouth) * step / 30)
            px = pac_x + 18 * m.cos(angle)
            py = pac_y + 18 * m.sin(angle)
            points.append((px, py))
        if len(points) >= 3:
            pygame.draw.polygon(self.screen, YELLOW, points)
            
        pygame.display.flip()
