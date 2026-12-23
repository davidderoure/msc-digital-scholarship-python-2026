# The light show: what to say about it

Eight patterns, 40 seconds each, so the whole show takes 5 minutes 20 seconds and then starts again.
Each one is a short program in a language made for lights. The programs say **what the strip should look like**, not how to make it happen.

| | What you see | The program | What to say |
|---|---|---|---|
| 1 | Red and white stripes, sliding | `left(repeat(10, beside(red, white)), speed=10)` | Read it from the inside out: red beside white, ten times, moving left. That is the whole program. |
| 2 | Stripes moving apart from the middle, like curtains | `mirror(left(stripes, speed=10))` | `mirror` isn't built in. We made it from two other words: a pattern, beside itself flipped. |
| 3 | White dots running over a rainbow | `over(right(repeat(5, dot(white)), speed=20), rainbow)` | Two layers. The dots know nothing about the rainbow. |
| 4 | Rainbows, each half the size of the last | `left(shrink(rainbow, 5), speed=15)` | A pattern defined in terms of itself: a rainbow, beside a smaller version of the same thing. |
| 5 | A jumble of colours, drifting | `left(paint(rainbow, fibonacci(10)), speed=5)` | The last digits of the Fibonacci numbers. It looks random, but it repeats. Can you find where? |
| 6 | Sparse lights, then **the whole strip at once** | `fast(2, agree(digits, left(digits)))` | The digits slide past a copy of themselves, and a light comes on only where the two match. After 30 seconds they all do: the pattern repeats every 60 numbers. |
| 7 | Blocks of colour crossing | `mix(right(...red...), ...green..., left(...blue...))` | Only red, green and blue light. Every other colour, white included, is light adding up. |
| 8 | A rainbow that comes apart, and **turns white in the middle** | `mix(right(through(red, rainbow), ...), ...)` | The red, green and blue parts of a rainbow, each moving at its own speed. They meet after 10 seconds and make white; at 20 seconds the rainbow is back to front. |

**If someone asks how it works:** the same programs run in a web browser and on this strip, because each one is only a description. The idea comes from Peter Henderson's "Functional Geometry" (1982), a language for describing pictures.

## Leaving it running

- The show starts by itself when the Metro gets power. No computer is needed.
- If the program fails, it waits 10 seconds and starts again.
- Try it for a couple of hours beforehand, with the same power supply and wiring, and feel whether anything is getting hot.
- Unroll the strip completely: a coiled strip can't lose its heat.
- For a bright show, power the strip from its own 5V supply, not through the Metro. See the note in `metro.py`.
