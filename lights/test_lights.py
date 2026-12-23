"""Check the lights language against answers worked out by hand.  Usage: python lights/test_lights.py"""
from lights import *
from examples import mirror, shrink, digits, find_the_period, party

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

# every word gives back exactly n items, even on tiny strips
for pattern in (dot(red), shrink(rainbow, 5), repeat(7, p), digits, find_the_period, party, still(q)):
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
