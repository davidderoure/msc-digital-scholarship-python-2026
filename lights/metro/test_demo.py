"""Check that the show never stands still for long.  Usage: python lights/metro/test_demo.py"""
import os
import sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.dirname(here)]

from demo import SECONDS_EACH, demo, demo_length

LONGEST_PAUSE = 5      # seconds: the sieve stops for a moment at the end, so that people can see the primes

worst = 0
for number in range(demo_length // SECONDS_EACH):
    last, since, longest = None, 0, 0
    for tick in range(SECONDS_EACH * 20):
        row = demo(300, number * SECONDS_EACH + tick / 20)
        if row != last:
            last, since = row, tick
        longest = max(longest, (tick + 1 - since) / 20)
    print("pattern", number + 1, "- longest time without a change:", longest, "seconds")
    worst = max(worst, longest)

assert worst <= LONGEST_PAUSE, "Something stands still for too long."
print("All checks passed.")
