# Christmas animations for Pimoroni Interstate 75 W + 64x32 HUB75 matrix
#
# Save this file to the board as main.py (e.g. with Thonny) and it starts
# automatically on power-up.
#
# Buttons:
#   A        -> next scene
#   A (hold) -> pause / resume automatic scene cycling (LED glows blue when paused)
#   B        -> change brightness (low / medium / high); remembered after power-off
#
# Scenes: tree with twinkling lights, snowman, Santa's sleigh,
#         scrolling greeting, advent candles.

import time
import random
from interstate75 import Interstate75, DISPLAY_INTERSTATE75_64X32, SWITCH_A, SWITCH_B

# ---------------------------------------------------------------- settings
MESSAGES = ["Merry Christmas!", "God Jul!"]  # edit freely
SCENE_SECONDS = 20      # how long each scene shows when cycling
BRIGHTNESS_LEVELS = (0.1, 0.25, 0.55, 1.0)  # what button B steps through
START_BRIGHTNESS = 2    # index into BRIGHTNESS_LEVELS, used until B is pressed
FPS = 30

i75 = Interstate75(display=DISPLAY_INTERSTATE75_64X32)
g = i75.display
W = i75.width
H = i75.height
g.set_font("bitmap8")


# Colours are kept as (r, g, b) at full strength and scaled to the current
# brightness when drawn, so brightness can change while running.
_level = 1.0
_pens = {}


def pen(r, g_, b):
    return (r, g_, b)


def sp(c):
    p = _pens.get(c)
    if p is None:
        p = g.create_pen(int(c[0] * _level), int(c[1] * _level), int(c[2] * _level))
        if len(_pens) < 200:
            _pens[c] = p
    g.set_pen(p)


def set_brightness(level):
    global _level
    _level = level
    _pens.clear()


BRIGHTNESS_FILE = "brightness.txt"


def load_brightness():
    try:
        with open(BRIGHTNESS_FILE) as f:
            i = int(f.read())
        if 0 <= i < len(BRIGHTNESS_LEVELS):
            return i
    except (OSError, ValueError):
        pass
    return START_BRIGHTNESS


def save_brightness(i):
    try:
        with open(BRIGHTNESS_FILE, "w") as f:
            f.write(str(i))
    except OSError:
        pass


BLACK = (0, 0, 0)
NIGHT = pen(0, 0, 18)
WHITE = pen(255, 255, 255)
SNOW = pen(200, 210, 255)
DIM_SNOW = pen(90, 100, 130)
GREEN = pen(0, 140, 30)
DARK_GREEN = pen(0, 80, 20)
RED = pen(220, 0, 0)
GOLD = pen(255, 180, 0)
YELLOW = pen(255, 230, 60)
BROWN = pen(110, 50, 10)
ORANGE = pen(255, 100, 0)
BLUE = pen(30, 60, 220)
SILVER = pen(180, 180, 200)
SKIN = pen(255, 170, 120)
MOON = pen(240, 230, 170)
TAN = pen(170, 110, 50)
WINDOW = pen(255, 190, 60)
HOUSE = pen(40, 20, 30)
CANDLE = pen(230, 230, 210)

LIGHT_COLOURS = [pen(255, 0, 0), pen(0, 220, 0), pen(40, 80, 255),
                 pen(255, 200, 0), pen(255, 0, 200), pen(0, 220, 220)]


# ---------------------------------------------------------------- helpers
class Snow:
    def __init__(self, count, max_y=H):
        self.max_y = max_y
        self.flakes = [[random.random() * W, random.random() * max_y,
                        3 + random.random() * 6, random.random() * 6.28]
                       for _ in range(count)]

    def update_draw(self, dt, t):
        for f in self.flakes:
            f[1] += f[2] * dt
            if f[1] >= self.max_y:
                f[1] = -1
                f[0] = random.random() * W
            x = int(f[0] + 1.5 * _sin(t * 1.5 + f[3]))
            sp(SNOW if f[2] > 6 else DIM_SNOW)
            g.pixel(x % W, int(f[1]))


def _sin(x):
    # cheap sine approximation, good enough for wobble
    x = x % 6.2832
    if x > 3.1416:
        x -= 6.2832
    return 1.27324 * x - 0.405285 * x * abs(x)


def sprite(rows, palette):
    pts = []
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                pts.append((x, y, palette[c]))
    return pts


def draw_sprite(pts, ox, oy):
    for x, y, p in pts:
        px = ox + x
        if 0 <= px < W:
            sp(p)
            g.pixel(px, oy + y)


def twinkle_stars(stars, t):
    for i, (x, y) in enumerate(stars):
        v = _sin(t * 2 + i * 1.7)
        sp(WHITE if v > 0.6 else DIM_SNOW)
        if v > -0.6:
            g.pixel(x, y)


STARS = [(3, 2), (11, 6), (17, 1), (27, 4), (36, 2), (41, 7), (46, 1), (59, 13), (7, 11), (33, 9)]


# ---------------------------------------------------------------- scene 1: tree
def _tree_halfwidth(y):
    hw = -1
    for top, bottom, wide in ((4, 12, 7), (9, 19, 11), (15, 27, 15)):
        if top <= y <= bottom:
            hw = max(hw, (y - top) * wide // (bottom - top))
    return hw


TREE_LIGHTS = []
for _y in range(7, 27, 3):
    _hw = _tree_halfwidth(_y)
    _off = 2 if (_y // 3) % 2 else 0
    for _x in range(32 - _hw + 1 + _off, 32 + _hw, 4):
        TREE_LIGHTS.append((_x, _y))


class TreeScene:
    def __init__(self):
        self.snow = Snow(28, 30)

    def draw(self, t, dt):
        sp(NIGHT)
        g.clear()
        self.snow.update_draw(dt, t)
        # tree
        sp(GREEN)
        g.triangle(32, 4, 25, 12, 39, 12)
        g.triangle(32, 9, 21, 19, 43, 19)
        g.triangle(32, 15, 17, 27, 47, 27)
        sp(DARK_GREEN)
        for y in (12, 19, 27):
            hw = _tree_halfwidth(y)
            g.line(32 - hw, y, 32 + hw + 1, y)
        sp(BROWN)
        g.rectangle(30, 28, 4, 2)
        # lights
        step = int(t * 3)
        for i, (x, y) in enumerate(TREE_LIGHTS):
            if (i + step) % 5 == 0:
                continue  # blink off
            sp(LIGHT_COLOURS[(i + step // 3) % len(LIGHT_COLOURS)])
            g.pixel(x, y)
        # star
        sp(YELLOW)
        for dx, dy in ((0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1)):
            g.pixel(32 + dx, 3 + dy)
        if int(t * 4) % 2:
            sp(WHITE)
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                g.pixel(32 + dx, 3 + dy)
        # ground + presents
        sp(WHITE)
        g.rectangle(0, 30, W, 2)
        self.present(5, 24, 8, 6, RED, GOLD)
        self.present(14, 26, 5, 4, BLUE, SILVER)
        self.present(50, 25, 7, 5, GREEN, RED)
        self.present(58, 27, 4, 3, GOLD, RED)

    @staticmethod
    def present(x, y, w, h, box, ribbon):
        sp(box)
        g.rectangle(x, y, w, h)
        sp(ribbon)
        g.line(x + w // 2, y, x + w // 2, y + h)
        g.line(x, y + h // 2, x + w, y + h // 2)
        g.pixel(x + w // 2 - 1, y - 1)
        g.pixel(x + w // 2 + 1, y - 1)


# ---------------------------------------------------------------- scene 2: snowman
class SnowmanScene:
    def __init__(self):
        self.snow = Snow(30, 28)

    def draw(self, t, dt):
        sp(NIGHT)
        g.clear()
        twinkle_stars(STARS, t)
        # crescent moon
        sp(MOON)
        g.circle(55, 6, 4)
        sp(NIGHT)
        g.circle(57, 5, 4)
        self.snow.update_draw(dt, t)
        # ground
        sp(WHITE)
        g.rectangle(0, 28, W, 4)
        g.circle(46, 30, 5)
        # little pine tree
        sp(DARK_GREEN)
        g.triangle(50, 12, 45, 20, 55, 20)
        g.triangle(50, 16, 43, 25, 57, 25)
        sp(BROWN)
        g.rectangle(49, 25, 2, 2)
        sp(WHITE)
        g.pixel(50, 12)
        g.line(47, 20, 53, 20)
        # snowman body
        sp(WHITE)
        g.circle(22, 23, 6)
        g.circle(22, 14, 4)
        g.circle(22, 7, 3)
        # hat
        sp(BLACK)
        g.rectangle(18, 3, 9, 1)
        g.rectangle(20, 0, 5, 3)
        sp(RED)
        g.rectangle(20, 2, 5, 1)
        # face
        sp(BLACK)
        g.pixel(21, 6)
        g.pixel(23, 6)
        g.pixel(21, 9)
        g.pixel(22, 9)
        g.pixel(23, 9)
        sp(ORANGE)
        g.line(23, 7, 27, 8)
        # scarf
        sp(RED)
        g.rectangle(19, 10, 7, 2)
        g.rectangle(24, 11, 2, 4)
        # buttons
        sp(BLACK)
        for y in (13, 15, 21, 24):
            g.pixel(22, y)
        # arms (right one waves)
        sp(BROWN)
        g.line(18, 14, 12, 10)
        g.pixel(11, 9)
        g.pixel(12, 8)
        wave = int(3 * _sin(t * 5))
        g.line(26, 14, 32, 9 + wave)
        g.pixel(33, 8 + wave)


# ---------------------------------------------------------------- scene 3: sleigh
SLEIGH = sprite([
    "..w..........",
    "...rr........",
    "...ss...bb...",
    "..rwwr.bbbb..",
    "r.rrrrrrrrrr.",
    "rrrrrrrrrrr..",
    ".rrrrrrrrr..y",
    "..yyyyyyyyyy.",
], {"w": WHITE, "r": RED, "s": SKIN, "b": BROWN, "y": GOLD})

_DEER_TOP = [
    ".......t.t",
    "........t.",
    ".......bbb",
    "bbbbbbbb..",
    ".bbbbbb...",
]
_PAL = {"t": TAN, "b": BROWN}
DEER_A = sprite(_DEER_TOP + [".b....b...", "b......b.."], _PAL)
DEER_B = sprite(_DEER_TOP + [".b....b...", "..b....b.."], _PAL)

HOUSES = [(0, 9, 7), (11, 12, 9), (26, 8, 6), (37, 11, 8), (51, 13, 9)]  # x, width, height


class SleighScene:
    def __init__(self):
        self.trail = []
        self.windows = []
        for hx, hw, hh in HOUSES:
            for wx in range(hx + 2, hx + hw - 2, 4):
                self.windows.append((wx, 32 - hh + 3, random.random() * 6.28))

    def draw(self, t, dt):
        sp(NIGHT)
        g.clear()
        twinkle_stars(STARS, t)
        sp(MOON)
        g.circle(8, 6, 4)
        # flight path loops across the sky
        span = W + 55
        x = int((t * 14) % span) - 40
        y = 7 + int(3 * _sin(t * 2.2))
        # sparkle trail
        self.trail.append([x + 1, y + 7, 1.0])
        for p in self.trail:
            p[2] -= dt * 1.2
        self.trail = [p for p in self.trail if p[2] > 0]
        for px, py, life in self.trail:
            if 0 <= px < W and random.random() < life:
                sp(GOLD if life > 0.5 else DIM_SNOW)
                g.pixel(px - int((1 - life) * 6), py + int((1 - life) * 4))
        # sleigh + reindeer
        draw_sprite(SLEIGH, x, y)
        frame = DEER_A if int(t * 6) % 2 else DEER_B
        sp(TAN)
        g.line(x + 11, y + 4, x + 30, y + 4)
        draw_sprite(frame, x + 15, y + 1)
        draw_sprite(frame, x + 27, y + 1)
        if int(t * 3) % 2 and x + 36 < W:   # Rudolph's nose
            sp(pen(255, 0, 0))
            g.pixel(x + 37, y + 3)
        # rooftops
        for hx, hw, hh in HOUSES:
            sp(HOUSE)
            g.rectangle(hx, 32 - hh, hw, hh)
            sp(WHITE)
            g.rectangle(hx, 32 - hh, hw, 1)
        sp(HOUSE)
        g.rectangle(15, 19, 2, 4)  # chimney
        sp(WHITE)
        g.rectangle(15, 19, 2, 1)
        for wx, wy, ph in self.windows:
            sp(WINDOW if _sin(t * 0.7 + ph) > -0.7 else HOUSE)
            g.rectangle(wx, wy, 2, 2)


# ---------------------------------------------------------------- scene 4: greeting
class GreetingScene:
    def __init__(self):
        self.snow = Snow(20)
        self.msg = 0
        self.offset = 0.0

    def draw(self, t, dt):
        sp(NIGHT)
        g.clear()
        self.snow.update_draw(dt, t)
        # candy-cane borders
        shift = int(t * 8)
        for x in range(W):
            for y in (0, 1, 30, 31):
                sp(RED if ((x + y + shift) // 3) % 2 else WHITE)
                g.pixel(x, y)
        text = MESSAGES[self.msg % len(MESSAGES)]
        text_w = g.measure_text(text, 2)
        self.offset += dt * 22
        x = W - int(self.offset)
        if x + text_w < 0:
            self.offset = 0
            self.msg += 1
        cx = x
        for i, ch in enumerate(text):
            sp(RED if i % 2 == 0 else GREEN)
            if ch == " ":
                cx += g.measure_text(" ", 2)
                continue
            bob = int(1.5 * _sin(t * 6 + i * 0.6))
            g.text(ch, cx, 8 + bob, -1, 2)
            cx += g.measure_text(ch, 2)


# ---------------------------------------------------------------- scene 5: advent candles
CANDLE_X = (9, 22, 37, 50)


class CandleScene:
    def draw(self, t, dt):
        sp(BLACK)
        g.clear()
        for i, cx in enumerate(CANDLE_X):
            flick = random.random()
            # glow
            sp(pen(40 + int(20 * flick), 15, 0))
            g.circle(cx + 2, 9, 5 + int(flick * 1.5))
            sp(pen(90, 40, 0))
            g.circle(cx + 2, 9, 3)
            # candle body
            sp(CANDLE)
            g.rectangle(cx, 13, 5, 13)
            sp(RED)
            g.rectangle(cx, 18, 5, 1)
            # wick + flame
            sp(BLACK)
            g.pixel(cx + 2, 12)
            lean = random.choice((-1, 0, 0, 0, 1))
            sp(ORANGE)
            g.rectangle(cx + 1, 9, 3, 3)
            sp(YELLOW)
            g.pixel(cx + 2, 10)
            g.pixel(cx + 2, 9)
            g.pixel(cx + 2 + lean, 8)
            if flick > 0.3:
                sp(ORANGE)
                g.pixel(cx + 2 + lean, 7)
        # wreath of greenery with berries
        sp(DARK_GREEN)
        g.rectangle(2, 25, 60, 5)
        sp(GREEN)
        for x in range(2, 62, 3):
            g.pixel(x, 25 + (x % 2))
            g.pixel(x + 1, 28 - (x % 3))
        sp(RED)
        for x in (5, 17, 30, 33, 44, 57):
            g.pixel(x, 26)
            g.pixel(x + 1, 27)


# ---------------------------------------------------------------- main loop
SCENES = [TreeScene, SnowmanScene, SleighScene, GreetingScene, CandleScene]


HOLD_MS = 800  # hold A this long to pause / resume


def run():
    level = load_brightness()
    set_brightness(BRIGHTNESS_LEVELS[level])
    index = 0
    scene = SCENES[index]()
    auto = True
    start = last = time.ticks_ms()
    scene_start = start
    prev_a = prev_b = False
    a_down = 0
    a_held = False
    while True:
        now = time.ticks_ms()
        dt = time.ticks_diff(now, last) / 1000
        last = now
        t = time.ticks_diff(now, start) / 1000

        a = i75.switch_pressed(SWITCH_A)
        b = i75.switch_pressed(SWITCH_B)
        switch = False
        if a and not prev_a:
            a_down = now
            a_held = False
        elif a and not a_held and time.ticks_diff(now, a_down) > HOLD_MS:
            a_held = True               # long press: pause / resume
            auto = not auto
            scene_start = now
            if auto:
                i75.set_led(0, 0, 0)
            else:
                i75.set_led(0, 0, 40)
        elif not a and prev_a and not a_held:
            switch = True               # short press: next scene
        if b and not prev_b:
            level = (level + 1) % len(BRIGHTNESS_LEVELS)
            set_brightness(BRIGHTNESS_LEVELS[level])
            save_brightness(level)
        prev_a, prev_b = a, b
        if auto and time.ticks_diff(now, scene_start) > SCENE_SECONDS * 1000:
            switch = True
        if switch:
            index = (index + 1) % len(SCENES)
            scene = SCENES[index]()
            scene_start = now

        scene.draw(t, dt)
        i75.update(g)

        spare = 1000 // FPS - time.ticks_diff(time.ticks_ms(), now)
        if spare > 0:
            time.sleep_ms(spare)


if __name__ == "__main__":
    run()
