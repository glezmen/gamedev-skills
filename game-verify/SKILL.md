---
name: game-verify
description: >-
  Checks a game change by running the real game and looking at it: starts the build, reads runtime errors, takes screenshots
  or a one-second burst of frames, finds flicker, Z-fighting, shimmering, popping and frozen frames with a bundled script,
  measures frame time against a target, and reports with evidence. Works with Unity, Godot, Unreal, Three.js and custom
  engines. Use it after any change to rendering, shaders, animation, camera, physics, UI or gameplay, before saying that it
  works, and whenever someone reports "the tests pass but the game is broken", flickering, jitter, a wrong look or a visual
  bug, or asks to playtest, take screenshots, compare before and after, or let the agent see the game. Also for Hungarian
  requests: "nézd meg, hogy tényleg működik-e", "villog", "vibrál", "ugrál a kép", "próbáld ki a játékot", "készíts
  képernyőképet", "ellenőrizd futás közben". Not for choosing visual effects, pure unit-test work, or websites and app UIs.
---

# Game verify: look at the running game

131 passing tests say that the logic is right. They say nothing about a black screen, a shadow that flickers or a
character that slides over the ground. A change to a game is finished when someone has seen it work, and that can be
you, if you give yourself eyes: a way to start the game, to capture it, and to read its log.

## How to work

1. **Write down what you expect to see, before looking.** "Water looks better" cannot fail. "No visible repetition from
   the pier, waves run toward the shore, below 2 ms" can. If the user gave a reference picture or clip, compare with
   that, not with the previous version: better than before can still be wrong.
2. **Choose the amount of checking** from the table below.
3. **Take the "before" picture first**, while the old version still exists. Same place, same time of day, same seed.
4. **Run the real game**, not only the editor preview or the tests. How to start and capture it in your engine:
   [references/capture.md](references/capture.md). Read only the part about that engine.
5. **Read the log before the pictures.** Shader errors, missing assets and exceptions explain most wrong pictures.
6. **Look at the pictures yourself**, at full size where it matters. A file that exists is not evidence. First make sure
   that the picture shows the changed thing at all: not a menu, a loading screen, a black frame or the wrong camera.
7. **Fix and repeat with the identical capture.** After three attempts without progress, stop and question the
   diagnosis: isolate (switch off half of the effects, then half of the rest), or let a fresh agent look at the evidence
   without your theory.
8. **Report** what you saw, with the pictures and numbers, and what you did not check.

### How much checking

Checking that takes longer than the change is a mistake too.

| Change | Enough |
|---|---|
| Text, a color, a branch a bit longer | One screenshot |
| Game rule, inventory, saving | Tests, plus one run through the real path with a clean log |
| Jump, camera, hit, animation | A burst of frames, plus an honest "please try it" to the user |
| Shader, shadow, water, vegetation, post effect | Before/after stills in 2 or 3 situations, a burst, frame time |
| New renderer, engine upgrade, large overhaul | A fixed set of camera positions in all situations, bursts, frame time on the weakest device, a full play-through |

## One picture or many

Many faults are invisible in a still picture. A burst is about one second of consecutive frames.

| Suspected fault | Capture | It shows as |
|---|---|---|
| Wrong color, missing object, UI overlap, clipping | Still | Visible at once |
| Flickering light or shadow, exposure pumping | Burst, **camera still**, game running | The same place goes bright, dark, bright |
| Z-fighting, shimmering edges, crawling shadows | Burst, **camera moving slowly**, about a pixel per frame or less | Stripes or dots jump, although the view hardly changes |
| LOD or animation popping, teleporting | Burst while approaching, or across the transition | One frame differs far more than its neighbors |
| Camera or character jitter | Burst while moving at constant speed | Uneven distances between frames |
| Feet sliding, stiff motion | Burst from the side | Foot moves while it should stand |
| Stutter | Frame times, not pictures | Single high values |

**A still camera does not reveal Z-fighting:** without movement the same surface wins every frame. For the opposite
test, pause the game with the camera still: then all frames must be identical, and whatever still changes is caused by
the renderer (jitter of temporal anti-aliasing, noise, unstable sorting).

**Nothing found is not yet an all-clear.** Z-fighting and shimmering depend on distance, angle and resolution; the same
spot can flicker at 1280×720 and look fine at 1920×1080. If someone has seen a fault that your burst does not show, use
their window size, walk their whole path, then try one or two other resolutions. An object that ought to be there but is
missing in every frame is a finding too: the other surface wins everywhere.

## The burst script

[scripts/burst.py](scripts/burst.py) turns a folder of frames or a video into something you can look at. It needs Python
with numpy and Pillow (`uv run` fetches them by itself), and ffmpeg for videos.

```bash
python3 <skill folder>/scripts/burst.py <frames folder or video> --out <output folder>
```

| Output | Use |
|---|---|
| `report.json`, also printed | Flickering regions with coordinates, sudden jumps, identical frames, brightness swings |
| `contact.png` | All frames, numbered, on one sheet: judge the motion here |
| `flicker.png` | Heat map over the picture: where it flickers |
| `region-1.png` … | The worst places enlarged, in consecutive frames: this shows what the flicker is |

Useful options: `--start` and `--duration` for videos, `--crop x,y,w,h` for one part of the picture, `--max-frames` for
bursts of more than 240 frames, `--threshold` (default 10 of 255) when noise or film grain is reported as flicker.

The script finds candidates and does not judge them. Rain, sparks, blinking lamps and fast thin objects are reported
too, and a moving camera makes fine textures flicker. Open the region pictures before calling something a bug. Likewise,
"nothing found" only covers this second, this place and this camera.

If a cheaper model is available for subagents, it can answer closed questions about the pictures ("in which frames is
the stripe on the roof visible?"). Whether something looks good is a question for a strong model and finally for the
user.

## Make the game easy to check

If starting and reaching the right place takes many steps, build a small entry for it once, only in development builds.
It pays off with the second check.

- Start parameters: scene or save, camera position by name, time of day, weather, random seed, UI on or off.
- Capture mode: fixed time step, N frames into a folder, then quit with an exit code.
- One line in the log when the scene is ready, so that nobody has to guess a waiting time.
- Errors in the log end the run with a failure.

With seed, time step and camera fixed, two runs give the same frames, and every difference comes from the change. Write
the command into the project's agent instructions (`AGENTS.md`, `CLAUDE.md`), so that the next session does not search
for it.

Use a small resolution; 1280×720 shows most faults and costs a fraction of 4K. Thin lines, text and anti-aliasing are
the exception and need the real resolution. Keep captures out of version control.

## Frame time

- Give milliseconds, median and the worst 1 %, in the heaviest scene. An average fps value hides stutter.
- Measure a normal, optimized build in real time. A capture with a fixed time step says nothing about speed.
- Switch off vsync and frame limits, or every result is 16.7 ms.
- Compare before and after on the same machine, and name it. Your machine is not the weakest target.

## Report

```
Expected: …
Checked: <build, scene, camera, situations>   Evidence: <pictures, numbers>
Result: works / does not / partly: …
Log: clean, or the messages
Not checked: <devices, situations, feel>
```

Never report "works" on the basis of compiling or tests alone. If the game could not be started, say so and say what is
missing.

Based on lesson 7 of https://www.youtube.com/watch?v=zCUFOJzKhvg&t=1468s; the script and the capture notes are
additions.
