# Game feel

Contents: Camera damping · Squash and stretch · Coyote time · Hitstop · Secondary motion · How they work together

These cost almost no computing time and are often the largest improvement per hour. Try them by playing, not by looking at
pictures: change one value, play for a minute, change it back.

**Common rules.** Everything depends on time, not on frames. Visual effects act on a visual child object, not on the collision
shape or the simulated state, so that physics, replays, tests and multiplayer stay as they were. All values go in one place
where they can be tuned live.

## Camera damping

Video: 14:12, 14:25

**What it does.** The camera follows with a soft lag. Speed becomes visible, small jerks disappear.

**Use when** the camera seems bolted to the player.

**How**
- Independent of frame rate: `pos = lerp(pos, target, 1 - exp(-dt / τ))`, or a critically damped spring (Unity `SmoothDamp`, Cinemachine).
  Never `lerp(a, b, 0.1)` per frame. Functions such as Three.js' `MathUtils.damp` take λ = 1/τ. To judge existing code with a fixed share a
  per frame: `τ = -1 / (fps * ln(1 - a))`; 0.5 per frame is only 24 ms at 60 fps.
- τ about 0.1 to 0.3 s for position, 0.05 to 0.15 s for rotation; vertical often slower than horizontal, so that small hops do not
  shake the picture. **Damp the look-at point too**, otherwise every hop turns into a nod.
- **Look ahead** in the direction of movement, otherwise the lag shows less of where the player is going, which is the wrong way round.
- Limit the lag, so that a fast player never leaves the frame. Widen the field of view a little with speed (+5 to +10°).
- After teleport or respawn: jump at once, do not glide.
- In 2D, a dead zone in which the camera does not move at all.

**Pitfalls.** **Jitter** nearly always comes from order: the camera must move after its target, and a target moved by physics must be
interpolated. No lag while aiming: mouse look stays direct. In pixel art, snap the final position to whole pixels. Camera
through walls: collision check with quick pull-in and slow release.

**Check.** At 30, 60 and 144 fps the same behavior; sudden stop, reversal, fall, respawn.

## Squash and stretch

Video: 14:41, 14:47

**What it does.** Stretches with speed and flattens on impact, which gives bodies mass and elasticity.

**Use when** jumps, landings, bounces, pickups and buttons feel lifeless. **Not** for realistic people or machines; for those,
compress what really gives: knees, suspension, camera.

**How**
- Keep the volume: scale the movement axis by `s`, the other two by `1/sqrt(s)` (in 2D by `1/s`).
- Takeoff `s` = 1.1 to 1.25, landing 0.7 to 0.9 depending on impact speed, with 1.5 only for real cartoons.
- Fast in (30 to 60 ms), springy out (100 to 250 ms) with a small overshoot.
- Pivot at the feet, otherwise the figure sinks into the floor or hovers.
- A short crouch before the jump only if it does not delay the jump itself: the jump starts at once, the pose catches up.

**Pitfalls.** Scaling the collider makes characters get stuck. Non-uniform scale on rotated children shears them. Overlapping
animations add up: one spring per axis that receives impulses is more robust than several tweens.

**Check.** Small hop, large fall and many quick jumps in a row; the scale always returns to exactly 1.

## Coyote time

Video: 14:58, 15:04

**What it does.** The jump still counts shortly after leaving the ledge. Players press late and blame the game.

**Use when** there is jumping. In a platformer it is not optional.

**First check the ground test itself.** Going downhill, gravity alone loses contact every few frames, and presses get lost in the middle
of the ground. Snap down to the ground within a small step while not jumping; coyote time only covers what is left.

**How**
- Remember the last moment on the ground. Jump allowed while `now - lastGrounded <= 0.08 to 0.12 s` and not already jumped.
- Its twin is the **jump buffer:** a press 0.1 to 0.15 s before landing is remembered and carried out on touchdown. The two belong
  together; build both.
- Against floaty jumps: gravity 1.5 to 2 times as strong while falling, a little weaker right at the peak, a lower jump on early
  release. Also proven: sliding round a corner that is barely touched, quick but not instant acceleration when running.

**The principle carries over** to every genre: decide close calls in the player's favor. Tolerance at gates and landing zones,
smaller hitboxes for the player and larger ones for pickups, a grace window for parry and dodge, snapping to ledges.

**Pitfalls.** Clear the window on jumping, otherwise there is a double jump. Assign the jump speed, do not add it to the falling speed, or
the late jump comes out weak. Measure in simulation time, not in frames. In multiplayer the server must know the same rule.

**Check.** Automated: a jump at 50 ms after the edge works, at 200 ms it does not, and never twice.

## Hitstop

Video: 15:15, 15:22

**What it does.** The world stops for a few frames on impact. The brain reads that as force.

**Use when** hits, explosions, crashes or perfect timing have no weight.

**How**
- Light hit 30 to 60 ms, heavy 80 to 150 ms, a finishing blow or the player's death up to 250 ms, or slow motion for up to a second.
- Freeze completely or slow to 5 %. Let effects, sound, screen shake and UI run on in real time: the frozen figure in the
  flying sparks is what makes it work.
- Freezing only the two involved is gentler than stopping the world, and the only way in multiplayer.
- Keep recording inputs and carry them out afterwards.
- Keep it for what matters. With every small shot it becomes stutter; put in a minimum gap and do not add durations up.

**Pitfalls.** Global time scale also stops timers, music and network code. Being interrupted in the middle must reset the time scale
(pause menu, scene change). Physics after the freeze must not catch up. Flashes with it: respect photosensitivity, offer a
setting.

**Check.** Ten hits per second, pause during hitstop, scene change during hitstop.

## Secondary motion

Video: 15:40, 15:47

**What it does.** Hat, ears, hair, tail, cape, antenna, backpack follow later than the body and swing on after it stops.

**Use when** characters or vehicles move like a solid block.

**How**
- One damped spring per part: `v += (-k * x - c * v) * dt; x += v * dt`, driven by the acceleration of the attachment point. Frequency
  2 to 6 Hz (heavy things slower), damping ratio 0.2 to 0.5.
- Chains (tail, hair, cable): Verlet points with fixed distances, or the engine's spring-bone or dynamic-bone components.
- Limit the angle, and use simple spheres against passing through the body.
- For many or distant objects: calculate it in the vertex shader from the speed, or leave it out.
- Also works on UI, weapons in first-person view, hanging lamps and cargo.

**Pitfalls.** Springs explode with a long frame: fixed sub-steps, or limit `dt`. After teleporting, reset, or the hat flies across
the map. Too soft looks like rubber.

**Check.** Sudden stop, quick turn, 20 fps, respawn.

## How they work together

One landing, in order: input was buffered → touchdown → squash on the visual body → dust particles and footprint decal → low thud →
camera dips a little and springs back → ears and backpack follow. Each part is small; together they make the difference.
For impacts: flash (1 to 2 frames) → hitstop → sparks and debris → shake that decays → sound with varied pitch.
