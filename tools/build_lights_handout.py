"""Build the handout for the light show: the name, program and space-time picture of every piece.

Usage:  python tools/build_lights_handout.py
Needs:  pip install pillow segno
Writes lights/handout.html. To make the PDF, open that in a browser and print it on A4,
double-sided, with background graphics on.
"""
import base64
import html
import io
import os
import sys

from PIL import Image
import segno

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "lights"), os.path.join(ROOT, "lights", "metro")]
from lights import colours
from demo import programme

LEDS = 300
LINK = "https://github.com/davidderoure/msc-digital-scholarship-python-2026#lights"

# For each piece, in the order of the show: its title, the seconds to draw, the lines per second,
# the program (without the speeds), and what to say.
PIECES = [
    ("Barber’s pole", 15, 10, "left(repeat(10, beside(red, white)))",
     "Read it from the inside out: red beside white, ten times, moving left. That is the whole program."),
    ("Curtains", 15, 10, "mirror(left(stripes))",
     "The same stripes beside their own mirror image, so the two halves move in opposite directions."),
    ("Runners", 15, 20, "over(right(repeat(5, dot(white))), rainbow)",
     "Two layers: five white dots run over a rainbow. The dots know nothing about the rainbow."),
    ("Shrinking rainbows", 20, 15, "left(shrink(rainbow, 5))",
     "A pattern defined in terms of itself: a rainbow, beside a smaller version of the same thing."),
    ("Fibonacci digits", 30, 5, "left(paint(rainbow, fibonacci(10)))",
     "The last digits of the Fibonacci numbers, one colour for each digit. They look random, but they repeat. Can you see where?"),
    ("Finding the period", 40, 2, "agree(digits, left(digits))",
     "The digits slide past a copy of themselves, and a light comes on where the two match. The bright line is where they all do: the pattern repeats every 60 numbers."),
    ("Crossing", 10, 30, "mix(right(...red...), ...green..., left(...blue...))",
     "Only red, green and blue light. Every other colour, white included, is light adding up."),
    ("Prism", 40, 15, "mix(right(through(red, rainbow)), ...)",
     "The red, green and blue parts of a rainbow, each moving at its own speed. Where all three meet, they make white."),
    ("The Sieve of Eratosthenes", 40, 10, "sieve",
     "Each light is a number, from 1 to 300. Wave after wave colours in the multiples of 2, 3, 5, 7, 11, 13 and 17. Then all those are turned off, leaving only the primes."),
    ("Sierpinski’s triangle", 30, 5, "through(rainbow, automaton(90))",
     "A light comes on if exactly one of its neighbours was on a moment ago. Nobody told the lights to draw a triangle."),
    ("Traffic", 30, 5, "through(orange, automaton(184, scatter(55)))",
     "Each light is a car, which moves right if there is a space in front. The cars move right, but the jams move left."),
]
assert len(PIECES) == len(programme)


def as_data(image):
    f = io.BytesIO()
    image.save(f, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()


def picture(pattern, seconds, per_second):
    # One row of the picture for every step the pattern takes, so that nothing is lost or blurred
    rows = seconds * per_second
    image = Image.new("RGB", (LEDS, rows))
    image.putdata([c for i in range(rows) for c in colours(pattern, LEDS, (i + 0.01) / per_second)])
    taller = max(1, round(600 / rows))
    return as_data(image.resize((LEDS * 4, rows * taller), Image.NEAREST))


panels = [f"""<section class="intro">
<h1>A language for lights</h1>
<p class="by">David De Roure &middot; MSc Digital Scholarship 2026</p>
<p>Each piece in this show is a short program, in a small language for describing patterns of light.
It says <b>what the strip should look like</b>, not how to make it happen. (Speeds are left out here.)</p>
<h2>How to read the pictures</h2>
<p>The strip shows one moment at a time. A picture shows the whole performance: the <b>300 lights</b> run across,
and <b>time</b> runs down. Each line is one instant.</p>
<div class="link"><img src="{segno.make(LINK, error='m').png_data_uri(scale=8, border=0)}" alt="">
<p><b>Try it yourself.</b> The programs, a simulator and the notebooks that explain them are all free to use.
The idea comes from Peter Henderson&rsquo;s &ldquo;Functional Geometry&rdquo; (1982).</p></div>
</section>"""]
for number, ((title, seconds, per_second, program, say), part) in enumerate(zip(PIECES, programme), 1):
    panels.append(f"""<section>
<h2><span>{number}</span> {html.escape(title)}</h2>
<div class="picture"><img src="{picture(part[0], seconds, per_second)}" alt="Space-time picture of {html.escape(title)}">
<div class="time"><span>0 s</span><span>{seconds} s</span></div></div>
<code>{html.escape(program)}</code>
<p>{html.escape(say)}</p>
</section>""")

page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>A language for lights: handout</title>
<style>
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font: 9pt/1.38 "Source Sans 3", "Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif; color: #111;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
main { width: 210mm; height: 296.5mm; padding: 11mm 12mm; display: grid; grid-template-columns: 1fr 1fr;
       grid-template-rows: repeat(3, minmax(0, 1fr)); gap: 7mm 9mm; overflow: hidden; }
main + main { break-before: page; }
h1 { font-size: 21pt; line-height: 1.1; margin-bottom: 1mm; }
h2 { font-size: 12.5pt; line-height: 1.2; margin-bottom: 1.6mm; }
h2 span { color: #777; font-weight: normal; margin-right: 0.6mm; }
.picture { display: flex; gap: 1.2mm; height: 56mm; margin-bottom: 2mm; }
.picture img { width: 81mm; height: 56mm; image-rendering: pixelated; outline: 0.2mm solid #999; }
.time { display: flex; flex-direction: column; justify-content: space-between; font-size: 7pt; line-height: 1; color: #555; white-space: nowrap; }
code { display: block; font: 8pt/1.3 Menlo, Consolas, "DejaVu Sans Mono", "Liberation Mono", monospace; margin-bottom: 1.2mm; white-space: nowrap; letter-spacing: -0.02em; }
.intro p { font-size: 10pt; margin-bottom: 2.6mm; }
.intro p.by { color: #555; margin-bottom: 2.4mm; }
.intro h2 { margin-bottom: 1mm; }
.link { display: flex; gap: 4.5mm; align-items: center; margin-top: 4mm; }
.link img { width: 23mm; height: 23mm; image-rendering: pixelated; }
.link p { font-size: 9.6pt; margin: 0; }
</style></head><body>
""" + "".join("<main>" + "".join(panels[i:i + 6]) + "</main>\n" for i in (0, 6)) + "</body></html>\n"

out = os.path.join(ROOT, "lights", "handout.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(page)
print("Wrote", out)
