import random
from cell import Cell

class Board:
    def __init__(self, rows, cols, mines_count):
        self.rows = rows
        self.cols = cols
        self.mines_count = mines_count
        self.grid = [[Cell() for _ in range(cols)] for _ in range(rows)]
        self._place_mines()
        self._calculate_neighbors()
    
    def _place_mines(self):
        placed = 0
        while placed < self.mines_count:
            row = random.randint(0, self.rows - 1)
            col = random.randint(0, self.cols - 1)
            if not self.grid[row][col].is_mine:
                self.grid[row][col].is_mine = True
                placed += 1
    
    def _calculate_neighbors(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.grid[row][col].is_mine:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = row + dr, col + dc
                        if self._is_valid(nr, nc) and self.grid[nr][nc].is_mine:
                            count += 1
                self.grid[row][col].neighbor_mines = count
    
    def get_cell(self, row, col):
        return self.grid[row][col]
    
    def _is_valid(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols
