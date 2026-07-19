from board import Board

class Game:
    def __init__(self, rows, cols, mines):
        self.board = Board(rows, cols, mines)
        self.game_over = False
        self.won = False
        self.rows = rows
        self.cols = cols
    
    def reveal_cell(self, row, col):
        cell = self.board.get_cell(row, col)
        
        if self.game_over or cell.is_flagged:
            return False, []
        
        if cell.is_mine:
            self.game_over = True
            return True, []
        
        to_reveal = [(row, col)]
        revealed = []
        
        while to_reveal:
            r, c = to_reveal.pop()
            curr = self.board.get_cell(r, c)
            
            if curr.is_revealed or curr.is_flagged:
                continue
            
            curr.reveal()
            revealed.append((r, c))
            
            if curr.neighbor_mines == 0 and not curr.is_mine:
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if self.board._is_valid(nr, nc):
                            neighbor = self.board.get_cell(nr, nc)
                            if not neighbor.is_revealed and not neighbor.is_flagged:
                                to_reveal.append((nr, nc))
        
        self._check_win()
        return False, revealed
    
    def toggle_flag(self, row, col):
        if self.game_over:
            return False
        return self.board.get_cell(row, col).toggle_flag()
    
    def _check_win(self):
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board.get_cell(row, col)
                if not cell.is_mine and not cell.is_revealed:
                    return
        self.game_over = True
        self.won = True
    
    def reveal_all_mines(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board.get_cell(row, col).is_mine:
                    self.board.get_cell(row, col).reveal()
    
    def get_all_safe_cells(self):
        safe = []
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board.get_cell(row, col)
                if not cell.is_revealed and not cell.is_flagged and not cell.is_mine:
                    safe.append((row, col))
        return safe
    
    def to_dict(self):
        return {
            "rows": self.rows,
            "cols": self.cols,
            "mines_count": self.board.mines_count,
            "game_over": self.game_over,
            "won": self.won,
            "grid": [
                [
                    {
                        "is_mine": cell.is_mine,
                        "is_revealed": cell.is_revealed,
                        "is_flagged": cell.is_flagged,
                        "neighbor_mines": cell.neighbor_mines
                    }
                    for cell in row
                ]
                for row in self.board.grid
            ]
        }
    
    def load_from_dict(self, data):
        self.game_over = data["game_over"]
        self.won = data["won"]
        for r in range(self.rows):
            for c in range(self.cols):
                cell_data = data["grid"][r][c]
                cell = self.board.grid[r][c]
                cell.is_mine = cell_data["is_mine"]
                cell.is_revealed = cell_data["is_revealed"]
                cell.is_flagged = cell_data["is_flagged"]
                cell.neighbor_mines = cell_data["neighbor_mines"]
