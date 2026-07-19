import pygame
import sys
import time
import json
import os
import random
from settings import *
from game import Game

class MinesweeperGUI:
    def __init__(self, rows=ROWS, cols=COLS, mines=MINES):
        pygame.init()
        
        self.rows = rows
        self.cols = cols
        self.mines = mines
        
        self.cell_size = CELL_SIZE
        self.width = cols * self.cell_size
        self.height = rows * self.cell_size + 80
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Sapper")
        
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        self.small_font = pygame.font.SysFont('Arial', 18)
        
        self.game = Game(rows, cols, mines)
        self.start_time = None
        self.game_over_time = None
        self.hint_cell = None
        self.hint_timer = 0
    
    def draw_cell(self, row, col):
        x = col * self.cell_size
        y = row * self.cell_size
        rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
        cell = self.game.board.get_cell(row, col)
        
        if self.hint_cell and (row, col) == self.hint_cell and not self.game.game_over:
            pygame.draw.rect(self.screen, COLORS['hint'], rect)
            pygame.draw.rect(self.screen, COLORS['dark'], rect, 2)
        
        if cell.is_flagged:
            if not self.hint_cell or (row, col) != self.hint_cell:
                pygame.draw.rect(self.screen, COLORS['bg'], rect)
                pygame.draw.rect(self.screen, COLORS['dark'], rect, 1)
            text = self.font.render("F", True, (255, 0, 0))
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)
        
        elif cell.is_revealed:
            pygame.draw.rect(self.screen, COLORS['revealed'], rect)
            pygame.draw.rect(self.screen, COLORS['dark'], rect, 1)
            
            if cell.is_mine:
                text = self.font.render("*", True, (0, 0, 0))
                text_rect = text.get_rect(center=rect.center)
                self.screen.blit(text, text_rect)
            elif cell.neighbor_mines > 0:
                color = COLORS['text'].get(cell.neighbor_mines, (0, 0, 0))
                text = self.font.render(str(cell.neighbor_mines), True, color)
                text_rect = text.get_rect(center=rect.center)
                self.screen.blit(text, text_rect)
        
        else:
            if not self.hint_cell or (row, col) != self.hint_cell:
                pygame.draw.rect(self.screen, COLORS['bg'], rect)
                pygame.draw.line(self.screen, COLORS['light'], (x, y), (x + self.cell_size - 1, y), 2)
                pygame.draw.line(self.screen, COLORS['light'], (x, y), (x, y + self.cell_size - 1), 2)
                pygame.draw.line(self.screen, COLORS['dark'], (x + self.cell_size - 1, y), 
                               (x + self.cell_size - 1, y + self.cell_size - 1), 2)
                pygame.draw.line(self.screen, COLORS['dark'], (x, y + self.cell_size - 1), 
                               (x + self.cell_size - 1, y + self.cell_size - 1), 2)
    
    def draw_panel(self):
        panel_y = self.rows * self.cell_size
        
        pygame.draw.rect(self.screen, (200, 200, 200), (0, panel_y, self.width, 80))
        pygame.draw.line(self.screen, (100, 100, 100), (0, panel_y), (self.width, panel_y), 2)
        
        flags_used = 0
        for r in range(self.rows):
            for c in range(self.cols):
                if self.game.board.get_cell(r, c).is_flagged:
                    flags_used += 1
        self.flags_left = self.mines - flags_used
        
        flags_text = self.small_font.render(f"F: {self.flags_left}", True, (0, 0, 0))
        self.screen.blit(flags_text, (10, panel_y + 15))
        
        if self.start_time is not None and not self.game.game_over:
            elapsed = int(time.time() - self.start_time)
            timer_text = self.small_font.render(f"Time: {elapsed}", True, (0, 0, 0))
            self.screen.blit(timer_text, (self.width - 100, panel_y + 15))
        elif self.game.game_over and self.game_over_time is not None:
            timer_text = self.small_font.render(f"Time: {self.game_over_time}", True, (0, 0, 0))
            self.screen.blit(timer_text, (self.width - 100, panel_y + 15))
        
        reset_rect = pygame.Rect(self.width // 2 - 60, panel_y + 8, 50, 34)
        pygame.draw.rect(self.screen, (240, 240, 240), reset_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), reset_rect, 2)
        reset_text = self.small_font.render("New", True, (0, 0, 0))
        text_rect = reset_text.get_rect(center=reset_rect.center)
        self.screen.blit(reset_text, text_rect)
        self.reset_button_rect = reset_rect
        
        hint_rect = pygame.Rect(self.width // 2, panel_y + 8, 50, 34)
        pygame.draw.rect(self.screen, (240, 240, 240), hint_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), hint_rect, 2)
        hint_text = self.small_font.render("Hint", True, (0, 0, 0))
        hint_text_rect = hint_text.get_rect(center=hint_rect.center)
        self.screen.blit(hint_text, hint_text_rect)
        self.hint_button_rect = hint_rect
        
        save_rect = pygame.Rect(10, panel_y + 45, 50, 28)
        pygame.draw.rect(self.screen, (240, 240, 240), save_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), save_rect, 2)
        save_text = self.small_font.render("Save", True, (0, 0, 0))
        save_text_rect = save_text.get_rect(center=save_rect.center)
        self.screen.blit(save_text, save_text_rect)
        self.save_button_rect = save_rect
        
        load_rect = pygame.Rect(self.width - 60, panel_y + 45, 50, 28)
        pygame.draw.rect(self.screen, (240, 240, 240), load_rect)
        pygame.draw.rect(self.screen, (100, 100, 100), load_rect, 2)
        load_text = self.small_font.render("Load", True, (0, 0, 0))
        load_text_rect = load_text.get_rect(center=load_rect.center)
        self.screen.blit(load_text, load_text_rect)
        self.load_button_rect = load_rect
    
    def get_cell_from_pos(self, pos):
        x, y = pos
        if y > self.rows * self.cell_size:
            return None
        col = x // self.cell_size
        row = y // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return row, col
        return None
    
    def show_hint(self):
        if self.game.game_over:
            return
        
        safe_cells = self.game.get_all_safe_cells()
        if safe_cells:
            self.hint_cell = random.choice(safe_cells)
            self.hint_timer = pygame.time.get_ticks()
    
    def handle_click(self, pos, button):
        if hasattr(self, 'reset_button_rect') and self.reset_button_rect.collidepoint(pos):
            self.reset_game()
            return
        
        if hasattr(self, 'hint_button_rect') and self.hint_button_rect.collidepoint(pos):
            self.show_hint()
            return
        
        if hasattr(self, 'save_button_rect') and self.save_button_rect.collidepoint(pos):
            self.save_game()
            return
        
        if hasattr(self, 'load_button_rect') and self.load_button_rect.collidepoint(pos):
            self.load_game()
            return
        
        if self.hint_cell:
            self.hint_cell = None
        
        cell_pos = self.get_cell_from_pos(pos)
        if not cell_pos or self.game.game_over:
            return
        
        row, col = cell_pos
        
        if button == 1:
            if self.start_time is None:
                self.start_time = time.time()
            
            hit_mine, revealed = self.game.reveal_cell(row, col)
            
            if hit_mine:
                self.game.reveal_all_mines()
                self.game_over_time = int(time.time() - self.start_time) if self.start_time else 0
        
        elif button == 3:
            self.game.toggle_flag(row, col)
    
    def save_game(self):
        data = self.game.to_dict()
        if self.start_time:
            data["elapsed_time"] = int(time.time() - self.start_time)
        else:
            data["elapsed_time"] = 0
        
        with open("sapper_save.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_game(self):
        if not os.path.exists("sapper_save.json"):
            return
        
        with open("sapper_save.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.game = Game(data["rows"], data["cols"], data["mines_count"])
        self.game.load_from_dict(data)
        
        elapsed = data.get("elapsed_time", 0)
        if elapsed > 0 and not self.game.game_over:
            self.start_time = time.time() - elapsed
        else:
            self.start_time = None
        
        if self.game.game_over and elapsed > 0:
            self.game_over_time = elapsed
        else:
            self.game_over_time = None
        
        self.hint_cell = None
    
    def reset_game(self):
        self.game = Game(self.rows, self.cols, self.mines)
        self.start_time = None
        self.game_over_time = None
        self.hint_cell = None
    
    def draw(self):
        for row in range(self.rows):
            for col in range(self.cols):
                self.draw_cell(row, col)
        self.draw_panel()
        
        if self.hint_cell and self.hint_timer:
            if pygame.time.get_ticks() - self.hint_timer > 2000:
                self.hint_cell = None
                self.hint_timer = 0
        
        if self.game.game_over:
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            if self.game.won:
                text = self.font.render("YOU WIN!", True, (0, 255, 0))
            else:
                text = self.font.render("GAME OVER!", True, (255, 0, 0))
            
            text_rect = text.get_rect(center=(self.width//2, self.height//2))
            self.screen.blit(text, text_rect)
    
    def run(self):
        clock = pygame.time.Clock()
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos, event.button)
            
            self.draw()
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        sys.exit()
