"""Snake game using Python's built-in tkinter.

Controls:
    Arrow keys / WASD  - move
    P                  - pause / resume
    Space or R         - restart after game over
    Esc                - quit
"""

import random
import tkinter as tk

CELL = 25
COLS = 24
ROWS = 20
WIDTH = CELL * COLS
HEIGHT = CELL * ROWS
START_DELAY = 140  # ms per move
MIN_DELAY = 60
BG = "#1b1f23"
GRID = "#22272c"
SNAKE_HEAD = "#7ee787"
SNAKE_BODY = "#3fb950"
FOOD = "#ff6b6b"

DIRECTIONS = {
    "Up": (0, -1), "w": (0, -1),
    "Down": (0, 1), "s": (0, 1),
    "Left": (-1, 0), "a": (-1, 0),
    "Right": (1, 0), "d": (1, 0),
}


class SnakeGame:
    def __init__(self, root):
        self.root = root
        root.title("Snake")
        root.resizable(False, False)

        self.score_var = tk.StringVar()
        tk.Label(root, textvariable=self.score_var, font=("Helvetica", 14),
                 bg=BG, fg="white", pady=6).pack(fill="x")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.high_score = 0
        root.bind("<Key>", self.on_key)
        self.reset()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.queued = []  # buffered turns so quick key presses aren't lost
        self.score = 0
        self.delay = START_DELAY
        self.paused = False
        self.game_over = False
        self.food = self.place_food()
        self.update_score()
        self.draw()
        self.schedule_tick()

    def schedule_tick(self):
        self.root.after(self.delay, self.tick, id(self.snake))

    def place_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        return random.choice(free) if free else None

    def update_score(self):
        self.score_var.set(f"Score: {self.score}    Best: {self.high_score}")

    def on_key(self, event):
        key = event.keysym
        if key == "Escape":
            self.root.destroy()
            return
        if self.game_over:
            if key in ("space", "r", "R"):
                self.reset()
            return
        if key in ("p", "P"):
            self.paused = not self.paused
            self.draw()
            return
        k = key.lower() if len(key) == 1 else key
        if k in DIRECTIONS and not self.paused:
            new = DIRECTIONS[k]
            last = self.queued[-1] if self.queued else self.direction
            # ignore reversing into yourself and repeats
            if new != last and (new[0] + last[0], new[1] + last[1]) != (0, 0):
                if len(self.queued) < 3:
                    self.queued.append(new)

    def tick(self, token):
        # Ignore stale callbacks from a previous game
        if token != id(self.snake) or self.game_over:
            return
        if self.paused:
            self.schedule_tick()
            return

        if self.queued:
            self.direction = self.queued.pop(0)

        hx, hy = self.snake[0]
        dx, dy = self.direction
        head = (hx + dx, hy + dy)

        will_eat = head == self.food
        body = self.snake if will_eat else self.snake[:-1]  # tail moves away
        hit_wall = not (0 <= head[0] < COLS and 0 <= head[1] < ROWS)
        if hit_wall or head in body:
            self.end_game()
            return

        self.snake.insert(0, head)
        if will_eat:
            self.score += 10
            self.high_score = max(self.high_score, self.score)
            self.delay = max(MIN_DELAY, self.delay - 3)
            self.food = self.place_food()
            self.update_score()
            if self.food is None:  # board full: you win
                self.end_game(won=True)
                return
        else:
            self.snake.pop()

        self.draw()
        # new list identity not needed; token stays tied to this snake list
        self.root.after(self.delay, self.tick, token)

    def end_game(self, won=False):
        self.game_over = True
        self.high_score = max(self.high_score, self.score)
        self.update_score()
        self.draw()
        msg = "You win!" if won else "Game over"
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 16, text=msg,
                                fill="white", font=("Helvetica", 28, "bold"))
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 20,
                                text="Press Space to play again",
                                fill="#aaaaaa", font=("Helvetica", 14))

    def cell_rect(self, x, y, pad=2):
        return (x * CELL + pad, y * CELL + pad,
                (x + 1) * CELL - pad, (y + 1) * CELL - pad)

    def draw(self):
        c = self.canvas
        c.delete("all")
        for x in range(COLS):
            for y in range(ROWS):
                if (x + y) % 2 == 0:
                    c.create_rectangle(x * CELL, y * CELL,
                                       (x + 1) * CELL, (y + 1) * CELL,
                                       fill=GRID, outline="")
        if self.food:
            c.create_oval(*self.cell_rect(*self.food, pad=3), fill=FOOD, outline="")
        for i, (x, y) in enumerate(self.snake):
            c.create_rectangle(*self.cell_rect(x, y),
                               fill=SNAKE_HEAD if i == 0 else SNAKE_BODY,
                               outline="")
        if self.paused:
            c.create_text(WIDTH // 2, HEIGHT // 2, text="Paused",
                          fill="white", font=("Helvetica", 28, "bold"))


def main():
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()