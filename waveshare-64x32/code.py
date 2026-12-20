# Christmas scenes for the Waveshare Pico-RGB-Matrix-P3-64x32
# (Raspberry Pi Pico W / Pico 2 W running CircuitPython)
#
# Save this file to the CIRCUITPY drive as code.py and it starts
# automatically every time the board gets power.
#
# Buttons on the back of the panel:
#   K0  -> next scene
#   K1  -> pause / resume automatic scene changes
#   K2  -> change brightness (low / medium / high)
#
# Scenes: northern lights over a cabin, fireplace with stockings,
#         window with a Christmas star and candle bridge,
#         gingerbread man and house, nisse with his porridge.

import math
import random
import time

import board
import displayio
import framebufferio
import keypad
import rgbmatrix

try:
    import bitmaptools
except ImportError:
    bitmaptools = None

# ---------------------------------------------------------------- settings
SCENE_SECONDS = 25        # how long each scene shows before the next
BRIGHTNESS_LEVELS = (0.25, 0.55, 1.0)
START_BRIGHTNESS = 1      # index into BRIGHTNESS_LEVELS (0 = low)
ROTATION = 0              # set to 180 if the picture is upside down
FPS = 25

W = 64
H = 32

# ---------------------------------------------------------------- hardware
displayio.release_displays()
matrix = rgbmatrix.RGBMatrix(
    width=W, height=H, bit_depth=5,
    rgb_pins=[board.GP2, board.GP3, board.GP4, board.GP5, board.GP8, board.GP9],
    addr_pins=[board.GP10, board.GP16, board.GP18, board.GP20],
    clock_pin=board.GP11, latch_pin=board.GP12, output_enable_pin=board.GP13,
    doublebuffer=True)
display = framebufferio.FramebufferDisplay(matrix, auto_refresh=False, rotation=ROTATION)

keys = keypad.Keys((board.GP15, board.GP19, board.GP21), value_when_pressed=False, pull=True)

# ---------------------------------------------------------------- colours
COLOURS = [
    (0, 0, 0),         # 0 black
    (0, 0, 16),        # 1 night sky
    (255, 255, 255),   # 2 white
    (190, 200, 255),   # 3 snow
    (60, 70, 100),     # 4 dim snow / shadow
    (220, 0, 0),       # 5 red
    (100, 0, 0),       # 6 dark red
    (0, 150, 30),      # 7 green
    (0, 60, 15),       # 8 dark green
    (255, 170, 0),     # 9 gold
    (255, 230, 90),    # 10 yellow
    (255, 90, 0),      # 11 orange
    (110, 50, 10),     # 12 brown
    (50, 20, 4),       # 13 dark brown
    (255, 160, 110),   # 14 skin
    (100, 100, 110),   # 15 grey
    (35, 35, 45),      # 16 dark grey
    (20, 25, 55),      # 17 mountain
    (120, 130, 180),   # 18 mountain snow
    (0, 6, 30),        # 19 water
    (255, 190, 60),    # 20 warm window
    (200, 95, 25),     # 21 gingerbread
    (255, 60, 150),    # 22 pink
    (40, 70, 230),     # 23 blue
    (0, 35, 15),       # 24 aurora 1 (faint)
    (0, 90, 40),       # 25 aurora 2
    (20, 190, 80),     # 26 aurora 3
    (120, 255, 170),   # 27 aurora 4 (brightest)
    (60, 0, 80),       # 28 aurora purple
    (40, 8, 6),        # 29 wall
    (230, 220, 190),   # 30 cream
    (120, 60, 0),      # 31 glow
    (60, 25, 0),       # 32 dim glow
]
(BLACK, NIGHT, WHITE, SNOW, DIM_SNOW, RED, DARK_RED, GREEN, DARK_GREEN, GOLD,
 YELLOW, ORANGE, BROWN, DARK_BROWN, SKIN, GREY, DARK_GREY, MOUNTAIN, MOUNTAIN_SNOW,
 WATER, WINDOW, GINGER, PINK, BLUE, AUR1, AUR2, AUR3, AUR4, AUR_PURPLE, WALL,
 CREAM, GLOW, DIM_GLOW) = range(len(COLOURS))

palette = displayio.Palette(len(COLOURS))


def set_brightness(level):
    for i, (r, g, b) in enumerate(COLOURS):
        palette[i] = (int(r * level) << 16) | (int(g * level) << 8) | int(b * level)


frame = displayio.Bitmap(W, H, len(COLOURS))
bg = displayio.Bitmap(W, H, len(COLOURS))
root = displayio.Group()
root.append(displayio.TileGrid(frame, pixel_shader=palette))
display.root_group = root


# ---------------------------------------------------------------- drawing helpers
def px(b, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        b[x, y] = c


def rect(b, x, y, w, h, c):
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    if bitmaptools:
        bitmaptools.fill_region(b, x0, y0, x1, y1, c)
    else:
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                b[xx, yy] = c


def line(b, x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(b, x0, y0, c)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(b, cx, cy, r, c):
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r + r:
                px(b, cx + x, cy + y, c)


def sprite(b, rows, pal, ox, oy, flip=False):
    for y, row in enumerate(rows):
        n = len(row)
        for x, ch in enumerate(row):
            if ch != ".":
                px(b, ox + (n - 1 - x if flip else x), oy + y, pal[ch])


def copy_bg():
    if bitmaptools:
        bitmaptools.blit(frame, bg, 0, 0)
    else:
        for y in range(H):
            for x in range(W):
                frame[x, y] = bg[x, y]


class Snow:
    def __init__(self, count, x0=0, x1=W, y0=0, y1=H, mask=None):
        self.x0, self.x1, self.y0, self.y1, self.mask = x0, x1, y0, y1, mask
        self.flakes = [[random.uniform(x0, x1), random.uniform(y0, y1),
                        random.uniform(3, 8), random.uniform(0, 6.3)]
                       for _ in range(count)]

    def draw(self, t, dt):
        for f in self.flakes:
            f[1] += f[2] * dt
            if f[1] >= self.y1:
                f[1] = self.y0
                f[0] = random.uniform(self.x0, self.x1)
            x = int(f[0] + 1.2 * math.sin(t * 1.3 + f[3]))
            y = int(f[1])
            if self.x0 <= x < self.x1 and (self.mask is None or y < self.mask[x]):
                px(frame, x, y, SNOW if f[2] > 5.5 else DIM_SNOW)


STARS = ((3, 2), (10, 5), (15, 1), (21, 7), (29, 3), (35, 6), (40, 1),
         (47, 4), (53, 2), (60, 6), (6, 9), (57, 10))


def twinkle(t, stars, mask=None):
    for i, (x, y) in enumerate(stars):
        if mask is not None and y >= mask[x]:
            continue
        v = math.sin(t * 2.1 + i * 1.9)
        if v > 0.5:
            px(frame, x, y, WHITE)
        elif v > -0.5:
            px(frame, x, y, DIM_SNOW)


# ---------------------------------------------------------------- scene 1: northern lights
class AuroraScene:
    def __init__(self):
        bg.fill(NIGHT)
        # mountains on the far side of the fjord
        peaks = ((6, 14, 0.9), (22, 9, 0.75), (38, 13, 0.8), (54, 10, 0.7))
        self.sky = [0] * W
        for x in range(W):
            top = min(int(py + abs(x - pxk) * s) for pxk, py, s in peaks)
            top = min(top, 22)
            self.sky[x] = top
            for y in range(top, 24):
                bg[x, y] = MOUNTAIN_SNOW if y < 14 or y - top < 1 else MOUNTAIN
        # fjord water
        rect(bg, 0, 24, W, 3, WATER)
        # snowy shore
        rect(bg, 0, 27, W, 5, SNOW)
        for x in range(0, W, 3):
            px(bg, x, 28 + (x % 2), DIM_SNOW)
        # little red cabin
        rect(bg, 40, 22, 11, 6, DARK_RED)
        rect(bg, 40, 22, 11, 1, RED)
        for i in range(7):           # snowy roof
            line(bg, 39 + i, 21 - i // 2 + 0, 52 - i, 21 - i // 2, WHITE)
        rect(bg, 42, 23, 2, 2, WINDOW)
        rect(bg, 47, 23, 2, 2, WINDOW)
        rect(bg, 45, 24, 2, 3, DARK_BROWN)
        rect(bg, 48, 16, 2, 3, DARK_GREY)   # chimney
        px(bg, 48, 16, WHITE)
        px(bg, 49, 16, WHITE)
        # pine trees
        for tx, th in ((5, 9), (11, 7), (16, 5), (57, 8), (62, 6)):
            for k in range(th):
                hw = k // 2
                line(bg, tx - hw, 28 - th + k, tx + hw, 28 - th + k, DARK_GREEN)
            px(bg, tx, 28 - th, SNOW)
        self.smoke = []
        self.snow = Snow(10, mask=self.sky)

    def draw(self, t, dt):
        copy_bg()
        twinkle(t, STARS, self.sky)
        sky = self.sky
        for x in range(W):
            base = 9 + 2.6 * math.sin(x * 0.11 + t * 0.45) + 1.4 * math.sin(x * 0.27 - t * 0.9)
            glow = 0.5 + 0.5 * math.sin(x * 0.19 - t * 1.4) * math.sin(x * 0.05 + t * 0.3)
            if glow < 0.15:
                continue
            length = 2 + int(glow * 7)
            yb = int(base)
            for k in range(length):
                y = yb - k
                if y < 0:
                    break
                if y >= sky[x]:
                    continue
                f = glow * (1 - k / length)
                if k == length - 1 and glow > 0.5:
                    c = AUR_PURPLE
                elif f > 0.55:
                    c = AUR4
                elif f > 0.35:
                    c = AUR3
                elif f > 0.18:
                    c = AUR2
                else:
                    c = AUR1
                frame[x, y] = c
            # reflection in the water
            if glow > 0.55 and (x + int(t * 6)) % 3:
                px(frame, x, 24 + (x + int(t * 4)) % 3, AUR2 if glow > 0.75 else AUR1)
        # chimney smoke
        if random.random() < dt * 4:
            self.smoke.append([48.5, 15.0, 0.0])
        for p in self.smoke:
            p[2] += dt
            p[1] -= dt * 3
            p[0] += dt * 1.5 + 0.3 * math.sin(p[2] * 3)
        self.smoke = [p for p in self.smoke if p[2] < 2.5]
        for x, y, age in self.smoke:
            px(frame, int(x), int(y), GREY if age < 1.2 else DARK_GREY)
        self.snow.draw(t, dt)


# ---------------------------------------------------------------- scene 2: fireplace
STOCKING = (
    "wwwww.",
    "wwwww.",
    "sssss.",
    "sssss.",
    "sssss.",
    "ssssss",
    "sssssss",
    ".sssss.",
)


class FireplaceScene:
    def __init__(self):
        bg.fill(WALL)
        for x in range(1, W, 6):                 # wallpaper stripes
            rect(bg, x, 0, 1, 29, DARK_RED)
        rect(bg, 0, 29, W, 3, BROWN)            # wooden floor
        for x in range(0, W, 9):
            px(bg, x, 30, DARK_BROWN)
        # stone surround
        rect(bg, 13, 11, 38, 18, GREY)
        for y in range(12, 29, 3):
            rect(bg, 13, y, 38, 1, DARK_GREY)
            off = 0 if (y // 3) % 2 else 3
            for x in range(13 + off, 51, 6):
                rect(bg, x, y - 2, 1, 2, DARK_GREY)
        rect(bg, 22, 16, 20, 13, BLACK)          # opening
        rect(bg, 21, 15, 22, 1, DARK_GREY)
        rect(bg, 11, 9, 42, 2, BROWN)            # mantel shelf
        rect(bg, 11, 10, 42, 1, DARK_BROWN)
        # logs
        rect(bg, 24, 26, 16, 2, BROWN)
        line(bg, 26, 25, 37, 27, DARK_BROWN)
        line(bg, 26, 27, 37, 25, BROWN)
        # wreath above the mantel
        for a in range(24):
            ang = a * 6.283 / 24
            px(bg, 32 + int(round(3.6 * math.cos(ang))), 4 + int(round(3.6 * math.sin(ang))), GREEN)
            px(bg, 32 + int(round(2.6 * math.cos(ang))), 4 + int(round(2.6 * math.sin(ang))), DARK_GREEN)
        for bx, by in ((29, 2), (35, 3), (31, 7), (34, 6)):
            px(bg, bx, by, RED)
        rect(bg, 31, 7, 3, 1, RED)
        px(bg, 30, 8, RED)
        px(bg, 34, 8, RED)
        # stockings hanging from the mantel
        sprite(bg, STOCKING, {"w": WHITE, "s": RED}, 14, 11)
        sprite(bg, STOCKING, {"w": WHITE, "s": GREEN}, 43, 11, flip=True)
        # presents on the floor
        for x, w, h, c, r in ((3, 7, 5, BLUE, GOLD), (54, 6, 4, GREEN, RED), (60, 4, 6, RED, WHITE)):
            rect(bg, x, 29 - h, w, h, c)
            rect(bg, x + w // 2, 29 - h, 1, h, r)
            rect(bg, x, 29 - h + h // 2, w, 1, r)
        self.sparks = []

    def draw(self, t, dt):
        copy_bg()
        # flames
        for x in range(23, 41):
            h = (5 + 2.5 * math.sin(x * 0.8 + t * 7) + 1.8 * math.sin(x * 1.9 - t * 11)
                 - abs(x - 31.5) * 0.35 + random.random() * 1.5)
            h = int(h)
            for k in range(h):
                y = 25 - k
                if y < 17:
                    break
                f = k / max(h, 1)
                frame[x, y] = YELLOW if f < 0.35 else ORANGE if f < 0.7 else RED
        for x in (22, 41):                       # glow on the opening edges
            for y in range(20, 28):
                if random.random() < 0.5:
                    frame[x, y] = DIM_GLOW
        # sparks
        if random.random() < dt * 6:
            self.sparks.append([random.uniform(26, 38), 20.0, random.uniform(-2, 2)])
        for s in self.sparks:
            s[1] -= dt * 6
            s[0] += s[2] * dt
        self.sparks = [s for s in self.sparks if s[1] > 16]
        for x, y, _ in self.sparks:
            px(frame, int(x), int(y), GOLD)
        # garland lights along the mantel
        step = int(t * 2)
        for i, x in enumerate(range(12, 53, 4)):
            c = (RED, GOLD, GREEN, BLUE)[(i + step) % 4]
            px(frame, x, 8, c)


# ---------------------------------------------------------------- scene 3: window star
class WindowScene:
    def __init__(self):
        bg.fill(WALL)
        rect(bg, 9, 1, 46, 25, NIGHT)            # glass
        # distant snowy hills + houses outside
        for x in range(9, 55):
            top = 20 + int(2 * math.sin(x * 0.15))
            rect(bg, x, top, 1, 26 - top, DIM_SNOW)
        for hx in (14, 46):
            rect(bg, hx, 17, 4, 3, DARK_GREY)
            px(bg, hx + 1, 18, WINDOW)
        # window frame
        rect(bg, 8, 0, 48, 1, CREAM)
        rect(bg, 8, 0, 1, 26, CREAM)
        rect(bg, 55, 0, 1, 26, CREAM)
        rect(bg, 31, 0, 2, 26, CREAM)
        rect(bg, 8, 13, 48, 1, CREAM)
        # window sill
        rect(bg, 5, 26, 54, 2, CREAM)
        rect(bg, 5, 28, 54, 1, DIM_SNOW)
        # curtains
        for x0, x1, tie in ((2, 11, 17), (52, 61, 17)):
            for x in range(x0, x1 + 1):
                rect(bg, x, 0, 1, 26, RED if (x - x0) % 3 else DARK_RED)
            rect(bg, x0, tie, x1 - x0 + 1, 1, GOLD)
        # candle bridge (wooden arch)
        for i in range(7):
            cx = 20 + i * 4
            yb = 25 - (3 - abs(i - 3)) * 2
            rect(bg, cx - 2, yb, 5, 26 - yb, BROWN)
            rect(bg, cx - 2, yb, 5, 1, GOLD)
            rect(bg, cx, yb - 3, 1, 3, CREAM)
        self.snow = Snow(26, 9, 55, 1, 26)
        self.bulbs = [(20 + i * 4, 25 - (3 - abs(i - 3)) * 2 - 4) for i in range(7)]

    def draw(self, t, dt):
        copy_bg()
        self.snow.draw(t, dt)
        # keep the frame on top of the snow
        rect(frame, 31, 1, 2, 25, CREAM)
        rect(frame, 9, 13, 46, 1, CREAM)
        # candle bulbs
        for i, (x, y) in enumerate(self.bulbs):
            px(frame, x, y, YELLOW if random.random() < 0.9 else GOLD)
            px(frame, x, y - 1, ORANGE)
        # hanging star
        cx = 32 + int(round(1.2 * math.sin(t * 1.1)))
        cy = 8
        rect(frame, 32, 1, 1, 2, GOLD)
        line(frame, 32, 2, cx, cy - 5, GOLD)
        pulse = 0.5 + 0.5 * math.sin(t * 2.5)
        disc(frame, cx, cy, 5, DIM_GLOW)
        disc(frame, cx, cy, 3, GLOW)
        for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0)):
            line(frame, cx, cy, cx + dx, cy + dy, GOLD)
        for dx, dy in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
            line(frame, cx, cy, cx + dx, cy + dy, ORANGE)
        disc(frame, cx, cy, 1, YELLOW)
        if pulse > 0.6:
            px(frame, cx, cy, WHITE)
        rect(frame, cx - 2, cy + 6, 5, 1, GOLD)  # little paper fringe
        for k in range(-2, 3, 2):
            px(frame, cx + k, cy + 7, GOLD)


# ---------------------------------------------------------------- scene 4: gingerbread
MAN_BODY = (
    "....ggg....",
    "...ggggg...",
    "...gwgwg...",
    "...ggggg...",
    "...gwwwg...",
    "....ggg....",
    "...ggggg...",
    "...ggrgg...",
    "...ggggg...",
    "...ggrgg...",
    "...ggggg...",
    "...gg.gg...",
    "..wgg.ggw..",
    "..gg...gg..",
)
# arm pixels relative to the sprite: (x, y); the last pixel is an icing cuff
ARMS_UP = ((2, 6), (1, 5), (0, 4), (0, 3), (8, 6), (9, 5), (10, 4), (10, 3))
ARMS_DOWN = ((2, 6), (1, 7), (0, 8), (0, 9), (8, 6), (9, 7), (10, 8), (10, 9))


class GingerbreadScene:
    def __init__(self):
        bg.fill(NIGHT)
        rect(bg, 0, 28, W, 4, SNOW)
        # gingerbread house
        rect(bg, 37, 16, 22, 12, GINGER)
        for i in range(10):                      # roof
            line(bg, 34 + i, 17 - i, 61 - i, 17 - i, BROWN if i < 9 else GINGER)
        for x in range(34, 62):                  # icing along roof edge
            px(bg, x, 17 if x % 2 else 18, WHITE)
        for i in range(10):
            px(bg, 34 + i, 17 - i, WHITE)
            px(bg, 61 - i, 17 - i, WHITE)
        for i, (x, y) in enumerate(((40, 13), (44, 11), (48, 10), (52, 11), (56, 14), (46, 14), (51, 14))):
            px(bg, x, y, (RED, GREEN, PINK, BLUE)[i % 4])
        rect(bg, 45, 21, 5, 7, DARK_BROWN)       # door
        for y in range(21, 28):
            px(bg, 44, y, WHITE)
            px(bg, 50, y, WHITE)
        rect(bg, 44, 20, 7, 1, WHITE)
        px(bg, 48, 24, GOLD)
        for wx in (39, 53):                      # windows
            rect(bg, wx, 19, 4, 4, WINDOW)
            rect(bg, wx - 1, 18, 6, 1, WHITE)
            rect(bg, wx - 1, 23, 6, 1, WHITE)
            rect(bg, wx + 2, 19, 1, 4, WHITE)
        for x in range(37, 59, 3):               # candy along the base
            px(bg, x, 27, (RED, GREEN, PINK)[x % 3])
        # candy canes in the snow
        for cx in (3, 28):
            for y in range(19, 29):
                px(bg, cx, y, RED if y % 2 else WHITE)
            px(bg, cx + 1, 18, WHITE)
            px(bg, cx + 2, 18, RED)
            px(bg, cx + 3, 19, WHITE)
            px(bg, cx + 3, 20, RED)
        self.snow = Snow(18, y1=28)

    def draw(self, t, dt):
        copy_bg()
        twinkle(t, STARS[:6])
        self.snow.draw(t, dt)
        beat = int(t * 3) % 4
        hop = 1 if beat in (1, 3) else 0
        x = 9 + int(round(5 * math.sin(t * 0.8)))
        y = 14 - hop
        sprite(frame, MAN_BODY, {"g": GINGER, "w": WHITE, "r": RED}, x, y)
        arms = ARMS_UP if beat < 2 else ARMS_DOWN
        for i, (ax, ay) in enumerate(arms):
            px(frame, x + ax, y + ay, WHITE if i % 4 == 3 else GINGER)
        # shadow on the snow
        rect(frame, x + 2, 28, 7, 1, DIM_SNOW)


# ---------------------------------------------------------------- scene 5: nisse with porridge
NISSE = (
    ".......rrr.........",
    ".....rrrrrrr.......",
    "....rrrrrrrrr......",
    "...rrrrrrrrrrr.....",
    "...rrrrrrrrrrr.....",
    "...ddddddddddd.....",
    "...sskssssksss.....",
    "...wssssnnsssw.....",
    "...wwwwwwwwwww.....",
    "....wwwwwwwww......",
    "....wwwwwwwww......",
    ".....wwwwwww.......",
    "...gggwwwwwggg.....",
    "..gggggggggggggs...",
    "..ggggggggggggg....",
    "..sggggggggggg.....",
    "...ggggggggggg.....",
    "...bbbbbbbbbbb.....",
    "...ppppppppppp.....",
    "...ppppp.ppppp.....",
    "..kkkkkk.kkkkkk....",
)


class NisseScene:
    def __init__(self):
        bg.fill(NIGHT)
        # crescent moon
        disc(bg, 6, 6, 4, CREAM)
        disc(bg, 8, 5, 4, NIGHT)
        # red barn (laave)
        rect(bg, 38, 11, 24, 17, DARK_RED)
        for x in range(38, 62, 2):
            rect(bg, x, 12, 1, 16, RED)
        for i in range(8):
            line(bg, 36 + i, 11 - i, 63 - i, 11 - i, WHITE if i < 2 else DARK_GREY)
        rect(bg, 45, 18, 10, 10, DARK_BROWN)     # barn doors
        line(bg, 45, 18, 54, 27, CREAM)
        line(bg, 54, 18, 45, 27, CREAM)
        rect(bg, 45, 18, 10, 1, CREAM)
        rect(bg, 49, 18, 1, 10, CREAM)
        rect(bg, 41, 14, 2, 2, WINDOW)
        rect(bg, 57, 14, 2, 2, WINDOW)
        # snow on the ground
        rect(bg, 0, 28, W, 4, SNOW)
        for x in range(0, W, 4):
            px(bg, x, 28, WHITE)
        # the nisse
        sprite(bg, NISSE, {"r": RED, "d": DARK_RED, "s": SKIN, "k": DARK_GREY,
                           "n": PINK, "w": WHITE, "g": GREY, "b": DARK_BROWN,
                           "p": BROWN}, 16, 8)
        # bowl of porridge with a knob of butter, on the snow
        rect(bg, 3, 24, 10, 3, BLUE)
        rect(bg, 4, 27, 8, 1, BLUE)
        rect(bg, 3, 23, 10, 1, CREAM)
        px(bg, 7, 22, GOLD)
        px(bg, 8, 22, GOLD)
        self.steam = []
        self.snow = Snow(18, y1=28)

    def draw(self, t, dt):
        copy_bg()
        twinkle(t, ((15, 2), (24, 4), (30, 1), (34, 6), (59, 2)))
        # blinking eyes
        if int(t * 10) % 37 == 0:
            px(frame, 21, 14, SKIN)
            px(frame, 26, 14, SKIN)
        # floppy hat tip swings
        sw = 1 + math.sin(t * 1.8)
        for k in range(3):
            px(frame, 24 + k, 8 + int(k * sw * 0.8), RED)
        px(frame, 27, 8 + int(3 * sw * 0.8), WHITE)   # pompom
        # spoon waving in his hand
        a = math.sin(t * 3)
        sx, sy = 32, 21
        ex, ey = sx + 2, sy - 3 - int(round(a * 1.5))
        line(frame, sx, sy, ex, ey, GREY)
        px(frame, ex, ey - 1, CREAM)
        # steam from the porridge
        if random.random() < dt * 5:
            self.steam.append([random.uniform(4, 12), 21.0, 0.0])
        for s in self.steam:
            s[2] += dt
            s[1] -= dt * 2.5
            s[0] += 0.4 * math.sin(s[2] * 4)
        self.steam = [s for s in self.steam if s[2] < 1.6]
        for x, y, age in self.steam:
            px(frame, int(x), int(y), DIM_SNOW if age < 0.9 else DARK_GREY)
        self.snow.draw(t, dt)


# ---------------------------------------------------------------- main loop
SCENES = [AuroraScene, FireplaceScene, WindowScene, GingerbreadScene, NisseScene]


def run():
    level = START_BRIGHTNESS
    set_brightness(BRIGHTNESS_LEVELS[level])
    index = 0
    scene = SCENES[index]()
    auto = True
    now = scene_start = last = time.monotonic_ns()
    frame_ns = 1_000_000_000 // FPS
    while True:
        now = time.monotonic_ns()
        dt = min((now - last) / 1e9, 0.2)
        last = now
        t = ((now - scene_start) % 600_000_000_000) / 1e9

        switch = False
        event = keys.events.get()
        while event:
            if event.pressed:
                if event.key_number == 0:
                    switch = True
                elif event.key_number == 1:
                    auto = not auto
                elif event.key_number == 2:
                    level = (level + 1) % len(BRIGHTNESS_LEVELS)
                    set_brightness(BRIGHTNESS_LEVELS[level])
            event = keys.events.get()
        if auto and now - scene_start > SCENE_SECONDS * 1_000_000_000:
            switch = True
        if switch:
            index = (index + 1) % len(SCENES)
            scene = SCENES[index]()
            scene_start = time.monotonic_ns()

        scene.draw(t, dt)
        display.refresh(minimum_frames_per_second=0)

        spare = frame_ns - (time.monotonic_ns() - now)
        if spare > 0:
            time.sleep(spare / 1e9)


if __name__ == "__main__":
    run()
