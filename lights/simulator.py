"""See patterns from lights.py on the screen, in Colab or Jupyter or from a Python program.

    show(pattern)      the strip, moving
    picture(pattern)   the whole performance as one still picture: position across, time down
"""
import base64
import html
import json

from lights import colours


def show(pattern, leds=300, seconds=10, rows=1, save=None):
    """Play a pattern on a simulated strip.

    rows  cut the strip into this many rows, one under another, to see it larger
    save  a file name such as "stripes.html", to save the animation as a web page instead
    """
    page = _page(pattern, leds, seconds, rows)
    if save is None and _in_notebook():
        from IPython.display import HTML, display
        display(HTML('<div><iframe srcdoc="' + html.escape(page) + '" style="width:100%; height:'
                     + str(_height(rows) + 50) + 'px; border:0"></iframe></div>'))
        return
    name = save or "lights.html"
    with open(name, "w", encoding="utf-8") as f:
        f.write(page)
    print("Saved", name, "- open it in a web browser to watch.")


def picture(pattern, leds=300, seconds=60, steps=300):
    """Draw every moment of a pattern in one picture. Each line is the strip at one instant."""
    import matplotlib.pyplot as plt
    lines = [_checked(pattern, leds, seconds * i / steps) for i in range(steps)]
    plt.figure(figsize=(9, 5))
    plt.imshow(lines, aspect="auto", interpolation="nearest", extent=(0, leds, seconds, 0))
    plt.xlabel("position on the strip (LEDs)")
    plt.ylabel("time (seconds)")
    plt.show()


def _checked(pattern, leds, t):
    row = colours(pattern, leds, t)
    for i, colour in enumerate(row):
        if not all(0 <= part <= 255 for part in colour):
            raise ValueError(f"Light {i} has the colour {colour}, but each number must be from 0 to 255.")
    return row


def _in_notebook():
    try:
        from IPython import get_ipython
    except ImportError:
        return False
    return hasattr(get_ipython(), "kernel")


def _height(rows):
    return 90 if rows == 1 else 36 * rows + 24


def _page(pattern, leds, seconds, rows, fps=30):
    # Work out every frame in advance. A frame the same as the one before is not stored again.
    frames, order, last = [], [], None
    for i in range(max(1, int(seconds * fps))):
        frame = bytes(part for colour in _checked(pattern, leds, i / fps) for part in colour)
        if frame != last:
            frames.append(frame)
            last = frame
        order.append(len(frames) - 1)
    settings = {"leds": leds, "rows": rows, "fps": fps, "order": order,
                "frames": base64.b64encode(b"".join(frames)).decode()}
    return _TEMPLATE.replace("HEIGHT", str(_height(rows))).replace("SETTINGS", json.dumps(settings))


_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>LED strip</title>
<style>
  body { margin: 0; background: #0b0b0d; color: #ddd; font: 14px system-ui, sans-serif; }
  canvas { display: block; width: 100%; height: HEIGHTpx; }
  div { display: flex; gap: 12px; align-items: center; padding: 8px 12px; }
  button { width: 70px; padding: 4px; font: inherit; }
  input { flex: 1; min-width: 0; }
  output { width: 60px; text-align: right; font-variant-numeric: tabular-nums; }
</style></head><body>
<canvas id="strip" role="img" aria-label="Simulated LED strip"></canvas>
<div><button id="play">Pause</button>
<input id="time" type="range" min="0" value="0" step="1" aria-label="Time">
<output id="clock"></output></div>
<script>
const S = SETTINGS;
const data = Uint8Array.from(atob(S.frames), c => c.charCodeAt(0));
const canvas = document.getElementById("strip"), g = canvas.getContext("2d");
const play = document.getElementById("play"), time = document.getElementById("time");
const clock = document.getElementById("clock");
const perRow = Math.ceil(S.leds / S.rows);
let playing = true, position = 0, before = null, drawn = -1;
time.max = S.order.length - 1;

function draw(force) {
  const step = Math.floor(position), frame = S.order[step];
  time.value = step;
  clock.textContent = (step / S.fps).toFixed(1) + " s";
  if (frame === drawn && !force) return;
  drawn = frame;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  const gap = (w - 24) / perRow, rowHeight = (h - 24) / S.rows;
  const size = Math.max(1, Math.min(gap * 0.45, 6));
  g.globalCompositeOperation = "source-over";
  g.fillStyle = "#0b0b0d";
  g.fillRect(0, 0, w, h);
  const lights = [];
  for (let i = 0; i < S.leds; i++) {
    const at = (frame * S.leds + i) * 3;
    const x = 12 + (i % perRow + 0.5) * gap, y = 12 + (Math.floor(i / perRow) + 0.5) * rowHeight;
    const r = data[at], gr = data[at + 1], b = data[at + 2];
    if (r + gr + b > 0) lights.push([x, y, r + "," + gr + "," + b]);
    else circle(x, y, size * 0.7, "#2a2a30");
  }
  g.globalCompositeOperation = "lighter";
  for (const [x, y, c] of lights)
    for (const [radius, alpha] of [[Math.max(size * 4, 22), 0.03], [Math.max(size * 2.4, 9), 0.07]]) circle(x, y, radius, "rgba(" + c + "," + alpha + ")");
  g.globalCompositeOperation = "source-over";
  for (const [x, y, c] of lights) circle(x, y, size, "rgb(" + c + ")");
}
function circle(x, y, radius, colour) {
  g.fillStyle = colour;
  g.beginPath(); g.arc(x, y, radius, 0, 7); g.fill();
}
function resize() {
  const ratio = window.devicePixelRatio || 1;
  canvas.width = canvas.clientWidth * ratio;
  canvas.height = canvas.clientHeight * ratio;
  g.setTransform(ratio, 0, 0, ratio, 0, 0);
  draw(true);
}
function tick(now) {
  if (playing && before !== null)
    position = (position + (now - before) / 1000 * S.fps) % S.order.length;
  before = now;
  draw(false);
  requestAnimationFrame(tick);
}
play.onclick = () => { playing = !playing; play.textContent = playing ? "Pause" : "Play"; };
time.oninput = () => { position = Number(time.value); if (playing) play.onclick(); };
window.onresize = resize;
resize();
requestAnimationFrame(tick);
</script></body></html>
"""
