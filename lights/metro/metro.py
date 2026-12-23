"""Show patterns from lights.py on a real strip of WS2812B LEDs ("NeoPixels"), with CircuitPython.

    show(pattern)      run for ever, or until you stop the program

Copy these to the CIRCUITPY drive: lights.py, examples.py, metro.py and code.py.
The board also needs the neopixel library: circup install neopixel
"""
import time

import board
import neopixel

from lights import colours


def show(pattern, leds=300, seconds=None, pin=board.D6, brightness=0.2, limit=450):
    """Play a pattern on the strip.

    pin         the pin that sends the data
    brightness  from 0 to 1
    limit       the most current the strip may take, in milliamps. Brighter moments are dimmed to fit.

    The limit is for a strip powered from the Metro's own 5V pin. Adafruit's figures for that pin are
    about 500 mA when the board runs from USB, and about 800 mA from the DC socket, however large the
    power supply is. If the strip has its own power supply, set the limit to suit that instead.
    """
    if limit <= leds:
        raise ValueError("Even unlit, each LED takes about 1 mA: the limit must be more than " + str(leds))
    pixels = neopixel.NeoPixel(pin, leds, brightness=brightness, auto_write=False)
    start = time.monotonic_ns()
    last = None
    frames, next_report = 0, 5
    t = 0
    try:
        while seconds is None or t < seconds:
            row = colours(pattern, leds, t)
            if row != last:
                pixels[:] = row
                pixels.brightness = min(brightness, _safe_brightness(row, limit))
                pixels.show()
                last = row
            frames += 1
            t = (time.monotonic_ns() - start) / 1000000000
            if t >= next_report:
                print("frames per second:", round(frames / 5, 1))
                frames, next_report = 0, t + 5
    finally:
        pixels.deinit()                 # everything off


def _safe_brightness(row, limit):
    # A WS2812B takes up to about 20 mA for each of its red, green and blue lights,
    # and about 1 mA for its electronics even when it is dark.
    light = sum([sum(colour) for colour in row]) * 20 / 255
    if light == 0:
        return 1
    return (limit - len(row)) / light
