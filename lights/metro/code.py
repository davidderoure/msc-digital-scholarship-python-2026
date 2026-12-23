# CircuitPython runs this file whenever the board gets power, and again whenever you save it.
import time
import traceback

import board
import supervisor

from demo import cues, demo, demo_length
from examples import *
from metro import show

PIN = board.D12         # the pin that sends the data to the strip
LEDS = 300
BRIGHTNESS = 0.2       # from 0 to 1
LIMIT = 450            # milliamps. This suits a strip powered from the Metro's own 5V pin, on USB
# LIMIT = 3000         # use this ONLY if the strip has its own 5V supply: see the wiring in DEMO.md

try:
    show(demo, leds=LEDS, pin=PIN, brightness=BRIGHTNESS, limit=LIMIT, loop=demo_length,
         cues=cues)                      # add timings=True to see the frames per second

    # To run one pattern instead, put a # in front of the line above, and use this one:
    # show(barber_pole, leds=LEDS, pin=PIN, brightness=BRIGHTNESS, limit=LIMIT)

except Exception as problem:            # nobody may be watching: say what went wrong, then start again
    traceback.print_exception(problem)
    time.sleep(10)
    supervisor.reload()
