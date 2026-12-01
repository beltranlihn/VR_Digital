---
name: results-lab-resultados-en-el-hall
description: "25-11: web/results-lab = the final results inside the Hall — big HUD, data panel in its window (3 designs), dome with the Surrounding drawing on the left (3 designs), charged soul on the right; synced to VO_34b's words; sample data; waiting for Beltrán to choose"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-25T00:20:00.983Z
---

**The brief (Beltrán, 2026-11-25):** at the end we are inside the Hall and the HUD appears big. The centre, where the EEG
graph used to be, becomes a rich panel with the results. The charged soul with its container sits on the right, a dome
with the 3D drawing from Surrounding on the left. He asked: is it the same mesh or a redesign? He also wanted to see
the data graphs, elegant, in the current aesthetic.

**Built:** `web/results-lab/`, served on 8769 (alma-lab). It reuses without copying:
- `hall.js` draws hall-lab B unchanged;
- the HUD comes from hud-lab hud_B;
- the soul uses the charge-lab shader.

What happens, on one scrubbable clock:
- black opens → `VO_34a` → the HUD assembles at 2.6 m wide, 1.9 m away, curved;
- the 5 charges fill the soul with five colours, each from its segment;
- the dome grows and the drawing redraws itself in the order it was drawn;
- `VO_34b`: each section lights up on its word (breath 3.70, heartbeat 4.68, calm 5.92, melody 7.10, "what you carry
  inside" 8.32 s, measured on the waveform);
- the melody's 8 notes play, from a hang synth.

**Data panel designs** (`panel.js`, Canvas 2D, mapped onto the lámina by `lp.xy`):
- A five chapters (columns);
- B one line (a score of the 15 min);
- C five rings (glyphs; the melody is drawn on the hang seen from above).

**Dome designs:**
- A "as drawn": the same ribbons;
- B "light": threads in a night globe;
- C "sculpture": matte stone tubes.

A pearl marks "where you were". The data is a SAMPLE visitor (`data.js`).

**Recommendation I gave (round 1):** data A or C (superseded: rows); dome B (Turrell: dark well with light). His
call. Sheets: `scratchpad/charge_shots/res_*.jpg`.

**Traps paid:**
- 🔴 WGSL `smoothstep` with the edges reversed (high < low) is INDETERMINATE: the pearl was invisible, with no error.
  Always use `1 - smoothstep(lo, hi, x)`. Also, `pow()` of a negative base is NaN, so use `x*x`.
- Port 8796 is held by another session's save server, so my capture server runs on 8797 (`save_shots.py 8797`).
- The browser pane is hidden, so rAF is throttled (2.7 fps). Measure GPU time with `queue.onSubmittedWorkDone` per
  `render()` instead: about 4.5 ms at 1920×1080, and about 13 ms while the panel reveals, because it redraws the
  canvas and its mips every frame.

**Second round (25-11):** *"Este HUD es grande, así que la pantalla se debiera leer bien. Los gráficos son temporales, así que deben ser horizontales."*
- New default layout **R · Five rows**: one row per stage across the full width. The name and caption sit on the left, the time graph runs left to right in the middle, and a big number sits on the right (34 px names, 74 px numbers).
- Surrounding is shown as strokes over time: a bar from start to end, at the height the stroke was drawn, in its ink.
- The heart graph uses its own range.
- Rings (C) dropped: not temporal.
- Checked at Quest-like density (fov 36 at 1600 px): it reads.
- `store.ver` 2 migrates the saved layout to R.
- 🟢 **Beltrán approved the rows ("Like", 25-11).** The dome design (A/B/C) is still undecided.

**How to apply:** if he picks designs, tune the defaults. Unreal only on his order. The panel follows the
`BP_JourneyContent_SC` route: a Canvas→RT on the HUD3 lámina, whose UV0 is the window. Related: [[charge-lab-carga-y-velo]],
[[hud3-reconstruccion]], [[hall-lab-versiones]].
