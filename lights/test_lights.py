"""Check the lights language against answers worked out by hand.  Usage: python lights/test_lights.py"""
from lights import *
from examples import mirror, shrink, digits, find_the_period, crossing, prism, party, sieve, SOFT_WHITE

R, W, B = (255, 0, 0), (255, 255, 255), (0, 0, 255)
count = sequence(lambda i: i)          # 0, 1, 2, 3...: easy to follow by eye

def same(p, q, sizes=(0, 1, 2, 7, 10, 300)):
    """Do two patterns agree, at several lengths and times?"""
    return all(p(n, t) == q(n, t) for n in sizes for t in (0, 0.5, 1, 3.2, 61))

# small cases, checked by hand
assert beside(red, blue)(4, 0) == [R, R, B, B]
assert beside(red, blue)(5, 0) == [R, R, B, B, B]
assert repeat(2, beside(red, white))(4, 0) == [R, W, R, W]
assert flip(count)(4, 0) == [3, 2, 1, 0]
assert dot(red)(3, 0) == [R, None, None]
assert over(dot(red), blue)(3, 0) == [R, B, B]
assert over(count, solid(9))(3, 0) == [0, 1, 2]        # the number 0 is not "unlit"
assert [left(count)(4, t) for t in (0, 1, 4)] == [[0, 1, 2, 3], [1, 2, 3, 0], [0, 1, 2, 3]]
assert right(count)(4, 1) == [3, 0, 1, 2]
assert left(count, speed=10)(4, 0.3) == [3, 0, 1, 2]
assert paint(beside(red, blue), fibonacci(2))(6, 0) == [R, B, B, R, B, B]
assert rainbow(3, 0) == [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
assert [cycle(5, count, left(count))(3, t) for t in (4, 5, 6, 10)] == [[0, 1, 2], [0, 1, 2], [1, 2, 0], [0, 1, 2]]
assert still(left(count))(3, 1) == [0, 1, 2]
assert fibonacci(10)(12, 0) == [0, 1, 1, 2, 3, 5, 8, 3, 1, 4, 5, 9]

# laws: different programs, same lights
p, q = left(count), right(rainbow, speed=3)
assert same(flip(flip(p)), p)
assert same(flip(left(count)), right(flip(count)))
assert same(repeat(2, p), beside(p, p))
assert same(fast(2, fast(3, p)), fast(6, p))
assert same(slow(2, fast(2, p)), p)
assert same(fast(5, left(count)), left(count, speed=5))
assert same(flip(beside(p, q)), beside(flip(q), flip(p)), sizes=(0, 2, 10, 300))   # even lengths only: why?
assert same(mirror(p), flip(mirror(p)), sizes=(0, 2, 10, 300))

# light: adding and filtering
assert same(mix(red, green), solid((255, 255, 0)))
assert same(mix(red, green, blue), white)
assert same(mix(q, clear), q)
assert same(mix(red, q), mix(q, red))
assert same(mix(red, mix(green, q)), mix(mix(red, green), q))
assert same(through(white, q), q)
assert same(through(red, blue), black)
assert same(mix(through(red, q), through(green, q), through(blue, q)), q)      # take light apart, put it back

# the prism on 300 LEDs: rainbow, white in the middle, rainbow back to front, rainbow half way round
def close(row1, row2):
    return all(abs(x - y) <= 5 for a, b in zip(row1, row2) for x, y in zip(a, b))

start = rainbow(300, 0)
assert prism(300, 0) == start == prism(300, 60)
assert prism(300, 10)[150] == (255, 255, 255) and prism(300, 10)[0] == (0, 0, 0)
assert all(max(c) - min(c) <= 5 for c in prism(300, 10))          # no colour anywhere, only white and grey
assert close(prism(300, 20), [start[-i % 300] for i in range(300)])
assert close(prism(300, 30), start[150:] + start[:150])

# cellular automata, checked by hand: 1 is a lit light
def cells(pattern, n, t):
    return "".join("0" if item is None else "1" for item in pattern(n, t))

one = automaton(90, speed=1)             # rule 90: on if exactly one neighbour was on
assert [cells(one, 9, t) for t in range(5)] == ["000010000", "000101000", "001000100", "010101010", "100000001"]
assert cells(one, 9, 1) == "000101000"                              # going back in time works too
assert [cells(automaton(30, speed=1), 9, t) for t in range(4)] == ["000010000", "000111000", "001100100", "011011110"]
cars = automaton(184, scatter(40), speed=1)                         # rule 184: cars are never lost
assert len({cells(cars, 300, t).count("1") for t in range(100)}) == 1
assert cells(automaton(170, scatter(50), speed=1), 50, 7) == cells(left(scatter(50)), 50, 7)     # rule 170 is just left
assert cells(automaton(240, scatter(50), speed=1), 50, 7) == cells(right(scatter(50)), 50, 7)    # and 240 is right

# the sieve leaves exactly the primes, found here in a different way
primes = [k for k in range(2, 301) if all(k % d != 0 for d in range(2, k))]
assert len(primes) == 62
assert [i + 1 for i, item in enumerate(sieve(300, 39)) if item is not None] == primes
assert [i + 1 for i, item in enumerate(sieve(300, 4.4)[:9]) if item == SOFT_WHITE] == [2, 3, 5, 7, 9]    # after the 2s

# every word gives back exactly n items, even on tiny strips
for pattern in (dot(red), shrink(rainbow, 5), repeat(7, p), sieve, digits, find_the_period, crossing, prism, party, still(q), one, cars, scatter()):
    for n in (0, 1, 2, 5, 299, 300):
        assert len(pattern(n, 2.5)) == n

# Pisano periods: on 300 LEDs the sliding copy matches completely after one period, and not before
def first_full_match(m):
    numbers = fibonacci(m)
    for t in range(1, 301):
        if None not in agree(numbers, left(numbers))(300, t):
            return t

assert [first_full_match(m) for m in (2, 5, 8, 10)] == [3, 20, 12, 60]
assert first_full_match(7) == 300                       # its period, 16, does not divide 300
assert repeat(5, fibonacci(10))(300, 0) == fibonacci(10)(300, 0)

# numbers must be painted before they are shown
try:
    colours(count, 3, 0)
    raise SystemExit("colours should refuse plain numbers")
except TypeError:
    pass

print("All checks passed.")
