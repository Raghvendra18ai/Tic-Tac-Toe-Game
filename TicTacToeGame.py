# Improved Tic Tac Toe UI with Better Styling, Borders, Shadows, and Modern Look
# Save as: tic_tac_toe_ui.py

import tkinter as tk
from tkinter import ttk, messagebox, font
import random

# ---------- Colors & Theme ----------
BG = "#E9EEF3"            # App background
CARD = "#FFFFFF"          # Card background
BORDER = "#D0D7DE"        # Soft border
PRIMARY = "#0D6EFD"       # Blue for X
SECOND = "#E63946"        # Red for O
TEXT = "#1F2937"          # Dark text
HIGHLIGHT = "#FFD166"     # Win highlight
SHADOW = "#C7CED4"        # Drop-shadow color

FONT_FAMILY = "Arial"
CELL_SIZE = 110

# ---------- Game Logic ----------
class TicTacToeGame:
    def __init__(self):
        self.reset_board()

    def reset_board(self):
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.current = 'X'
        self.winner = None
        self.moves = 0

    def make_move(self, r, c):
        if self.board[r][c] == "" and not self.winner:
            self.board[r][c] = self.current
            self.moves += 1
            if self.check_winner():
                self.winner = self.current
            else:
                if self.moves == 9:
                    self.winner = 'Draw'
                else:
                    self.current = 'O' if self.current == 'X' else 'X'
            return True
        return False

    def check_winner(self):
        b = self.board
        lines = []
        for i in range(3):
            lines.append([(i,0),(i,1),(i,2)])
            lines.append([(0,i),(1,i),(2,i)])
        lines.append([(0,0),(1,1),(2,2)])
        lines.append([(0,2),(1,1),(2,0)])

        for line in lines:
            a,b1,c = line
            v1 = self.board[a[0]][a[1]]
            v2 = self.board[b1[0]][b1[1]]
            v3 = self.board[c[0]][c[1]]
            if v1 != "" and v1 == v2 == v3:
                self.win_line = line
                return True
        return False

    def available_moves(self):
        return [(r,c) for r in range(3) for c in range(3) if self.board[r][c]==""]

    def ai_move(self, ai='O'):
        human = 'X'
        for r,c in self.available_moves():
            self.board[r][c] = ai
            if self._temp_win(ai):
                self.board[r][c] = ''
                return (r,c)
            self.board[r][c] = ''
        for r,c in self.available_moves():
            self.board[r][c] = human
            if self._temp_win(human):
                self.board[r][c] = ''
                return (r,c)
            self.board[r][c] = ''
        if (1,1) in self.available_moves(): return (1,1)
        corners = [(0,0),(0,2),(2,0),(2,2)]
        for c in corners:
            if c in self.available_moves(): return c
        return random.choice(self.available_moves())

    def _temp_win(self, p):
        b = self.board
        combos = [
            [(0,0),(0,1),(0,2)],[(1,0),(1,1),(1,2)],[(2,0),(2,1),(2,2)],
            [(0,0),(1,0),(2,0)],[(0,1),(1,1),(2,1)],[(0,2),(1,2),(2,2)],
            [(0,0),(1,1),(2,2)],[(0,2),(1,1),(2,0)]
        ]
        for line in combos:
            if all(b[x][y] == p for x,y in line): return True
        return False

# ---------- UI Class ----------
class TicTacToeUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tic Tac Toe — Modern UI")
        self.configure(bg=BG)
        self.resizable(False, False)

        # fonts
        self.header_font = font.Font(family=FONT_FAMILY, size=22, weight="bold")
        self.cell_font = font.Font(family=FONT_FAMILY, size=38, weight="bold")
        self.small_font = font.Font(family=FONT_FAMILY, size=11)

        self.game = TicTacToeGame()
        self.score = {'X':0, 'O':0, 'Draw':0}
        self.ai_enabled = True

        self.build_layout()
        self.update_board()

    # ----- UI Building -----
    def build_layout(self):
        shadow = tk.Frame(self, bg=SHADOW)
        shadow.pack(padx=20, pady=20)

        card = tk.Frame(shadow, bg=CARD, bd=2, relief="solid")
        card.pack()

        tk.Label(card, text="Tic Tac Toe", bg=CARD, fg=TEXT, font=self.header_font).pack(pady=12)

        # Board grid
        board_frame = tk.Frame(card, bg=CARD, bd=3, relief="ridge")
        board_frame.pack(padx=15, pady=10)

        self.buttons = []
        for r in range(3):
            row = []
            for c in range(3):
                btn = tk.Button(
                    board_frame, text='', font=self.cell_font,
                    bg=CARD, fg=TEXT, width=3, height=1,
                    bd=2, relief="ridge",
                    command=lambda rr=r, cc=c: self.cell_clicked(rr, cc)
                )
                btn.grid(row=r, column=c, padx=6, pady=6)
                row.append(btn)
            self.buttons.append(row)

        # Score + Controls
        bottom = tk.Frame(card, bg=CARD)
        bottom.pack(pady=10)

        self.turn_label = tk.Label(bottom, text="Turn: X", font=self.small_font, bg=CARD, fg=TEXT)
        self.turn_label.pack(pady=4)

        # Scoreboard
        self.score_labels = {}
        for p in ['X','O','Draw']:
            lbl = tk.Label(bottom, text=f"{p}: 0", font=self.small_font, bg=CARD, fg=TEXT)
            lbl.pack(anchor='w')
            self.score_labels[p] = lbl

        tk.Button(bottom, text="Restart Round", command=self.restart_round,
                   bg=PRIMARY, fg="white", bd=0, padx=10, pady=5).pack(pady=6)

        tk.Button(bottom, text="Reset Scores", command=self.reset_scores,
                   bg=SECOND, fg="white", bd=0, padx=10, pady=5).pack()

    # ----- Actions -----
    def cell_clicked(self, r, c):
        if self.game.winner: return
        if self.game.make_move(r, c):
            self.update_board()
            if self.game.winner:
                self.end_game()
            else:
                if self.ai_enabled and self.game.current == 'O':
                    self.after(250, self.ai_turn)

    def ai_turn(self):
        if self.game.winner: return
        r,c = self.game.ai_move()
        self.game.make_move(r,c)
        self.update_board()
        if self.game.winner:
            self.end_game()

    def update_board(self):
        for r in range(3):
            for c in range(3):
                val = self.game.board[r][c]
                btn = self.buttons[r][c]
                btn.config(text=val)
                if val == 'X': btn.config(fg=PRIMARY)
                elif val == 'O': btn.config(fg=SECOND)
                else: btn.config(fg=TEXT)
        self.turn_label.config(text=f"Turn: {self.game.current}")

    def end_game(self):
        w = self.game.winner
        self.score[w] += 1
        self.update_scores()

        if w != 'Draw':
            self.highlight_win(self.game.win_line)
        else:
            messagebox.showinfo("Draw", "It's a draw!")

    def highlight_win(self, line):
        def flash(i):
            for r,c in line:
                self.buttons[r][c].config(bg=HIGHLIGHT if i%2==0 else CARD)
            if i < 6:
                self.after(200, lambda: flash(i+1))
            else:
                messagebox.showinfo("Winner", f"{self.game.winner} wins!")
        flash(0)

    def restart_round(self):
        self.game.reset_board()
        for r in range(3):
            for c in range(3):
                self.buttons[r][c].config(bg=CARD, text="")
        self.update_board()

    def reset_scores(self):
        self.score = {'X':0,'O':0,'Draw':0}
        self.update_scores()
        self.restart_round()

    def update_scores(self):
        for p in self.score_labels:
            self.score_labels[p].config(text=f"{p}: {self.score[p]}")

# ---------- Run ----------
if __name__ == "__main__":
    app = TicTacToeUI()
    app.mainloop()
