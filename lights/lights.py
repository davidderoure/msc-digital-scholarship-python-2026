"""A little language for LED strips.

A pattern is a function. Give it a number of LEDs, n, and a time in seconds, t,
and it gives back a list of n items, one for each LED. An item is one of:

    (red, green, blue)   a colour, each part from 0 to 255
    None                 unlit, and see-through when another pattern is underneath
    a number             not a colour yet: use paint to turn numbers into colours

Every word of the language takes patterns and gives back a new pattern, so any
result can be used to build something bigger. The idea comes from Peter Henderson's
"Functional Geometry" (1982) and the picture language in "Structure and
Interpretation of Computer Programs" by Abelson and Sussman.

This file runs unchanged in ordinary Python (such as Colab) and in CircuitPython.
"""

# ---------------------------------------------------------------- make a pattern

def solid(colour):
    """Every LED the same colour."""
    def pattern(n, t):
        return [colour for i in range(n)]
    return pattern

red    = solid((255, 0, 0))
orange = solid((255, 100, 0))
yellow = solid((255, 200, 0))
green  = solid((0, 255, 0))
blue   = solid((0, 0, 255))
purple = solid((150, 0, 255))
white  = solid((255, 255, 255))
black  = solid((0, 0, 0))          # dark, and hides what is underneath
clear  = solid(None)               # dark, and lets what is underneath show through

def hue(h):
    """A colour from the rainbow. h goes from 0 (red) through green and blue to 1 (red again)."""
    part = (h % 1) * 6
    up = int(255 * (part % 1))
    down = 255 - up
    if part < 1:
        return (255, up, 0)
    if part < 2:
        return (down, 255, 0)
    if part < 3:
        return (0, 255, up)
    if part < 4:
        return (0, down, 255)
    if part < 5:
        return (up, 0, 255)
    return (255, 0, down)

def rainbow(n, t):
    """The whole rainbow, stretched to fit."""
    return [hue(i / n) for i in range(n)]

def dot(p):
    """Only the first LED of p."""
    def pattern(n, t):
        return p(n, t)[:1] + [None] * (n - 1)
    return pattern

def sequence(f):
    """Numbers: f(0), f(1), f(2)... along the strip."""
    def pattern(n, t):
        return [f(i) for i in range(n)]
    return pattern

def fibonacci(m):
    """Numbers: the Fibonacci sequence, keeping only the remainder when divided by m."""
    def pattern(n, t):
        row = [0, 1 % m]
        while len(row) < n:
            row.append((row[-2] + row[-1]) % m)
        return row[:n]
    return pattern

def scatter(percent=50, seed=1):
    """White lights scattered about, on this percentage of the strip. They look random, but the same
    seed always gives the same lights: a pattern must give the same answer every time it is asked."""
    def pattern(n, t):
        row = []
        value = seed
        for i in range(n):
            value = (value * 75 + 74) % 65537      # the random numbers of the Sinclair ZX81
            row.append((255, 255, 255) if value % 100 < percent else None)
        return row
    return pattern

def automaton(rule, start=None, speed=5):
    """A one-dimensional cellular automaton. Whether each light is on depends on itself and its two
    neighbours a moment earlier. rule is Wolfram's number for the rule, from 0 to 255.

    start  a pattern: its lit LEDs are the ones that begin alive. Leave it out for a single light in the middle.
    speed  generations per second
    The lights are white. To colour them, look through(red, automaton(90)).
    """
    first = start or beside(clear, dot(white))
    remembered = {}                      # the latest generation for each n, so as not to begin again every time
    def pattern(n, t):
        wanted = _whole(speed * t)
        generation, cells = remembered.get(n, (0, None))
        if cells is None or generation > wanted:
            generation = 0
            cells = [0 if item in (None, 0, (0, 0, 0)) else 1 for item in first(n, 0)]
        while generation < wanted and n > 0:
            following = []
            a, b = cells[-1], cells[0]
            for c in cells[1:] + cells[:1]:              # a, b, c: the left neighbour, itself, the right
                following.append((rule >> (4 * a + 2 * b + c)) & 1)
                a, b = b, c
            cells = following
            generation += 1
        remembered[n] = (generation, cells)
        return [_WHITE if cell else None for cell in cells]
    return pattern

def paint(palette, numbers, size=None):
    """Turn numbers into colours. The palette is itself a pattern: number 0 gets its first colour, and so on.

    size is how many colours to take from the palette. Leave it out to use just enough.
    """
    def pattern(n, t):
        row = numbers(n, t)
        count = size or max([v for v in row if v is not None] + [0]) + 1
        colours = palette(count, t)
        return [None if v is None else colours[v % count] for v in row]
    return pattern

# -------------------------------------------------------------- combine patterns

def beside(p, q):
    """p in the first half and q in the second half."""
    def pattern(n, t):
        half = n // 2
        return p(half, t) + q(n - half, t)
    return pattern

def repeat(times, p):
    """Several copies of p, side by side, each squeezed to fit."""
    def pattern(n, t):
        row = []
        for i in range(times):
            start = i * n // times
            stop = (i + 1) * n // times
            row = row + p(stop - start, t)
        return row
    return pattern

def flip(p):
    """p back to front."""
    def pattern(n, t):
        return list(reversed(p(n, t)))
    return pattern

def over(p, q):
    """p on top of q, which shows wherever p is unlit."""
    def pattern(n, t):
        return [b if a is None else a for a, b in zip(p(n, t), q(n, t))]
    return pattern

def agree(p, q):
    """Light only the LEDs where p and q are the same."""
    def pattern(n, t):
        return [a if a == b else None for a, b in zip(p(n, t), q(n, t))]
    return pattern

def mix(*patterns):
    """Add the light of several patterns together, so red and green make yellow."""
    def pattern(n, t):
        row = patterns[0](n, t)
        for p in patterns[1:]:
            row = list(map(_add, row, p(n, t)))
        return row
    return pattern

# The shortcuts in _add and _filter are for speed. On a small board, making a new colour takes
# far longer than checking whether one we already have will do.
_BLACK = (0, 0, 0)
_WHITE = (255, 255, 255)

_last = [None, None, None]               # the last two colours added, and their sum: often wanted again

def _add(a, b):
    if a is None:
        return b
    if b is None or b == _BLACK or a == _WHITE:
        return a
    if a == _BLACK or b == _WHITE:
        return b
    if a == _last[0] and b == _last[1]:
        return _last[2]
    r1, g1, b1 = a
    r2, g2, b2 = b
    r1 += r2
    g1 += g2
    b1 += b2
    total = (r1 if r1 < 255 else 255, g1 if g1 < 255 else 255, b1 if b1 < 255 else 255)
    _last[0] = a
    _last[1] = b
    _last[2] = total
    return total

def through(glass, p):
    """p seen through coloured glass: only light that is in both gets through."""
    def pattern(n, t):
        return list(map(_filter, glass(n, t), p(n, t)))
    return pattern

def _filter(a, b):
    if a is None or b is None:
        return None
    if a == _WHITE or b == _BLACK:
        return b
    if b == _WHITE or a == _BLACK:
        return a
    r1, g1, b1 = a
    r2, g2, b2 = b
    return (r1 if r1 < r2 else r2, g1 if g1 < g2 else g2, b1 if b1 < b2 else b2)

# ------------------------------------------------------------- movement and time

def _whole(x):
    # x without its fraction. The tiny addition stops rounding errors turning 3 into 2.9999999.
    return int((x + 0.0001) // 1)

def _distance(speed, t, n):
    # Whole LEDs moved after t seconds, going round and round a strip of n.
    if n == 0:
        return 0
    return _whole(speed * t) % n

def left(p, speed=1):
    """Move p to the left, at speed LEDs per second. What falls off one end comes back at the other."""
    def pattern(n, t):
        row = p(n, t)
        k = _distance(speed, t, n)
        return row[k:] + row[:k]
    return pattern

def right(p, speed=1):
    """Move p to the right, at speed LEDs per second."""
    def pattern(n, t):
        row = p(n, t)
        k = n - _distance(speed, t, n)
        return row[k:] + row[:k]
    return pattern

def fast(times, p):
    """Everything in p happens this many times faster."""
    def pattern(n, t):
        return p(n, t * times)
    return pattern

def slow(times, p):
    """Everything in p happens this many times slower."""
    def pattern(n, t):
        return p(n, t / times)
    return pattern

def cycle(seconds, *patterns):
    """Each pattern in turn, for this many seconds each, for ever. Each one starts afresh, at time 0."""
    def pattern(n, t):
        turn = int(t // seconds) % len(patterns)
        return patterns[turn](n, t % seconds)
    return pattern

def still(p):
    """p stopped at time 0. It is worked out once and remembered, which saves a slow board repeating the sums."""
    remembered = {}
    def pattern(n, t):
        if n not in remembered:
            same = {}                    # keep one copy of each colour, to save memory
            remembered[n] = [same.setdefault(item, item) for item in p(n, 0)]
        return remembered[n]
    return pattern

# ------------------------------------------------------------ run (used by show)

def colours(p, n, t):
    """The n colours to send to the strip at time t. Unlit LEDs become (0, 0, 0)."""
    row = p(n, t)
    for item in row:
        if isinstance(item, (int, float)):
            raise TypeError("This pattern makes numbers, not colours. Try paint(rainbow, your_pattern).")
    return [(0, 0, 0) if item is None else item for item in row]
