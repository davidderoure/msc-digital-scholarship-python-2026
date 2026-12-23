"""Build notebooks/07_lights.ipynb (MSc Digital Scholarship 2026).

Usage:  python tools/build_07_lights.py [output.ipynb]
Needs:  pip install nbformat
"""
import sys
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# A language for lights
*MSc Digital Scholarship 2026*

In this notebook we make patterns for a strip of 300 coloured lights (LEDs). You'll see them on the screen here, and the same programs can run on a real strip in the classroom.

The lights are fun, but they are not the main point. The main point is one of the big ideas of computing: **when a problem is awkward to describe, invent a language in which it is easy to describe.**
We'll use a small language made for lights, and at the end you'll see how such a language works, and add a word to one yourself.

**What you'll do:**
1. Light up a list, using a list comprehension.
2. Meet something new: **functions that make functions**.
3. Combine patterns, and make them move.
4. Use the lights to find a hidden rhythm in the Fibonacci numbers, and to find the primes.
5. Mix red, green and blue light.
6. Compare two ways of programming: **imperative** and **declarative**.
7. Build a tiny language of your own.

As before: **Shift + Enter** runs a cell, run from the top, and **predict before you run**. You are not expected to follow every line of the code in the later sections. Look for the idea.

> **A note on flashing.** Some patterns move or change quickly. If flashing lights affect you, press **Pause** under the strip and move the slider by hand, and keep `speed` low.
""")

md(r"""
## 1. Setup

This downloads three small files of Python from the course's GitHub pages: the language (`lights.py`), some example programs (`examples.py`) and the simulator that draws the strip (`simulator.py`).
""")

code(r"""
import urllib.request, urllib.error

COURSE = "https://raw.githubusercontent.com/davidderoure/msc-digital-scholarship-python-2026/"
for name in ["lights.py", "examples.py", "simulator.py"]:
    try:
        urllib.request.urlretrieve(COURSE + "main/lights/" + name, name)
    except urllib.error.HTTPError:                # not in the main version yet: use the draft
        urllib.request.urlretrieve(COURSE + "lights/lights/" + name, name)

from lights import *
from examples import *
from simulator import show, picture
print("Ready.")
""")

md(r"""
## 2. A strip of lights is a list

Each LED is really three tiny lights: **red, green and blue**. We say how bright each one is with a number from 0 to 255, in the order `(red, green, blue)`.
So `(255, 0, 0)` is red, and `(0, 0, 0)` is dark.

A strip of lights is then just a **list of colours**. And you know a compact way to make a list: a **list comprehension**.

> **Predict first:** what will this look like, with `n` = 30 lights? What do the first and last lights look like?
""")

code(r"""
n = 30
[(255 - i * 8, 0, i * 8) for i in range(n)]
""")

md(r"""
To see it as light, we put it in a function. Our simulator, `show`, wants a function that takes two things:
- `n`, the number of lights on the strip;
- `t`, the time in seconds since we started.

It must give back a list of `n` colours. **That's all a pattern is.** (We're not using `t` yet.)
""")

code(r"""
def red_to_blue(n, t):
    return [(255 - i * 8, 0, i * 8) for i in range(n)]

show(red_to_blue, leds=30)
""")

md(r"""
Now one with a test in it. `i % 3` is the **remainder** when `i` is divided by 3, so it goes 0, 1, 2, 0, 1, 2…

> **Predict first:** which lights will be lit?
""")

code(r"""
def every_third(n, t):
    return [(255, 200, 0) if i % 3 == 0 else (0, 0, 0) for i in range(n)]

show(every_third, leds=30)
""")

md(r"""
And here is one that uses the time. The simulator calls the function again and again, 30 times a second, with a slightly later `t` each time.
""")

code(r"""
def runaway(n, t):
    return [(255, 255, 255) if i == int(t * 5) else (0, 0, 60) for i in range(n)]

show(runaway, leds=30, seconds=8)
""")

md(r"""
> **Look closely.**
> - What does the `5` do? Change it and see.
> - Why does the white light disappear after about 6 seconds? How far has it gone by then?
> - There is no instruction here that says "move". What does the code say instead?

**Try it:** change one of the three functions above, or write your own below. Any rule that turns a position `i` into a colour will do.
""")

code(r"""

""")

md(r"""
> **Critical check.** Run `show(red_to_blue, leds=60)`, and read the last line of the error message. Which light is the first to go wrong, and why that one?
> Our function quietly assumed there were about 30 lights. Hidden assumptions like that are everywhere in code, including code an AI writes for you.
""")

md(r"""
## 3. Functions that make functions

Writing a comprehension for every pattern soon gets tiring. Suppose we want a strip that is all red, and another that is all blue. We could write two functions. Or we could write **one function that makes them for us**.

You have written functions that return a number, a string or a list. This one **returns a function**:
""")

code(r"""
def all_one_colour(colour):
    def pattern(n, t):
        return [colour for i in range(n)]
    return pattern
""")

md(r"""
Read it slowly:
- The inner `def` makes a pattern: a function of `n` and `t`, like the ones in Section 2.
- The last line, `return pattern`, gives that **function** back. There are no brackets after `pattern`, so we are not calling it; we are handing it over.

> **Predict first:** what does each of these lines give: a colour, a list or a function?
""")

code(r"""
pink = all_one_colour((255, 60, 120))

print(pink)
print(pink(4, 0))
""")

code(r"""
show(pink, leds=30)
""")

md(r"""
`all_one_colour` is a kind of factory: give it a colour, and it makes you a pattern. In our language it's called `solid`, and these have been made with it already:
`red`, `orange`, `yellow`, `green`, `blue`, `purple`, `white` and `black`. There is also `clear` (unlit and see-through) and `rainbow`.
""")

code(r"""
print(red(3, 0))
show(rainbow)
""")

md(r"""
## 4. Combining patterns

Now for the step that makes it a *language*. These functions take **patterns** and give back **a new pattern**:

| Word | What it means |
|---|---|
| `beside(p, q)` | `p` in the first half, `q` in the second half |
| `repeat(5, p)` | five copies of `p` side by side, each squeezed to fit |
| `flip(p)` | `p` back to front |
| `over(p, q)` | `p` on top of `q`, which shows through wherever `p` is unlit |
| `dot(p)` | just the first light of `p` |
""")

code(r"""
show(beside(red, blue))
""")

md(r"""
Because the result is a pattern too, it can go inside another one, as deep as you like.

> **Predict first:** draw what you expect on paper before running each cell. How much of the strip will be white?
""")

code(r"""
show(beside(red, beside(white, blue)))
""")

code(r"""
show(repeat(10, beside(red, white)))
""")

code(r"""
show(repeat(3, beside(rainbow, flip(rainbow))))
""")

md(r"""
### We can add words of our own

If you find yourself writing the same combination often, give it a name. It becomes a word in the language, as good as any of the others:
""")

code(r"""
def mirror(p):
    return beside(p, flip(p))

show(mirror(repeat(3, beside(purple, orange))))
""")

md(r"""
### Look inside

What does the code for `beside` look like? You know everything in it:
""")

code(r"""
import inspect
print(inspect.getsource(beside))
""")

md(r"""
It asks `p` for half a strip and `q` for the other half, and joins the two lists with `+`. That's all.

> **Try it:** look inside `flip`, `over` and `repeat` in the same way. Which list tools do they use?
>
> **Critical check.** Some laws of this little language seem obvious: flipping twice should change nothing. We can test that, as we tested our sentence counter, on a case small enough to check by hand:
""")

code(r"""
print(beside(red, blue)(4, 0))
print(flip(flip(beside(red, blue)))(4, 0))
""")

md(r"""
> Now predict: is `flip(beside(red, blue))` always the same as `beside(blue, red)`? Test it with 4 lights, then with 5. What happens to the odd one, and who decided that?
""")

code(r"""

""")

md(r"""
## 5. Movement

`left` and `right` move a pattern along. The `speed` is in lights per second. What falls off one end comes back at the other.
""")

code(r"""
barber_pole = left(repeat(10, beside(red, white)), speed=10)
show(barber_pole)
""")

md(r"""
> **Predict first:** these two use the same words in a different order. What will be different?
""")

code(r"""
show(beside(left(rainbow, speed=30), right(rainbow, speed=30)))
""")

code(r"""
show(left(beside(rainbow, rainbow), speed=30))
""")

md(r"""
> In the first, there are two halves, each with its own movement. In the second, there is one strip, moving as a whole. The brackets tell you which.

A few more words for time:

| Word | What it means |
|---|---|
| `fast(2, p)` | everything in `p` happens twice as fast |
| `slow(2, p)` | everything in `p` happens at half the speed |
| `cycle(5, p, q, r)` | five seconds of each, in turn, for ever |
""")

code(r"""
runner = over(right(repeat(5, dot(white)), speed=20), rainbow)

show(cycle(4, runner, slow(4, runner), mirror(barber_pole)), seconds=12)
""")

md(r"""
### A whole performance in one picture

A pattern depends on **where** and **when**, so we can draw both at once: position across the page, time down it. Each line of the picture is the strip at one moment.

> **Predict first:** what will something that moves steadily to the left look like?
""")

code(r"""
picture(barber_pole, seconds=30)
""")

md(r"""
> **Critical check.** This is a visualisation, so ask the usual questions.
> - What do the sloping lines mean? What would a steeper slope mean?
> - What would a pattern that doesn't move look like? Try `picture(rainbow)`.
> - What can you see here that you can't see in the animation, and what is lost?
""")

md(r"""
## 6. Lights as an instrument: patterns in numbers

### A rhythm in the Fibonacci numbers

The **Fibonacci numbers** begin 0, 1, and after that each is the sum of the two before: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34…

They grow quickly, so let's keep only the **last digit** of each: 0, 1, 1, 2, 3, 5, 8, 3, 1, 4… That's the remainder after dividing by 10. The word `fibonacci(10)` makes a pattern of these:
""")

code(r"""
print(fibonacci(10)(20, 0))
""")

md(r"""
> Check a few by hand. After 8 and 13 should come 21. Is the last digit right?

These are numbers, not colours, so `show` would refuse them. `paint` turns numbers into colours, taking them from any pattern you choose as a **palette**. With the rainbow, 0 is red, 1 is orange, and so on.
""")

code(r"""
digits = paint(rainbow, fibonacci(10))
show(digits)
""")

md(r"""
It looks random. But look at it for a while: **does it ever repeat?** Try to find where, by eye, before going on.

It's easier if we cut the strip into rows and lay them under one another. If the rows are just the right length, the repeats line up. Move the slider to change the length of a row, and run the cell again each time.
""")

code(r"""
ROW_LENGTH = 50  # @param {type:"slider", min:40, max:75, step:5}

show(digits, leds=ROW_LENGTH * 4, rows=4)
""")

md(r"""
<details><summary><b>Show the answer</b> (try first!)</summary>

With rows of **60** the colours form perfect columns. The last digits of the Fibonacci numbers repeat every 60 numbers, for ever.
This is called the **Pisano period** of 10, after Leonardo of Pisa, better known as Fibonacci.
</details>

### Letting the strip find it

In the carol notebook we found repeats by sliding a tune along itself. We can do the same with light. `agree(p, q)` lights only the places where two patterns are the **same**.
So here a moving copy of the digits slides past one that stays still, one step a second:
""")

code(r"""
find_the_period = agree(digits, left(digits, speed=1))
show(find_the_period, seconds=65, rows=5)
""")

md(r"""
Drag the slider along slowly. Most of the time only a few lights agree by chance. When do they **all** come on?

Here is the same thing as one picture:
""")

code(r"""
picture(find_the_period, seconds=150)
""")

md(r"""
### Other rhythms

Instead of the last digit, we can keep the remainder after dividing by any number. Each has its own period.
""")

code(r"""
DIVIDE_BY = 8  # @param {type:"slider", min:2, max:12, step:1}

numbers = paint(rainbow, fibonacci(DIVIDE_BY))
show(numbers)
picture(agree(numbers, left(numbers)), seconds=100)
""")

md(r"""
> **Try it:** fill in this table. The first bright line after time 0 gives you the period.
>
> | Divide by | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
> |---|---|---|---|---|---|---|---|---|---|
> | Period | | | | | | | | | 60 |
>
> **Critical check.** For 3, 6, 7 and 9 there are bright lines, but they don't go all the way across. Look at the right-hand end. Is there no period, or is it something about our strip?
> (Hint: the period of 7 is 16. How many 16s are there in 300? What happens at the ends when the copy wraps round?)
> Is what we see a fact about the numbers, or about the instrument we are looking through?

**Any** sequence of numbers can be lit up this way. `sequence(f)` uses your own function `f`, which is given each position in turn. Here are the last digits of the square numbers:
""")

code(r"""
def last_digit_of_square(i):
    return (i * i) % 10

show(paint(rainbow, sequence(last_digit_of_square)), leds=60)
""")

md(r"""
> Can you see both a repeat and a symmetry? Try cubes, `i * i * i`. Or try the lengths of the words in a text: how would you write the function for that?
""")

md(r"""
### Every light is a number: finding the primes

Now let each light **stand for a number**: the first is 1, the next is 2, and so on. A **prime** is a number, bigger than 1, that can't be divided by anything except 1 and itself: 2, 3, 5, 7, 11…

Here is a function that makes a pattern, as in Section 3. It lights up the multiples of a number, but not the number itself:
""")

code(r"""
def multiples(prime, colour):
    def pattern(n, t):
        return [colour if (i + 1) % prime == 0 and i + 1 > prime else None for i in range(n)]
    return pattern

show(multiples(2, (0, 0, 255)), leds=30)
""")

md(r"""
> **Look closely.** Why `i + 1`, and not `i`? Where does Python start counting, and where do we?

Now lay the multiples of 2, 3 and 5 on top of a white strip.

> **Predict first:** a number that has a divisor will be covered up by a colour. So which lights will still be **white**? Write down the numbers you expect.
""")

code(r"""
twos   = multiples(2, (0, 0, 255))      # blue
threes = multiples(3, (255, 0, 0))      # red
fives  = multiples(5, (0, 255, 0))      # green

show(over(fives, over(threes, over(twos, white))), leds=30)
""")

md(r"""
> **Critical check.**
> - Count along the strip. Are all the white lights primes? One of them isn't. Which, and why not?
> - Now change 30 to 60. Another white light is not a prime. Which number is it, and what do we need to add?
> - Which number is the first to go wrong if we leave out 7? And if we include 7 but leave out 11?
>
> <details><summary><b>Show the answers</b> (try first!)</summary>
>
> The first light, 1, is white, but by definition 1 is not a prime. With 60 lights, **49** is wrong, because 49 = 7 × 7: we need the multiples of 7 too.
> With 7 included, the first mistake is 11 × 11 = **121**. In general, the first mistake is the square of the first prime we left out.
> </details>

This method is called the **Sieve of Eratosthenes**, after a Greek scholar who lived more than two thousand years ago, and was also head of the library at Alexandria.
Here it is on the whole strip, one prime after another, up to 17. Each wave colours in the multiples of the next prime. At the end, everything that was coloured in is turned off.
""")

code(r"""
show(sieve, seconds=40, rows=10)
""")

md(r"""
> **Look closely.**
> - There are 30 lights in each row. Why do the colours line up in columns? What happens if you cut the strip into 12 rows of 25 instead?
> - When only the primes are left, look at the columns. Which columns have primes in them, and which have none? Can you say why?
> - Why can we stop at 17, when the strip goes up to 300? (Look back at your last answer above.)
""")

code(r"""
picture(sieve, seconds=40, steps=400)
""")

md(r"""
> **Critical check.** How would you check that the lights left on really are the primes, all of them, and nothing else? You could look up a list, or ask an AI for one. How would you check *that*?
> There should be 62 primes up to 300. Does a correct count prove that the list is right?
""")

md(r"""
## 7. Mixing light

So far, one pattern on top of another **hides** it. But light doesn't behave like that: shine a red lamp and a green lamp on the same wall, and the light **adds up**. The word for that is `mix`.

> **Predict first:** what is red light plus green light? It isn't the brown you get from paint.
""")

code(r"""
print(mix(red, green)(1, 0))
show(beside(over(red, green), mix(red, green)))
""")

md(r"""
Now half a strip each of red, green and blue. The green stays still, and the other two slide across it in opposite directions.

> **Predict first:** each light is either on or off, so there are 2 × 2 × 2 = 8 possible combinations. Which colours do you expect to see?
""")

code(r"""
crossing = mix(right(beside(red, clear), speed=30),
               beside(green, clear),
               left(beside(blue, clear), speed=30))
show(crossing)
""")

code(r"""
picture(crossing, seconds=10)
""")

md(r"""
> Find all eight in the picture. Which two are easy to forget to count?

### Taking light apart

`through(red, p)` looks at a pattern through red glass: only the red light gets through.
""")

code(r"""
show(rainbow)
show(through(red, rainbow))
show(through(green, rainbow))
show(through(blue, rainbow))
""")

md(r"""
So a rainbow is three patches of light, red, green and blue, with their edges overlapping. Where red overlaps green, we see yellow. Mix the three again and we get the rainbow back.

But what if each patch **moves at its own speed** first? This program says exactly that, and nothing else:
""")

code(r"""
prism = mix(right(through(red, rainbow), speed=15),
            right(through(green, rainbow), speed=5),
            left(through(blue, rainbow), speed=5))
""")

md(r"""
> **Predict first:** the red patch starts at light 0, green at 100 and blue at 200. Where is each of them after 10 seconds? What will you see there?
""")

code(r"""
show(prism, seconds=30)
""")

code(r"""
picture(prism, seconds=60)
""")

md(r"""
At 10 seconds all three arrive at light 150, and red + green + blue makes **white**. Nothing in the program mentions white.
In the 1660s Isaac Newton used a prism to split white light into a spectrum, and then brought the colours together again to make white. This is the second half of his experiment.

> **Critical check.**
> - What is special about 20 seconds? And about 60? (Compare them with the start.)
> - Look at the first line of the picture. There seem to be bright **bands** at yellow, cyan and magenta, but the numbers change perfectly smoothly. So where do the bands come from?
>   Rainbow colours are popular in charts and maps. Why might they mislead a reader?
> - `over` hides what is underneath, and `mix` adds to it. When two marks overlap in a chart, which should happen? What did our scatter plots do?
""")

md(r"""
## 8. Two ways to say it: imperative and declarative

Here are two programs for the same moving stripes. The first gives **instructions, step by step**: start with this list, then keep changing it.
""")

code(r"""
strip = ["R", "R", "W", "W", "R", "R", "W", "W"]
for step in range(5):
    print(" ".join(strip))
    strip = strip[1:] + strip[:1]        # take the first one off, and put it on the end
""")

md(r"""
The second **describes the result**:

```python
left(repeat(2, beside(red, white)))
```

- The first style is called **imperative**: a list of commands ("do this, then do that"). To know what the strip looks like at step 100, you follow all the steps.
- The second is **declarative**: it says what we want, and leaves the *how* to someone else. To know what it looks like at 100 seconds, just ask: `pattern(8, 100)`.

> **Discussion.**
> - You want the left half to move left while the right half moves right, twice as fast. How would you do that in each style?
> - A recipe, a musical score, a map, a knitting pattern, a stage direction: which are imperative, and which declarative? Are any of them both?
> - You have already met declarative languages. A **regular expression** describes the text you want, not how to search for it. **HTML** describes a page, and a database query describes the records you want. What does each leave out?
> - What is hard to say in our lights language? (Think of a flickering candle, a light that reacts to a sound, or lights that react to **each other**: the optional section below tries that one.)
""")

md(r"""
### Optional: lights with a memory

Here is something that is awkward to say in our language. Suppose each light decides whether to be on by looking at its two **neighbours, a moment ago**.
Now the present depends on the past, and to know the 100th moment you need the 99th. That sounds like a job for the imperative style: start with a list, and keep changing it.

This is called a **cellular automaton**. Here is a famous one. The rule: *a light is on if exactly one of its neighbours was on.* We use 1 for on and 0 for off.
""")

code(r"""
def next_row(row):
    n = len(row)
    return [1 if row[i - 1] != row[(i + 1) % n] else 0 for i in range(n)]

row = [0] * 15 + [1] + [0] * 15                      # one light on, in the middle
for step in range(16):
    print("".join("#" if cell == 1 else "." for cell in row))
    row = next_row(row)
""")

md(r"""
> **Look closely.**
> - Check the first three lines by hand, using the rule.
> - When `i` is 0, `row[i - 1]` is `row[-1]`: the **last** light. In our concordance, a negative number in the square brackets was a bug. Is it one here?

In the language, this is `automaton(90)` (we'll come to the number in a moment). It gives white lights, so we look at it through coloured glass:
""")

code(r"""
sierpinski = through(rainbow, automaton(90))
show(sierpinski, seconds=30)
picture(sierpinski, seconds=30, steps=150)
""")

md(r"""
On the strip you only ever see the present, and it's hard to make sense of. The picture shows the whole history at once: **Sierpinski's triangle**, a shape made of smaller copies of itself. Nobody told the lights to draw it.

> So is `automaton(90)` declarative? We only say *which rule*, and we can ask for any moment we like. But inside, it has to start at the beginning and work forwards, one step at a time.
> It's imperative on the inside and declarative on the outside. Many useful tools are like that.

### 256 worlds

A light and its two neighbours can be on or off in 8 ways, and a rule must say what happens next for each one. Here is the rule we have been using:

| Left, itself, right | 111 | 110 | 101 | 100 | 011 | 010 | 001 | 000 |
|---|---|---|---|---|---|---|---|---|
| Next | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 |

Read the bottom line as a number in binary, 01011010, and you get 90. So every rule has a number from 0 to 255, a scheme introduced by Stephen Wolfram in the 1980s.

> **Try it:** explore. Some to look for: **30** (so irregular that it has been used to make random numbers), **110** (it has been proved that this rule can carry out *any* computation) and **184** (try it with scattered lights: each one is a car, which moves on if there is a space).
""")

code(r"""
RULE = 30  # @param {type:"slider", min:0, max:255, step:1}
START = "one light"  # @param ["one light", "scattered lights"]
HOW_MANY = 55  # @param {type:"slider", min:5, max:95, step:5}

if START == "one light":
    first = beside(clear, dot(white))
else:
    first = scatter(HOW_MANY)          # this percentage of the lights are on
picture(automaton(RULE, first), seconds=30, steps=150)
""")

md(r"""
> **Discussion.** With rule 184, compare 40% and 55%. Which way do the cars move, and which way do the traffic jams move? Is this a good model of traffic? What does it leave out?

### A bug to find

The function below uses the rule number. It turns it into binary, then looks up the right digit. It runs without an error, and the patterns it makes look perfectly convincing. But it is **wrong**, and a mistake just like it was in an earlier version of this light show.
""")

code(r"""
def next_row_by_number(row, rule):
    digits = f"{rule:08b}"                           # 90 becomes "01011010"
    n = len(row)
    return [int(digits[4 * row[i - 1] + 2 * row[i] + row[(i + 1) % n]]) for i in range(n)]

print(next_row_by_number([0, 0, 0, 1, 0, 0, 0], 90))
""")

md(r"""
> **Critical check.** For rule 90 it gives the right answer. So test it on another case where you *know* the answer without a computer.
> With the traffic rule, 184, what should an **empty road** look like a moment later? Try `next_row_by_number([0] * 7, 184)`.
>
> <details><summary><b>Show the answer</b> (try first!)</summary>
>
> Cars appear out of nowhere! When all three lights are off, the code looks up digit number 0, which is the **first** digit. But in the table, 000 is the **last** column.
> The digits are being read back to front. The fix is to count from the other end: `digits[7 - (4 * row[i - 1] + ...)]`.
>
> Why did rule 90 work? Because 01011010 is the same backwards. One test that passes is not proof: choose cases that *could* fail.
> </details>
""")

md(r"""
## 9. Making a language

We've been calling `beside`, `left` and `mix` a language. A small language made for one kind of job is called a **domain-specific language**, or **DSL**. Ours lives *inside* Python: every program in it is also a Python program, brackets and commas included.

Now let's go one step further, and make a language that is **not** Python. Here's a program in it:
""")

code(r"""
program = "beside red left 30 rainbow"
""")

md(r"""
To Python this is just a string. It means nothing until we say what it means. We need two things:
1. something to **read** it, and work out what goes with what;
2. something to **carry it out**.

### Reading

We can split it into words. But `beside` needs to know which words belong to it. So we say how many things each word is followed by, and that's all the grammar our language has:
""")

code(r"""
FOLLOWED_BY = {"beside": 2, "over": 2, "mix": 2, "flip": 1, "left": 2, "repeat": 2}

def read(words):
    word = words.pop(0)                  # take the next word off the front of the list
    if word.isdigit():
        return int(word)
    if word in FOLLOWED_BY:
        return [word] + [read(words) for i in range(FOLLOWED_BY[word])]
    return word

read(program.split())
""")

md(r"""
The result is a list with a list inside it. Read it as: *`beside`, with two things: `red`, and (`left`, by 30, `rainbow`)*. The flat line of words has become a structure, like a sentence that has been parsed.

> **Look closely:** `read` calls itself. To read a `beside`, it must first read the two things that follow, and each of those might be a `beside` too.

### Carrying it out

The second function goes through that structure and says what **each word means**:
""")

code(r"""
COLOURS = {"red": red, "orange": orange, "yellow": yellow, "green": green, "blue": blue,
           "purple": purple, "white": white, "black": black, "clear": clear, "rainbow": rainbow}

def evaluate(program, n, t):
    if isinstance(program, str):                      # a single word, such as "red"
        return COLOURS[program](n, t)

    word = program[0]
    if word == "beside":
        half = n // 2
        return evaluate(program[1], half, t) + evaluate(program[2], n - half, t)
    if word == "flip":
        return list(reversed(evaluate(program[1], n, t)))
    if word == "left":
        lights = evaluate(program[2], n, t)
        k = int(program[1] * t) % n
        return lights[k:] + lights[:k]

    raise ValueError("I don't know the word " + word)

evaluate(["beside", "red", ["flip", "blue"]], 4, 0)
""")

md(r"""
**That is a working programming language.** This last function puts the two parts together, so that we can show a program written in it:
""")

code(r"""
def run(text):
    program = read(text.split())
    def pattern(n, t):
        return evaluate(program, n, t)
    return pattern

show(run("beside red left 30 rainbow"))
""")

code(r"""
MY_PROGRAM = "beside left 30 rainbow flip left 30 rainbow"  # @param {type:"string"}

show(run(MY_PROGRAM))
""")

md(r"""
> **Try it:** write a few programs of your own. Then make some mistakes on purpose: leave a word out, or misspell one. Are the error messages helpful? Whose job is it to make them helpful?

### Your turn: teach it a new word

Our language can move left but not right. We *could* write new code for it, like the code for `left`. But there's a neater way: **say it in words the language already has**. If you flip a pattern, move it left, and flip it back, which way has it moved?

**Predict first**, then run it.
""")

code(r"""
show(run("flip left 30 flip beside red blue"))
""")

md(r"""
To make `right` a word in its own right:
1. add `"right": 2` to `FOLLOWED_BY`, and run that cell;
2. add this to `evaluate`, just before the `raise` line, and run that cell;
3. try `show(run("right 30 beside red blue"))`.

```python
    if word == "right":
        return evaluate(["flip", ["left", program[1], ["flip", program[2]]]], n, t)
```

Notice what this does: it takes a program, **writes a new program**, and runs that instead. Programs are just data, and other programs can read them, change them and write them.

> **Try it:** `FOLLOWED_BY` already lists `over`, `mix` and `repeat`, but `evaluate` doesn't know what they mean yet. Teach it `repeat` or `over`.
>
> <details><summary><b>Show some answers</b> (try first!)</summary>
>
> ```python
>     if word == "over":
>         top = evaluate(program[1], n, t)
>         underneath = evaluate(program[2], n, t)
>         return [b if a is None else a for a, b in zip(top, underneath)]
>     if word == "repeat":
>         if program[1] == 1:
>             return evaluate(program[2], n, t)
>         size = n // program[1]
>         rest = ["repeat", program[1] - 1, program[2]]
>         return evaluate(program[2], size, t) + evaluate(rest, n - size, t)
> ```
> </details>
""")

md(r"""
### The big idea

What we have just done, making a new language in order to describe a problem well, is called **metalinguistic abstraction**.
The name comes from *Structure and Interpretation of Computer Programs* by Harold Abelson and Gerald Jay Sussman (with Julie Sussman), a textbook that taught generations of computer scientists. The authors suggest that the program which gives a language its meaning, our `evaluate`, is **just another program**.

Python works the same way. When you press Shift + Enter, a program reads your text, turns it into a structure, and carries it out.

Our lights language borrows its design from Peter Henderson's **"Functional Geometry"** (1982), a language for describing pictures, which he used to rebuild M. C. Escher's woodcut *Square Limit* from a few small tiles.
The same book uses a version of it to show how much can be said by combining a few simple things in a few simple ways.

> **Discussion.**
> - Is musical notation a domain-specific language? Is ABC? A library classification? Who, or what, carries them out?
> - Every language makes some things easy to say and others hard. What does the lights language make you think of that you would not have thought of otherwise?
> - When you ask an AI for code in plain English, is English the programming language? What does our `read` do that is hard to do for English?
""")

md(r"""
## 10. Your own light show

Design something for the real strip: 300 lights in a dark room. Use the words from Sections 3 to 8:

`solid` `dot` `sequence` `fibonacci` `paint` · `beside` `repeat` `flip` `over` `agree` · `mix` `through` · `left` `right` `fast` `slow` `cycle` · `scatter` `automaton`
""")

code(r"""
my_show = left(mirror(rainbow), speed=20)      # change this!

show(my_show)
""")

md(r"""
> **Using AI critically.** An AI has never seen our language, though it may know others like it. Copy the tables of words from Sections 4 and 5 into an AI, and ask it for a pattern that you describe in plain English.
> - Did it use only the words you gave it, or did it invent some? How did you find out?
> - Did it do what you described? Whose fault was any difference: the AI's, or your description's?
> - Record which AI you used, the date and your prompt.

**On the real strip.** The strip is controlled by a small computer that runs a version of Python called CircuitPython. It uses the very same `lights.py`, so your program will run there unchanged: bring the line that begins `my_show =`.
The same description can be carried out by two quite different things, a web page and a string of lights. That is one of the rewards of saying *what* you want instead of *how* to do it.

> **Critical check.** How does the real strip differ from the simulation? Think about brightness, white light seen from close up and from across the room, and smooth movement. The simulator is a **model**: what did it leave out?
""")

md(r"""
## Report back

Be ready to share, in a sentence or two each:

1. **Your light show**: the program, and what you were trying to do.
2. **One period** you found, and how you convinced yourself it was right.
3. **One surprise**: something that didn't look as you predicted, and why.
4. **One thing the language can't say** that you wished it could. What word would you add?

## Summary

| Idea | Example |
|---|---|
| A strip of lights is a list | `[(255, 0, 0) for i in range(n)]` |
| A function can **make** a function | `solid((255, 60, 120))` |
| Combining patterns gives a pattern, which can be combined again | `beside(red, flip(rainbow))` |
| **Imperative**: how to do it, step by step | `strip = strip[1:] + strip[:1]` |
| **Declarative**: what you want | `left(stripes)` |
| **Domain-specific language**: a small language for one kind of job | our lights, regular expressions, ABC |
| **Metalinguistic abstraction**: solving a problem by making a language for it | `run("beside red left 30 rainbow")` |
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                  "language_info": {"name": "python"}}
out = sys.argv[1] if len(sys.argv) > 1 else "notebooks/07_lights.ipynb"
nbf.write(nb, out)
print("Wrote", out)
