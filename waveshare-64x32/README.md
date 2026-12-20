# Christmas scenes for the Waveshare 64x32 panel

Five animated scenes, all different from the ones in the [Interstate 75 W version](../interstate75w):

1. Northern lights over a fjord with a little red cabin
2. Fireplace with stockings, a wreath and crackling fire
3. Window with a hanging Christmas star and a candle bridge, snow outside
4. Dancing gingerbread man next to a gingerbread house
5. A nisse with his bowl of julegrøt in front of a red barn

`preview.gif` shows what they look like. The scenes change every 25 seconds.

Buttons on the panel's driver board:

| Button | What it does |
|---|---|
| K0 | Next scene |
| K1 | Pause or resume automatic scene changes |
| K2 | Brightness: low, medium, high |

## Install (about 10 minutes)

The script runs on **CircuitPython**, a version of Python for small boards. You install CircuitPython once, then copy one file.

### Step 1: Find out which Pico you have

Look at the big square chip in the middle of the Pico board.

- It says **RP2040**: you have a **Pico W**.
- It says **RP2350**: you have a **Pico 2 W**.

### Step 2: Download CircuitPython

Open the page for your board and click **Download .UF2 now** (pick the newest stable version, not "Absolute Newest"):

- Pico W: https://circuitpython.org/board/raspberry_pi_pico_w/
- Pico 2 W: https://circuitpython.org/board/raspberry_pi_pico2_w/

You get a file whose name ends in `.uf2`.

### Step 3: Put the Pico into "copy firmware" mode

1. Unplug the USB cable from the Pico.
2. Hold down the white **BOOTSEL** button on the Pico itself.
3. While you hold it, plug the USB cable into the Pico and your computer.
4. Let go of the button.

A new drive called **RPI-RP2** (Pico W) or **RP2350** (Pico 2 W) shows up on your computer, like a USB stick.

### Step 4: Install CircuitPython

Drag the `.uf2` file onto that drive. The drive disappears after a few seconds and the board restarts. A new drive called **CIRCUITPY** appears. That means CircuitPython is installed. You only do this once.

### Step 5: Copy the Christmas script

1. Copy `code.py` from this folder onto the **CIRCUITPY** drive.
2. If the drive already has a `code.py`, replace it.
3. Wait a moment. The panel starts showing the northern lights.

From now on the scenes start by themselves whenever the panel gets power. The script uses only what is built into CircuitPython, so there is nothing else to install.

## If something looks wrong

- **Picture is upside down:** open `code.py` on the CIRCUITPY drive in a text editor, change `ROTATION = 0` to `ROTATION = 180`, and save. The board restarts by itself.
- **Too bright or too dim:** press K2, or change `START_BRIGHTNESS` (0, 1 or 2) in `code.py`.
- **Scenes change too fast or too slow:** change `SCENE_SECONDS`.
- **Panel stays dark:** make sure the panel's own power supply is connected the same way as for Waveshare's demo. USB from the computer alone may not power the LEDs.
- **Still dark, or you want to see error messages:** install Thonny (https://thonny.org), choose *Run > Configure interpreter > CircuitPython (generic)*, and open `code.py`. Any error is shown at the bottom of the window.
- **Colours look swapped (for example red shows as blue):** tell Claude which colour shows instead, and the pin order can be adjusted.

## Pin map used (from Waveshare's wiki)

R1 GP2, G1 GP3, B1 GP4, R2 GP5, G2 GP8, B2 GP9, A GP10, B GP16, C GP18, D GP20, CLK GP11, LAT GP12, OE GP13. Buttons K0 GP15, K1 GP19, K2 GP21.
