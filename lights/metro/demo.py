"""A light show that explains itself, for leaving running: eleven patterns, 40 seconds each, then round again.

DEMO.md has something to say about each one.
"""
from lights import *
from examples import barber_pole, curtains, runner, shrinking, digits, find_the_period, crossing, \
    twos_threes_fives, sierpinski, traffic

SECONDS_EACH = 40

# The same lights as prism in examples.py. still works out the parts that never change
# once only, so that a small board can keep up.
quick_prism = mix(right(still(through(red, rainbow)), speed=15),
                  right(still(through(green, rainbow)), speed=5),
                  left(still(through(blue, rainbow)), speed=5))

programme = [
    barber_pole,
    curtains,
    runner,
    left(still(shrinking), speed=15),
    left(still(digits), speed=5),
    fast(2, find_the_period),           # every light comes on at 30 seconds
    crossing,
    quick_prism,                        # white in the middle at 10 seconds
    still(twos_threes_fives),
    sierpinski,
    traffic,
]

demo = cycle(SECONDS_EACH, *programme)
demo_length = SECONDS_EACH * len(programme)
