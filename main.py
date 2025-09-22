import tkinter as tk
import random
from pathlib import Path

CELL = 22
GRID_W, GRID_H = 24, 24
SPEED_BASE = 110
WRAP_WALL = True
BEST_FILE = Path(__file__).with_name("tk_snake_best.txt")

BG = "#161b22"
GRID = "#242b33"
SNAKE = "#38c13f"
HEAD = "#40e678"
FOOD = "#ff5c5c"
POISON = "#a855f7"
BOOST = "#22d3ee"
TEXT = "#dce6f0"

POISON_CHANCE = 0.35
BOOST_CHANCE = 0.28
POISON_LIFE = 90
BOOST_LIFE = 90
BOOST_TICKS = 140
BOOST_SPEED_MUL = 0.6

class Game:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Snake (Tkinter)")
        w, h = GRID_W * CELL, GRID_H * CELL + 40
        self.canvas = tk.Canvas(root, width=w, height=h, bg=BG, highlightthickness=0)
        self.canvas.pack()
        self.best = self.load_best()
        self.bind_keys()
        self.reset()
        self.loop_id = None
        self.draw_all()
        self.loop()

    def reset(self):
        cx, cy = GRID_W // 2, GRID_H // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.dir = (1, 0)
        self.grow = 0
        self.score = 0
        self.alive = True
        self.paused = False
        self.food = (-1, -1)
        self.poison = None
        self.boost = None
        self.poison_life = 0
        self.boost_life = 0
        self.boost_ticks = 0
        self.spawn_food()

    def load_best(self):
        try:
            return int(BEST_FILE.read_text().strip())
        except Exception:
            return 0

    def save_best(self):
        try:
            BEST_FILE.write_text(str(self.best))
        except Exception:
            pass

    def free_cells(self):
        s = set(self.snake)
        occ = s | ({self.food} if self.food != (-1, -1) else set())
        if self.poison: occ.add(self.poison)
        if self.boost: occ.add(self.boost)
        return [(x, y) for x in range(GRID_W) for y in range(GRID_H) if (x, y) not in occ]

    def spawn_food(self):
        free = self.free_cells()
        self.food = random.choice(free) if free else (-1, -1)

    def try_spawn_poison(self):
        if self.poison is not None: return
        if random.random() < POISON_CHANCE:
            free = self.free_cells()
            if free:
                self.poison = random.choice(free)
                self.poison_life = POISON_LIFE

    def try_spawn_boost(self):
        if self.boost is not None: return
        if random.random() < BOOST_CHANCE:
            free = self.free_cells()
            if free:
                self.boost = random.choice(free)
                self.boost_life = BOOST_LIFE

    def bind_keys(self):
        for key in ["<Left>", "<Right>", "<Up>", "<Down>", "a", "d", "w", "s",
                    "A", "D", "W", "S", "p", "P", "r", "R", "<Tab>"]:
            self.root.bind_all(key, self.on_key)

    def on_key(self, e):
        global WRAP_WALL
        k = e.keysym.lower()
        if k == "p":
            self.paused = not self.paused
            return
        if k == "r":
            self.reset()
            self.paused = False
            if self.loop_id is None:
                self.loop()
            return
        if k == "tab":
            WRAP_WALL = not WRAP_WALL
            return
        d = {
            "left": (-1, 0), "a": (-1, 0),
            "right": (1, 0), "d": (1, 0),
            "up": (0, -1), "w": (0, -1),
            "down": (0, 1), "s": (0, 1),
        }
        if k in d and self.alive and not self.paused:
            dx, dy = d[k]
            if len(self.snake) >= 2:
                curdx = self.snake[0][0] - self.snake[1][0]
                curdy = self.snake[0][1] - self.snake[1][1]
                if (dx, dy) == (-curdx, -curdy):
                    return
            self.dir = (dx, dy)

    def step(self):
        if not self.alive or self.paused:
            return
        hx, hy = self.snake[0]
        dx, dy = self.dir
        nx, ny = hx + dx, hy + dy
        if WRAP_WALL:
            nx %= GRID_W
            ny %= GRID_H
        else:
            if not (0 <= nx < GRID_W and 0 <= ny < GRID_H):
                self.alive = False
                return
        new_head = (nx, ny)
        if new_head in self.snake:
            self.alive = False
            return
        self.snake.insert(0, new_head)
        if new_head == self.poison:
            self.alive = False
            return
        if new_head == self.boost:
            self.boost = None
            self.boost_life = 0
            self.boost_ticks = BOOST_TICKS
        if new_head == self.food:
            self.score += 1
            self.grow += 1
            self.spawn_food()
            self.try_spawn_poison()
            self.try_spawn_boost()
        if self.grow > 0:
            self.grow -= 1
        else:
            self.snake.pop()
        if self.poison is not None:
            self.poison_life -= 1
            if self.poison_life <= 0:
                self.poison = None
        if self.boost is not None:
            self.boost_life -= 1
            if self.boost_life <= 0:
                self.boost = None
        if self.boost_ticks > 0:
            self.boost_ticks -= 1
        self.best = max(self.best, self.score)

    def draw_all(self):
        self.canvas.delete("all")
        self.canvas.create_text(8, 6, anchor="nw", fill=TEXT,
                                text=f"Score: {self.score}   Best: {self.best}",
                                font=("Arial", 12, "bold"))
        status = f"{'WRAP' if WRAP_WALL else 'WALL'}"
        if self.boost_ticks > 0:
            status += f" • BOOST {self.boost_ticks}"
        self.canvas.create_text(self.canvas.winfo_width()-8, 6, anchor="ne", fill=TEXT,
                                text=f"{status} • P=Pause  R=Restart",
                                font=("Arial", 10))
        for x in range(GRID_W + 1):
            self.canvas.create_line(x * CELL, 40, x * CELL, 40 + GRID_H * CELL, fill=GRID)
        for y in range(GRID_H + 1):
            self.canvas.create_line(0, 40 + y * CELL, GRID_W * CELL, 40 + y * CELL, fill=GRID)
        fx, fy = self.food
        if fx >= 0:
            self.rect_cell(fx, fy, FOOD, radius=6)
        if self.poison:
            px, py = self.poison
            self.rect_cell(px, py, POISON, radius=6)
        if self.boost:
            bx, by = self.boost
            self.rect_cell(bx, by, BOOST, radius=6)
        for i, (x, y) in enumerate(self.snake):
            self.rect_cell(x, y, HEAD if i == 0 else SNAKE, radius=8)
        if self.paused:
            self.center_text("PAUSED", 36)
        if not self.alive:
            self.center_text("GAME OVER  (R to restart)", 26)

    def rect_cell(self, gx, gy, color, radius=6, margin=2):
        x1 = gx * CELL + margin
        y1 = 40 + gy * CELL + margin
        x2 = (gx + 1) * CELL - margin
        y2 = 40 + (gy + 1) * CELL - margin
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color, width=0)

    def center_text(self, text, size):
        w = GRID_W * CELL
        h = GRID_H * CELL
        self.canvas.create_text(w // 2, 40 + h // 2 - 10, text=text, fill=TEXT,
                                font=("Arial", size, "bold"))

    def loop(self):
        base = max(45, SPEED_BASE - self.score * 3)
        spd = int(base * (BOOST_SPEED_MUL if self.boost_ticks > 0 else 1.0))
        self.step()
        self.draw_all()
        if self.alive:
            self.loop_id = self.root.after(spd, self.loop)
        else:
            self.save_best()
            self.loop_id = None

if __name__ == "__main__":
    root = tk.Tk()
    try:
        root.tk.call('tk', 'scaling', 1.2)
    except Exception:
        pass
    game = Game(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (game.save_best(), root.destroy()))
    root.mainloop()
