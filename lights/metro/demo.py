"""A light show that explains itself, for leaving running: eleven patterns, 40 seconds each, then round again.

The board prints the name of each one, and something to say about it. There is more in DEMO.md.
"""
from lights import *
from examples import barber_pole, curtains, shrinking, digits, sieve, traffic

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

# Each part of the show: its pattern, its name and program, something to say, and any
# moments to announce, as (seconds from the start of this part, what to say).
programme = [
    (barber_pole, "BARBER'S POLE    left(repeat(10, beside(red, white)))",
     "Read it from the inside out: red beside white, ten times, moving left.", []),
    (curtains, "CURTAINS    mirror(left(stripes))",
     "mirror isn't built in. We made it: a pattern, beside itself flipped.", []),
    (quick_runner, "RUNNERS    over(right(repeat(5, dot(white))), rainbow)",
     "Two layers. The dots know nothing about the rainbow.", []),
    (left(still(shrinking), speed=15), "SHRINKING RAINBOWS    left(shrink(rainbow, 5))",
     "A pattern defined by itself: a rainbow, beside a smaller version of the same.", []),
    (left(quick_digits, speed=5), "FIBONACCI DIGITS    left(paint(rainbow, fibonacci(10)))",
     "The last digits of the Fibonacci numbers. Random? No: it repeats. Where?", []),
    (fast(2, quick_period), "FINDING THE PERIOD    agree(digits, left(digits))",
     "The digits slide past a copy of themselves. A light means the two match.",
     [(25, "Watch: in 5 seconds they ALL match, because the digits repeat every 60.")]),
    (quick_crossing, "CROSSING    mix(right(red...), green..., left(blue...))",
     "Only red, green and blue light. Every other colour is light adding up.", []),
    (quick_prism, "PRISM    mix(right(through(red, rainbow)), ...)",
     "The red, green and blue in a rainbow, each moving at its own speed.",
     [(6, "Watch the middle: when all three meet, they make WHITE."),
      (18, "And now the rainbow comes back, but back to front.")]),
    (sieve, "THE SIEVE OF ERATOSTHENES    sieve",
     "Each light is a number: 1, 2, 3... Blue: the multiples of 2.",
     [(4.5, "Red: the multiples of 3."),
      (9, "Green: the multiples of 5."),
      (13.5, "Yellow: the multiples of 7."),
      (18, "Then 11, 13 and 17. Why stop there? Because 19 x 19 is more than 300."),
      (31.5, "Now turn off everything we coloured in. What is left? The 62 PRIMES.")]),
    (quick_sierpinski, "SIERPINSKI'S TRIANGLE    through(rainbow, automaton(90))",
     "A light comes on if exactly one of its neighbours was on a moment ago.",
     [(10, "Watch: in 3 seconds all but two lights go out."),
      (22, "And again in about 4 seconds. On paper, line by line, it draws a triangle.")]),
    (traffic, "TRAFFIC    through(orange, automaton(184, scatter(55)))",
     "Each light is a car. It moves right if there is a space. The JAMS move left.", []),
]

demo = cycle(SECONDS_EACH, *[part[0] for part in programme])
demo_length = SECONDS_EACH * len(programme)

# Everything to print during the show, as (seconds from the start of the show, text)
cues = []
for i in range(len(programme)):
    pattern, name, say, moments = programme[i]
    cues.append((i * SECONDS_EACH, "\n" + str(i + 1) + ". " + name + "\n   " + say))
    for seconds, text in moments:
        cues.append((i * SECONDS_EACH + seconds, "   " + text))
