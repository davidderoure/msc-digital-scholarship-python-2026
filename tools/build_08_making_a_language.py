"""Build notebooks/08_making_a_language.ipynb (MSc Digital Scholarship 2026).

Usage:  python tools/build_08_making_a_language.py [output.ipynb]
Needs:  pip install nbformat
"""
import sys
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# Making a language
*MSc Digital Scholarship 2026*

Last time we **used** a small language for describing patterns of light. This time we add to it, and then we **make a language of our own**, with its own rules, that is not Python.

You don't need any new Python for this: lists, functions, `if` and list comprehensions are enough. What's new is the idea.

**What you'll do:**
1. Remind yourself of the lights language.
2. Mix red, green and blue light.
3. Meet lights that react to their neighbours, and find a bug (optional).
4. Make a tiny language: write a program that reads it, and another that carries it out.
5. Teach your language a new word.

As before: **Shift + Enter** runs a cell, run from the top, and **predict before you run**. You are not expected to follow every line of the code. Look for the idea.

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
### A reminder

A **pattern** is a function. Give it a number of lights `n` and a time `t`, and it gives back a list of `n` colours. The words of the language take patterns and give back new patterns:

| | |
|---|---|
| **Make** | `solid(colour)`, `dot(p)`, `rainbow`, the plain colours, and `clear` (unlit and see-through) |
| **Combine** | `beside(p, q)`, `repeat(times, p)`, `flip(p)`, `over(p, q)` |
| **Move** | `left(p, speed)`, `right(p, speed)`, `cycle(seconds, p, q, ...)` |

We called this style **declarative**: we say what we want to see. The other style, **imperative**, gives instructions to follow step by step.

> **Predict first:** what will you see? Read it from the inside out.
""")

code(r"""
show(beside(left(rainbow, speed=30), flip(left(rainbow, speed=30))))
""")

md(r"""
> **Try it:** change the program so that the two halves move in the **same** direction. There is more than one way.
""")

code(r"""

""")

md(r"""
## 2. Mixing light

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
## 3. Optional: lights with a memory

*You can skip this section and come back to it: nothing later depends on it.*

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
## 4. Making a language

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
## 5. The big idea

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
## 6. Take it further

Choose one, or invent your own:

1. **Extend your tiny language.** Teach it `mix`, or `cycle`, or a word of your own invention. What should happen when someone makes a mistake: can you give them a helpful message?
2. **Improve your light show** from last time, using `mix`, `through`, `scatter` or `automaton`.
3. **Design a language on paper** for something you know well: a dance, a recipe, a knitting pattern, a garden, a card game, a poem's metre. What are the simplest things in it? How are they combined? Write two programs in it, and give them to someone else to carry out. Did they do what you meant?
""")

code(r"""
my_show = mix(left(through(red, rainbow), speed=20), right(through(blue, rainbow), speed=20))      # change this!

show(my_show, seconds=15)
""")

md(r"""
> **Using AI critically.** Give an AI your `read` and `evaluate` functions, and ask it to add a new word to the language.
> - Did it follow the way your functions already work, or rewrite everything?
> - Test the new word on a small case that you can check by hand, such as `run("...")(4, 0)`.
> - Record which AI you used, the date and your prompt.
""")

md(r"""
## Report back

Be ready to share, in a sentence or two each:

1. **A word you added**, and how you tested it.
2. **One surprise** about mixing light, on the screen or on the real strip.
3. **A language from your own field**, or one you designed. What does it make easy to say, and what does it leave out?

## Summary

| Idea | Example |
|---|---|
| Light adds up | `mix(red, green)` is yellow |
| A program can be imperative inside and declarative outside | `automaton(90)` |
| Choose tests that *could* fail | an empty road should stay empty |
| **Domain-specific language**: a small language for one kind of job | our lights, regular expressions, ABC |
| Programs are data: other programs can read, change and write them | `["flip", ["left", 30, "red"]]` |
| **Metalinguistic abstraction**: solving a problem by making a language for it | `run("beside red left 30 rainbow")` |
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                  "language_info": {"name": "python"}}
out = sys.argv[1] if len(sys.argv) > 1 else "notebooks/08_making_a_language.ipynb"
nbf.write(nb, out)
print("Wrote", out)
