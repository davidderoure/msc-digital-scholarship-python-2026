# The light show: what to say about it

Eleven patterns, 40 seconds each, so the whole show takes 7 minutes 20 seconds and then starts again.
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
| 9 | White lights, coloured in by wave after wave, until **only a few white ones are left** | `sieve` (a short Python function in `examples.py`) | Each light is a number: 1, 2, 3... Go along colouring in the multiples of 2 (blue), then of 3 (red), 5 (green), 7 (yellow), 11, 13 and 17. A light that is never coloured in has no divisors: it is **prime**. At the end we turn off all the others, leaving the 62 primes up to 300. This is the Sieve of Eratosthenes, from ancient Greece. Why can we stop at 17? Because 19 x 19 is more than 300. |
| 10 | One light in the middle that spreads, and keeps almost vanishing | `through(rainbow, automaton(90))` | A cellular automaton: each light comes on if exactly one of its neighbours was on a moment ago. After 64 steps (13 seconds) all but two go out; again after 128 (26 seconds). Drawn on paper, line under line, it makes Sierpinski's triangle. |
| 11 | Orange lights, with jams drifting to the left | `through(orange, automaton(184, scatter(55)))` | The same idea with a different rule: each light is a car, which moves on if there is a space in front. It is a simple model of traffic. Every car moves right, but the jams travel left. The road is more than half full, so they never clear. |

**If someone asks how it works:** the same programs run in a web browser and on this strip, because each one is only a description. The idea comes from Peter Henderson's "Functional Geometry" (1982), a language for describing pictures.

**A prompter:** connect a computer and open the serial console. The board prints the name of each pattern as it begins, something to say about it, and a warning just before the big moments.

## Leaving it running

- The show starts by itself when the Metro gets power. No computer is needed.
- If the program fails, it waits 10 seconds and starts again.
- Try it for a couple of hours beforehand, with the same power supply and wiring, and feel whether anything is getting hot.
- Unroll the strip completely: a coiled strip can't lose its heat.
- For a bright show, power the strip from its own 5V supply, as below, not through the Metro.

## Wiring for a strip with its own supply

For one strip of 300 LEDs and a 5V supply of 4 amps or more. Make every connection with the power off.

| From | To |
|---|---|
| Supply + (5V) | Strip 5V |
| Supply - (ground) | Strip ground **and** Metro GND |
| Metro D12 | Strip data in, through a level shifter (74AHCT125) and a 300 to 500 ohm resistor near the strip |
| A USB charger or power bank | Metro USB socket |

- **Take away the old wire from the Metro's 5V pin to the strip.** The two supplies must share ground, but not 5V.
- **Don't plug a 5V supply into the Metro's round DC socket.** That socket needs a higher voltage (7 to 9V).
- Put a 1000 microfarad capacitor (6.3V or more) across + and - where the supply meets the strip, the right way round.
- The Metro's signals are 3.3V and the strip expects 5V. It may work without the level shifter, but if lights flicker or show wrong colours, that is the first thing to suspect.
- Put a 5 amp fuse in the supply's + wire. A big supply can push enough current through a short circuit to start a fire.
- In `code.py`, set `LIMIT = 3000` and leave `BRIGHTNESS = 0.2`. By our estimate no pattern in the show then takes more than about 2.8 amps.
