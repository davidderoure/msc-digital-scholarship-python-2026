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

party = cycle(5, barber_pole, curtains, runner, moving_digits)
