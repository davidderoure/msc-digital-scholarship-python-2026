"""Show patterns from lights.py on a real strip of WS2812B LEDs ("NeoPixels"), with CircuitPython.

    show(pattern)      run for ever, or until you stop the program

Copy these to the CIRCUITPY drive: lights.py, examples.py, demo.py, metro.py and code.py.
The board also needs the neopixel library: circup install neopixel
"""
import time

import board
import neopixel

from lights import colours

BILLION = 1000000000
DARK = (0, 0, 0)


def show(pattern, leds=300, seconds=None, pin=board.D12, brightness=0.2, limit=450, loop=None,
         cues=None, timings=False):
    """Play a pattern on the strip.

    pin         the pin that sends the data
    brightness  from 0 to 1
    limit       the most current the strip may take, in milliamps. Brighter moments are dimmed to fit.
    loop        go back to time 0 after this many seconds. The board's decimals lose accuracy as numbers
                grow, so use this for a show that runs for hours.
    cues        things to print on the serial console, as a list of (seconds, text), in order of time
    timings     True to print the number of frames per second, every 5 seconds

    The limit is for a strip powered from the Metro's own 5V pin. Adafruit's figures for that pin are
    about 500 mA when the board runs from USB, and about 800 mA from the DC socket, however large the
    power supply is. If the strip has its own power supply, set the limit to suit that instead.
    """
    if limit <= leds:
        raise ValueError("Even unlit, each LED takes about 1 mA: the limit must be more than " + str(leds))
    pixels = neopixel.NeoPixel(pin, leds, brightness=brightness, auto_write=False)
    start = time.monotonic_ns()         # whole numbers of nanoseconds: these stay exact for days
    last = None
    elapsed, frames, reported = 0, 0, 0
    before, cue = 0, 0
    try:
        while seconds is None or elapsed < seconds * BILLION:
            now = elapsed % (loop * BILLION) if loop else elapsed
            if cues:
                if now < before:                        # the show has gone back to the start
                    cue = 0
                before = now
                while cue < len(cues) and now >= cues[cue][0] * BILLION:
                    print(cues[cue][1])
                    cue += 1
            row = pattern(leds, now / BILLION)
            if row != last:
                if last is None:
                    colours(pattern, leds, 0)       # a clear message if the pattern makes numbers
                pixels[:] = [DARK if colour is None else colour for colour in row]
                pixels.brightness = min(brightness, _safe_brightness(row, limit))
                pixels.show()
                last = row
            frames += 1
            elapsed = time.monotonic_ns() - start
            if timings and elapsed - reported >= 5 * BILLION:
                print("time", now // BILLION, "- frames per second:", round(frames * BILLION / (elapsed - reported), 1))
                frames, reported = 0, elapsed
    finally:
        pixels.deinit()                 # everything off


def _safe_brightness(row, limit):
    # A WS2812B takes up to about 20 mA for each of its red, green and blue lights,
    # and about 1 mA for its electronics even when it is dark.
    light = sum([sum(colour) for colour in row if colour is not None]) * 20 / 255
    if light == 0:
        return 1
    return (limit - len(row)) / light
