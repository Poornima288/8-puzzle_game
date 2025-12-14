import tkinter as tk
from tkinter import messagebox
import heapq
import time
import random


GOAL_STATE = (1, 2, 3,
              4, 5, 6,
              7, 8, 0)

moves_dict = {
    'up': -3,
    'down': 3,
    'left': -1,
    'right': 1,
}


def valid_moves(blank_index):
    moves = []
    row, col = divmod(blank_index, 3)
    if row > 0: moves.append('up')
    if row < 2: moves.append('down')
    if col > 0: moves.append('left')
    if col < 2: moves.append('right')
    return moves


def make_move(state, move):
    blank = state.index(0)
    new_state = list(state)
    swap = blank + moves_dict[move]
    new_state[blank], new_state[swap] = new_state[swap], new_state[blank]
    return tuple(new_state)


def manhattan(state):
    distance = 0
    for i, tile in enumerate(state):
        if tile != 0:
            goal_index = GOAL_STATE.index(tile)
            row, col = divmod(i, 3)
            goal_row, goal_col = divmod(goal_index, 3)
            distance += abs(row - goal_row) + abs(col - goal_col)
    return distance


def reconstruct_path(came_from, current):
    path = []
    while current in came_from:
        current, move = came_from[current]
        path.append(move)
    return path[::-1]


def a_star(start_state):
    open_list = []
    heapq.heappush(open_list, (manhattan(start_state), 0, start_state))
    came_from = {}
    g_score = {start_state: 0}

    while open_list:
        f, g, current = heapq.heappop(open_list)
        if current == GOAL_STATE:
            return reconstruct_path(came_from, current)

        blank = current.index(0)
        for move in valid_moves(blank):
            neighbor = make_move(current, move)
            tentative_g = g + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                f_score = tentative_g + manhattan(neighbor)
                heapq.heappush(open_list, (f_score, tentative_g, neighbor))
                came_from[neighbor] = (current, move)
    return None


def random_puzzle_from_goal(moves=50):
    """Generate a random solvable puzzle by shuffling from the goal."""
    state = list(GOAL_STATE)
    for _ in range(moves):
        blank = state.index(0)
        move = random.choice(valid_moves(blank))
        state = list(make_move(state, move))
    return tuple(state)


class PuzzleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("8 Puzzle Game")

        # ✅ Initialize state with random puzzle
        self.state = random_puzzle_from_goal()

        self.buttons = []
        for i in range(9):
            btn = tk.Button(root, font=("Arial", 20), width=4, height=2,
                            command=lambda i=i: self.tile_click(i))
            btn.grid(row=i // 3, column=i % 3)
            self.buttons.append(btn)

        self.solve_btn = tk.Button(root, text="Solve with A*", font=("Arial", 14),
                                   command=self.solve_puzzle)
        self.solve_btn.grid(row=3, column=0, columnspan=3, sticky="nsew")

        self.update_board()

    def update_board(self):
        for i, tile in enumerate(self.state):
            if tile == 0:
                self.buttons[i].config(text="", state="disabled", bg="lightgray")
            else:
                self.buttons[i].config(text=str(tile), state="normal", bg="white")

    def tile_click(self, index):
        blank = self.state.index(0)
        if index in [blank - 3, blank + 3, blank - 1, blank + 1]:  # Adjacent
            new_state = list(self.state)
            new_state[blank], new_state[index] = new_state[index], new_state[blank]
            self.state = tuple(new_state)
            self.update_board()
            if self.state == GOAL_STATE:
                messagebox.showinfo("Puzzle Solved", "Congratulations, you solved it!")

    def solve_puzzle(self):
        solution = a_star(self.state)
        if not solution:
            messagebox.showerror("No Solution", "This puzzle cannot be solved.")
            return
        delay = 0
        for move in solution:
            delay += 500
            self.root.after(delay, self.animate_move, move)

    def animate_move(self, move):
        self.state = make_move(self.state, move)
        self.update_board()


if __name__ == "__main__":
    root = tk.Tk()
    game = PuzzleGUI(root)
    root.mainloop()
