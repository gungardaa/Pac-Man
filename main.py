import pygame
import sys
from game import Game
from menu import Menu

def main():
    pygame.init()
    pygame.display.set_caption("Pacman")

    screen = pygame.display.set_mode((600, 700))
    clock = pygame.time.Clock()

    menu = Menu(screen)

    while True:
        mode = menu.run()
        if mode == "quit":
            break

        game = Game(screen, clock, mode)
        result = game.run()

        if result == "quit":
            break

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
