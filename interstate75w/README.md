# Christmas scenes for the Pimoroni Interstate 75 W

Five animated scenes for a **Pimoroni Interstate 75 W** driving a **64x32 HUB75 LED matrix**:

1. Christmas tree with twinkling lights
2. Snowman
3. Santa's sleigh flying past the moon
4. Scrolling greeting ("Merry Christmas!" and "God Jul!")
5. Advent candles

![Preview](preview.gif)

The scenes change every 20 seconds.

| Button | What it does |
|---|---|
| A | Next scene |
| A (hold for about a second) | Pause or resume automatic scene changes. The board's LED glows blue while paused. |
| B | Change brightness: very low, low, medium, high. The board remembers your choice after it is unplugged. |

## Install (about 10 minutes)

The script runs on Pimoroni's **MicroPython** firmware for the Interstate 75 W. You install the firmware once, then save one file to the board.

### Step 1: Find out which chip you have

Look at the square chip on the Interstate 75 W board.

- It says **RP2040**: you need the RP2040 W firmware.
- It says **RP2350**: you need the RP2350 W firmware.

### Step 2: Download the firmware

Go to https://github.com/pimoroni/interstate75/releases, open the newest release and, under **Assets**, download the `.uf2` file for the **Interstate 75 W** that matches your chip (RP2040 or RP2350). Pick the W build, since this is the wireless board.

### Step 3: Put the board into "copy firmware" mode

1. Unplug the USB cable from the board.
2. Hold down the **BOOT** button.
3. While you hold it, plug the USB cable into the board and your computer.
4. Let go of the button.

A new drive (**RPI-RP2** or **RP2350**) shows up on your computer, like a USB stick.

### Step 4: Install the firmware

Drag the `.uf2` file onto that drive. The drive disappears after a few seconds and the board restarts with MicroPython. You only do this once.

### Step 5: Save the Christmas script to the board

1. Install **Thonny** from https://thonny.org and open it.
2. Choose *Run > Configure interpreter*, pick **MicroPython (Raspberry Pi Pico)**, and select the board's port.
3. Open `main.py` from this folder in Thonny.
4. Choose *File > Save as...*, pick **Raspberry Pi Pico** (the board), and save it as `main.py`.
5. Unplug and replug the board, or press the RESET button. The panel starts showing the tree.

From now on the scenes start by themselves whenever the panel gets power.

## Settings

Open `main.py` on the board in Thonny, change one of these near the top, and save:

- `MESSAGES`: the greetings that scroll across the screen.
- `SCENE_SECONDS`: how long each scene shows.
- `BRIGHTNESS_LEVELS`: the brightness steps that button B goes through, from 0.1 (very dim) to 1.0 (full).
- `START_BRIGHTNESS`: which step to start on before B has ever been pressed (0 is the first). The default is medium, since these panels are very bright.

## If something looks wrong

- **Panel stays dark:** make sure the panel's own 5V power supply is connected. USB from a computer alone may not power the LEDs.
- **Error about `interstate75`:** the firmware is not Pimoroni's Interstate 75 build. Repeat steps 2 to 4.
- **Want to see error messages:** open `main.py` in Thonny with the board connected and press *Run*. Any error is shown at the bottom of the window.
