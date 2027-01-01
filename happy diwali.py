"""
Happy Diwali - animated wishes (pure Python, uses only the standard library).

Run:   python diwali_wishes.py
Click anywhere to launch a firework. Press SPACE for a burst, ESC to quit.
Optional: python diwali_wishes.py "Your Name"   -> adds "- Your Name" to the wishes.
"""
import math
import random`uj478
import sys
import tkinter as tk

W, H = 1000, 650
SENDER = sys.argv[1] if len(sys.argv) > 1 else ""

WISHES = [
    "Happy Diwali!",
    "May the festival of lights brighten your life",
    "Wishing you joy, health & prosperity",
    "Let every diya light up a new hope",
    "Shubh Deepavali!",
    "Sweets, smiles and sparkle for you and family",
]
if SENDER:
    WISHES.append(f"With love - {SENDER}")

FIREWORK_COLORS = ["#ffd700", "#ff6b35", "#ff3860", "#ff9f1c", "#f72585",
                   "#7bff6b", "#4cc9f0", "#ffffff", "#ffb703"]


def hex_to_rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def blend(c1, c2, t):
    a, b = hex_to_rgb(c1), hex_to_rgb(c2)
    t = max(0.0, min(1.0, t))
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=2.5, gravity=0.06):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.life, self.max_life = color, life, life
        self.size, self.gravity = size, gravity
        self.trail = []

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 5:
            self.trail.pop(0)
        self.vx *= 0.985
        self.vy = self.vy * 0.985 + self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life > 0


class Rocket:
    def __init__(self, x, target_y):
        self.x, self.y = x, H - 60
        self.target_y = target_y
        self.vy = -random.uniform(8, 11)
        self.color = random.choice(FIREWORK_COLORS)

    def update(self):
        self.y += self.vy
        self.vy += 0.1
        return self.vy < -1 and self.y > self.target_y


class DiwaliApp:
    def __init__(self, root):
        self.root = root
        root.title("Happy Diwali")
        self.c = tk.Canvas(root, width=W, height=H, bg="#0b0620", highlightthickness=0)
        self.c.pack()
        self.t = 0
        self.rockets, self.particles = [], []
        self.stars = [(random.randint(0, W), random.randint(0, H - 200),
                       random.random() * 6.28, random.uniform(0.5, 2)) for _ in range(120)]
        self.embers = [[random.randint(0, W), random.randint(H - 150, H),
                        random.uniform(0.3, 1.2), random.random() * 6.28] for _ in range(40)]
        self.c.bind("<Button-1>", lambda e: self.launch(e.x, e.y))
        root.bind("<space>", lambda e: [self.launch() for _ in range(3)])
        root.bind("<Escape>", lambda e: root.destroy())
        self.tick()

    # ---------- fireworks ----------
    def launch(self, x=None, y=None):
        x = x if x is not None else random.randint(120, W - 120)
        y = y if y is not None else random.randint(80, 300)
        self.rockets.append(Rocket(x, y))

    def explode(self, x, y, color):
        style = random.choice(["ring", "burst", "heart", "double"])
        n = 70
        if style == "heart":
            for i in range(n):
                a = 2 * math.pi * i / n
                hx = 16 * math.sin(a) ** 3
                hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
                self.particles.append(Particle(x, y, hx * 0.33, hy * 0.33, color, 70, gravity=0.02))
        elif style == "ring":
            for i in range(n):
                a = 2 * math.pi * i / n
                s = 4.5
                self.particles.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s, color, 65))
        else:
            for _ in range(n + 30):
                a, s = random.random() * 6.28, random.uniform(1, 6)
                col = color if style == "burst" else random.choice(FIREWORK_COLORS)
                self.particles.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s, col,
                                               random.randint(45, 80)))

    # ---------- drawing ----------
    def draw_sky(self):
        c = self.c
        for i in range(0, H, 10):
            c.create_rectangle(0, i, W, i + 10,
                               fill=blend("#0b0620", "#3a1346", i / H), outline="")
        for x, y, ph, sp in self.stars:
            tw = (math.sin(self.t * 0.05 * sp + ph) + 1) / 2
            c.create_oval(x, y, x + 2, y + 2, fill=blend("#2a2a50", "#ffffff", tw), outline="")

    def draw_diya(self, cx, cy, scale=1.0):
        c = self.c
        flick = math.sin(self.t * 0.3 + cx) * 2 + random.uniform(-1.5, 1.5)
        # glow
        for r, col in [(60, "#2a1228"), (45, "#4a1d1d"), (32, "#7a3317")]:
            r *= scale
            c.create_oval(cx - r, cy - 30 * scale - r * 0.8, cx + r, cy - 30 * scale + r * 0.8,
                          fill=col, outline="")
        # bowl
        s = scale
        c.create_polygon(cx - 38 * s, cy - 14 * s, cx + 38 * s, cy - 14 * s,
                         cx + 26 * s, cy + 8 * s, cx - 26 * s, cy + 8 * s,
                         fill="#b5541c", outline="#ffb703", width=2, smooth=True)
        c.create_oval(cx - 38 * s, cy - 20 * s, cx + 38 * s, cy - 8 * s,
                      fill="#e07b2d", outline="#ffb703", width=2)
        c.create_oval(cx - 30 * s, cy - 18 * s, cx + 30 * s, cy - 10 * s,
                      fill="#5a2a0a", outline="")
        c.create_line(cx - 20 * s, cy - 2 * s, cx + 20 * s, cy - 2 * s, fill="#ffd166", dash=(3, 3))
        # flame
        fx, fy = cx + flick * 0.6 * s, cy - 14 * s
        h = (34 + flick * 2) * s
        c.create_polygon(fx, fy - h, fx - 11 * s, fy - 8 * s, fx, fy, fx + 11 * s, fy - 8 * s,
                         fill="#ff7b00", outline="", smooth=True)
        c.create_polygon(fx, fy - h * 0.72, fx - 6 * s, fy - 6 * s, fx, fy - 1, fx + 6 * s, fy - 6 * s,
                         fill="#ffd60a", outline="", smooth=True)
        c.create_oval(fx - 2.5 * s, fy - 12 * s, fx + 2.5 * s, fy - 4 * s, fill="#fff3b0", outline="")

    def draw_rangoli(self, cx, cy, r):
        c = self.c
        petals = 12
        for i in range(petals):
            a = 2 * math.pi * i / petals + self.t * 0.004
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.28
            col = FIREWORK_COLORS[i % len(FIREWORK_COLORS)]
            c.create_oval(px - 9, py - 5, px + 9, py + 5, fill=col, outline="")
            c.create_oval(px - 3, py - 2, px + 3, py + 2, fill="#ffffff", outline="")
        c.create_oval(cx - 12, cy - 4, cx + 12, cy + 4, fill="#ffd700", outline="")

    def draw_text(self):
        c = self.c
        period = 220
        idx = (self.t // period) % len(WISHES)
        phase = (self.t % period) / period
        alpha = min(1, phase * 6, (1 - phase) * 6)
        text = WISHES[idx]
        big = idx == 0
        size = 64 if big else 28
        gold = blend("#0b0620", "#ffd700", alpha)
        glow = blend("#0b0620", "#ff6b35", alpha * 0.8)
        y = 150 + math.sin(self.t * 0.04) * 6
        font = ("Georgia", size, "bold") if big else ("Georgia", size, "italic")
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            c.create_text(W / 2 + dx, y + dy, text=text, fill=glow, font=font, width=W - 100,
                          justify="center")
        c.create_text(W / 2, y, text=text, fill=gold, font=font, width=W - 100, justify="center")
        if big:
            c.create_text(W / 2, y + 62, text="\u2728  Deepavali ki Hardik Shubhkamnayein  \u2728",
                          fill=blend("#0b0620", "#ffe9a8", alpha), font=("Georgia", 18))

    def draw_embers(self):
        for e in self.embers:
            e[1] -= e[2]
            e[0] += math.sin(self.t * 0.03 + e[3]) * 0.6
            if e[1] < H - 260:
                e[0], e[1] = random.randint(0, W), H - random.randint(0, 40)
            k = (e[1] - (H - 260)) / 260
            self.c.create_oval(e[0], e[1], e[0] + 3, e[1] + 3,
                               fill=blend("#0b0620", "#ffb703", k), outline="")

    # ---------- main loop ----------
    def tick(self):
        self.t += 1
        c = self.c
        c.delete("all")

        if random.random() < 0.025:
            self.launch()

        self.draw_sky()

        for r in self.rockets[:]:
            if not r.update():
                if r.vy >= -1:
                    self.explode(r.x, r.y, r.color)
                    self.rockets.remove(r)
                    continue
            c.create_oval(r.x - 2, r.y - 2, r.x + 2, r.y + 2, fill="#ffffff", outline="")
            c.create_line(r.x, r.y, r.x, r.y + 14, fill="#ffb703")

        alive = []
        for p in self.particles:
            if p.update():
                alive.append(p)
                k = p.life / p.max_life
                col = blend("#0b0620", p.color, k)
                for i, (tx, ty) in enumerate(p.trail):
                    tk_ = (i + 1) / (len(p.trail) + 1) * k * 0.5
                    c.create_oval(tx - 1, ty - 1, tx + 1, ty + 1,
                                  fill=blend("#0b0620", p.color, tk_), outline="")
                s = p.size * (0.5 + k * 0.5)
                c.create_oval(p.x - s, p.y - s, p.x + s, p.y + s, fill=col, outline="")
        self.particles = alive

        self.draw_text()

        # ground glow + decorations
        c.create_rectangle(0, H - 70, W, H, fill="#1a0a24", outline="")
        c.create_line(0, H - 70, W, H - 70, fill="#ffb703", width=2)
        self.draw_embers()
        for x in range(120, W, 190):
            self.draw_rangoli(x + 95, H - 30, 55)
        for x in [100, 300, 500, 700, 900]:
            self.draw_diya(x, H - 85, 1.0 if x == 500 else 0.8)

        c.create_text(W - 12, 12, anchor="ne", fill="#6b5a86",
                      text="click = firework  |  space = burst  |  esc = quit", font=("Arial", 9))

        self.root.after(33, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    DiwaliApp(root)
    root.mainloop()