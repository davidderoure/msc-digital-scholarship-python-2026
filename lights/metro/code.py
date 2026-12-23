# CircuitPython runs this file when the board starts, and again whenever you save it.
import board

from examples import *
from metro import show

show(barber_pole, leds=300, pin=board.D6)

# To run something else, change the line above. Try: party, crossing, find_the_period
#
# prism has a lot of sums to do. This version shows exactly the same lights, but uses still
# to work out the parts that don't change once, instead of for every frame:
#
# fast_prism = mix(right(still(through(red, rainbow)), speed=15),
#                  right(still(through(green, rainbow)), speed=5),
#                  left(still(through(blue, rainbow)), speed=5))
