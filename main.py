import pygame
import random
import math
from board import Board, SIZE
from ai import Solver
from test import Test

# --- Configuration ---
TILE_SIZE = 100
GAP = 10
BOARD_WIDTH = SIZE * TILE_SIZE + (SIZE + 1) * GAP
SIDEBAR_WIDTH = 250
WINDOW_WIDTH = BOARD_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_WIDTH

# Colors
BG_COLOR = (187, 173, 160)
EMPTY_COLOR = (205, 193, 180)
TEXT_COLOR = (119, 110, 101)
SIDEBAR_COLOR = (238, 228, 218)

TILE_COLORS = {
    2: (238, 228, 218), 4: (237, 224, 200), 8: (242, 177, 121),
    16: (245, 149, 99), 32: (246, 124, 95), 64: (246, 94, 59),
    128: (237, 207, 114), 256: (237, 204, 97), 512: (237, 200, 80),
    1024: (237, 197, 63), 2048: (237, 194, 46)
}

class Game2048:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Pygame 2048")
        self.font = pygame.font.SysFont("arial", 40, bold=True)
        self.small_font = pygame.font.SysFont("arial", 25, bold=True)
        self.reset()
        self.ai_mode = 0
        self.ai = Solver([100, 1])

    def reset(self):
        self.board = Board()
        self.moves = 0
        self.board.add_new_tile()
        self.board.add_new_tile()
            
    def score(self):
        total = 0
        for x in self.board.list:
            if x == 0:
                continue
            total += (int(math.log(x, 2)-1))*x
        return total
    
    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # Draw Board
        for i in range(SIZE**2):
                val = self.board.list[i]
                c = i%4
                r = i//4
                color = TILE_COLORS.get(val, (60, 58, 50)) if val > 0 else EMPTY_COLOR
                rect = (c * TILE_SIZE + (c + 1) * GAP, r * TILE_SIZE + (r + 1) * GAP, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(self.screen, color, rect, border_radius=5)
                if val != 0:
                    text = self.font.render(str(val), True, TEXT_COLOR if val <= 4 else (255, 255, 255))
                    text_rect = text.get_rect(center=(rect[0] + TILE_SIZE/2, rect[1] + TILE_SIZE/2))
                    self.screen.blit(text, text_rect)

        # Draw Sidebar
        sidebar_rect = (BOARD_WIDTH, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, SIDEBAR_COLOR, sidebar_rect)
        
        # UI: Moves
        moves_txt = self.small_font.render(f"Moves: {self.moves}", True, TEXT_COLOR)
        self.screen.blit(moves_txt, (BOARD_WIDTH + 20, 40))

        # UI: Top 3 Squares
        top_3 = self.board.top_3
        top_txt = self.small_font.render("Top 3 Squares:", True, TEXT_COLOR)
        self.screen.blit(top_txt, (BOARD_WIDTH + 20, 100))
        
        for i, val in enumerate(top_3):
            val_txt = self.small_font.render(f"{i+1}. {val}", True, TEXT_COLOR)
            self.screen.blit(val_txt, (BOARD_WIDTH + 40, 140 + (i * 30)))

        # UI: Number score in bottom right
        five_txt = self.font.render(str(self.score()), True, TEXT_COLOR)
        self.screen.blit(five_txt, (WINDOW_WIDTH - 200, WINDOW_HEIGHT - 60))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            self.board.attempt_success = 0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT: self.board.move("LEFT")
                    if event.key == pygame.K_RIGHT: self.board.move("RIGHT")
                    if event.key == pygame.K_UP: self.board.move("UP")
                    if event.key == pygame.K_DOWN: self.board.move("DOWN")
                    if event.key == pygame.K_a: self.ai_mode = 1-self.ai_mode
            if self.ai_mode:
                self.board.move(self.ai.next_move(self.board))
            
            if self.board.attempt_success:
                self.moves += 1
            
            self.draw()
        pygame.quit()

if __name__ == "__main__":
    if False:
        Game2048().run()
    else:
        print("fuck")
        Test()
        # best = 0
        # best_strategy = [0, 0]
        # for i in range (50):
        #     strategy = [random.uniform(40, 70), random.uniform(20, 40)]
        #     test = Test(strategy)
        #     print(f"strategy {i}: {strategy}")
        #     if test.results2 > best:
        #         best_strategy = strategy
        #         best = test.results2
        # print(best)
        # print(best_strategy)