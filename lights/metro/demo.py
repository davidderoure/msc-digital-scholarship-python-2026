"""A light show that explains itself, for leaving running: eleven patterns, 40 seconds each, then round again.

DEMO.md has something to say about each one.
"""
from lights import *
from examples import barber_pole, curtains, shrinking, digits, traffic

SECONDS_EACH = 40

# These show exactly the same lights as runner, find_the_period, crossing, prism and sierpinski in examples.py.
# still works out the parts that never change once only, so that a small board can keep up.
quick_rainbow = still(rainbow)
quick_digits = still(digits)

quick_runner = over(right(still(repeat(5, dot(white))), speed=20), quick_rainbow)
quick_period = agree(quick_digits, left(quick_digits))
quick_prism = mix(right(still(through(red, rainbow)), speed=15),
                  right(still(through(green, rainbow)), speed=5),
                  left(still(through(blue, rainbow)), speed=5))
quick_crossing = mix(right(still(beside(red, clear)), speed=30),
                     still(beside(green, clear)),
                     left(still(beside(blue, clear)), speed=30))
quick_sierpinski = through(quick_rainbow, automaton(90))

# twos_threes_fives in examples.py, one colour at a time, drifting so that it is never still.
twos = repeat(150, dot(red))
threes = repeat(100, dot(green))
fives = repeat(60, dot(blue))
build_up = left(cycle(14, still(twos), still(mix(twos, threes)), still(mix(twos, threes, fives))), speed=3)

programme = [
    barber_pole,
    curtains,
    quick_runner,
    left(still(shrinking), speed=15),
    left(quick_digits, speed=5),
    fast(2, quick_period),      # every light comes on at 30 seconds
    quick_crossing,
    quick_prism,                # white in the middle at 10 seconds
    build_up,
    quick_sierpinski,
    traffic,
]

demo = cycle(SECONDS_EACH, *programme)
demo_length = SECONDS_EACH * len(programme)
