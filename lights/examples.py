"""Some programs in the lights language. Each one is a pattern: try show(barber_pole)."""
from lights import *

flag = beside(red, beside(white, blue))

stripes = repeat(10, beside(red, white))
barber_pole = left(stripes, speed=10)

runner = over(right(repeat(5, dot(white)), speed=20), rainbow)

def mirror(p):
    return beside(p, flip(p))

curtains = mirror(left(stripes, speed=10))

def shrink(p, depth):
    """Each copy of p is half the size of the one before."""
    if depth == 0:
        return p
    return beside(p, shrink(p, depth - 1))

shrinking = shrink(rainbow, 5)

# The last digits of the Fibonacci numbers. How far along do they start to repeat?
digits = paint(rainbow, fibonacci(10))
moving_digits = left(digits, speed=10)

# A copy of the digits slides past the original. When do they all agree?
find_the_period = agree(digits, left(digits))

# Red, green and blue light, crossing. Where they overlap, the light adds up.
crossing = mix(right(beside(red, clear), speed=30),
               beside(green, clear),
               left(beside(blue, clear), speed=30))

# A rainbow taken apart into its red, green and blue light, each moving at its own speed.
# When do the three meet? When is there a rainbow again?
prism = mix(right(through(red, rainbow), speed=15),
            right(through(green, rainbow), speed=5),
            left(through(blue, rainbow), speed=5))

# Every 2nd light has red, every 3rd green, every 5th blue. White means all three: when does that happen?
twos_threes_fives = mix(repeat(150, dot(red)), repeat(100, dot(green)), repeat(60, dot(blue)))

# Cellular automata. Try picture(sierpinski, seconds=30, steps=150).
sierpinski = through(rainbow, automaton(90))
chaos = through(red, automaton(30))
gliders = through(green, automaton(110, scatter(50)))
traffic = through(orange, automaton(184, scatter(55)))     # each car moves right if there is a space

party = cycle(5, barber_pole, curtains, runner, moving_digits)
