# Vegetation, water and particles

Contents: GPU instancing · Vertex animation · Gerstner waves · Caustics · Planar reflections · GPU particles

## GPU instancing

Video: 7:39, 7:50

**What it does.** Draws thousands of copies of one mesh in one call: grass, trees, rocks, crowds, debris.

**Use when** the ground is bare and needs density, or when the profiler shows the CPU busy with draw calls for repeated objects.
**Does not help** if the GPU is the limit (too many triangles or overdraw), or if every object is different.

**How**
- One mesh and one material, with matrix, tint and random seed per instance. The seed also drives wind phase and variation.
- **Split into chunks.** A single large batch is always drawn whole, even behind the camera. Size them to the view distance: tens of
  meters on foot, hundreds to a thousand or more from the air. More chunks also cost CPU time, so measure both ways.
  Below some 100,000 triangles in all, one batch is fine.
- Levels of detail: full blade near, simple blade in the middle, only the ground's color far away. Reduce density with
  distance, and scale or dither instances in instead of popping them.
- Grass: geometry blades with few triangles often beat transparent cards, because overdraw is what costs. Tint the blade's root
  with the ground color and it melts into the terrain. Blend its normals toward the ground's normal for calm lighting.
- No shadow casting for grass; let it receive. Trees do cast, with their simplest shape.
- Placement from a fixed seed, with density from noise plus slope, height and road masks. Even distribution looks artificial:
  make clumps and clearings.

**Pitfalls.** Culling by the original bounding box: set bounds for the whole chunk. Rebuilding all matrices each frame on the CPU
eats the gain. Pathways and enemies must stay visible in tall grass.

**Check.** Draw calls and frame time before and after, and a low camera looking through a lot of grass.

## Vertex animation

Video: 8:09, 8:15

**What it does.** Bends vegetation, flags and cables in the vertex shader; no bones, no CPU.

**Use when** nature stands still. One of the best ratios of effect to cost there is.

**How**
- `offset = windDir * bend * (slow sway + small fast flutter)`. `bend` is 0 at the root and grows with height squared, or comes from a
  painted vertex color.
- Phase from world position, so neighbors move alike but not identically. Add gusts with a noise texture scrolling in the
  wind's direction: waves running over a meadow.
- Slow sway 0.2 to 0.5 Hz for trees, about 1 Hz for grass; flutter 3 to 6 Hz with a small amplitude. Large things move slowly.
- One global wind (direction, strength) for grass, trees, smoke, flags, water and sound. That shared wind is what makes it
  convincing.
- Player pushes grass aside: pass position and radius to the shader.
- The same trick animates fish, birds, butterflies and jellyfish. For complex motion, bake the animation into a texture.

**Pitfalls.** The shadow and depth passes need the same displacement, or shadows stand still. Bending by shifting alone stretches
the stem: lower the tip a little as it leans. Temporal anti-aliasing needs motion vectors. Enlarge the bounds. Collision
stays where the unbent mesh is.

**Check.** Calm, breeze and storm; look at the shadow; look at one tree for ten seconds for an obvious loop.

## Gerstner waves

Video: 8:41, 8:52

**What it does.** Waves with pointed crests and wide troughs, because points move in circles instead of only up and down.

**Use when** open water matters: sea, large lake, boats. **Not** for ponds, puddles and streams (scrolling normal maps are enough). For
a realistic open ocean, spectrum-based (FFT) water is the next step.

**How**, for each wave with direction D, wavelength λ, amplitude A
```
k = 2π/λ;  c = sqrt(9.81/k);  f = k * (dot(D, pos.xz) - c * t)
pos.xz += D * (Q * A * cos(f));   pos.y += A * sin(f)
```
- 3 to 6 waves; wavelengths not multiples of each other, directions within about ±40° of the wind.
- The sum of `Q * k * A` over all waves must stay below 1, otherwise crests fold into loops.
- Calculate normals from the derivatives; add small ripples by normal map.
- **Most of the look comes from the rest:** color by depth (light and clear at the shore, dark in the deep), Fresnel (reflects at low
  angles, transparent from above), sun glitter, and **foam** on crests and where depth to the ground is small.
- Reduce amplitude toward the shore and with distance.

**Pitfalls.** Boats and swimmers need the same function on the CPU with the same clock. Because points also move sideways, the
height at a place takes 2 to 4 correction steps. Large triangles swallow short waves: finer mesh near the camera, and snap a
moving grid to its cell size. Visible repetition from above: more directions, noise in the foam.

**Check.** From the beach, from a boat, from high up. An object floating on the water neither sinks nor hovers.

## Caustics

Video: 9:02, 9:07

**What it does.** The moving net of light on the bottom of shallow water.

**Use when** the bed is visible: beach, pool, stream, underwater level. **Pointless** in deep or murky water.

**How**
- One tiling caustics texture sampled twice, at different scale and scrolling in different directions, combined with `min()`: the net
  stays sharp and seems alive.
- Project along the sun's direction in world space onto everything below the surface, not only onto the ground. If the water
  shader already reads the scene's depth and color, add the net there: rebuild the bed's position from the depth, and no
  other material has to change.
- Multiply by sunlight and its shadow, fade with depth (gone at about 5 to 10 m) and right at the shoreline.
- A slight offset of red and blue gives a hint of dispersion.
- The same pattern, reflected up onto a hull, a bridge or a cave ceiling, is a cheap and strong effect.

**Pitfalls.** From high up the net is finer than a pixel and flickers: fade it with camera distance. Caustics in the shade or at night give the trick away. Too bright and too fast looks like a disco.

**Check.** Walk from the shore to deep water; pass through the shadow of a pier.

## Planar reflections

Video: 9:27, 9:31

**What it does.** Draws the scene again from a mirrored camera: an exact reflection for one flat surface.

**Use when** a calm lake, wet floor or mirror is a centerpiece. **First ask whether something cheaper is enough:**

| Method | Good at | Weak at |
|---|---|---|
| Environment map / reflection probe | Rough or wavy surfaces, almost free | Position is only approximate |
| Screen-space reflections (SSR) | Many surfaces of any orientation | Missing what is off-screen or hidden |
| Planar | One perfectly flat surface | Draws the scene a second time |
| Ray tracing | Everything | Strong hardware only |

**How.** Half resolution; only important layers (terrain, buildings, sky; no grass or particles); simpler levels of detail; no extra
shadows. Clip at the water plane with an oblique near plane, otherwise things under water appear in the mirror. Distort the
lookup with the wave normals, blend by Fresnel. Switch it off when the surface is not visible.

**Pitfalls.** Several water heights mean several cameras. Strong waves break the illusion: use a probe there. Post effects belong
on the final picture only, not on the reflection too.

**Check.** An object standing in the water must meet its reflection exactly at the waterline.

## GPU particles

Video: 9:45, 9:56 (fireflies)

**What it does.** Moves tens or hundreds of thousands of small things on the graphics card.

**Use when** the air should be alive: fireflies, dust in the light, snow, rain, embers, spray, magic.
**Not needed** below a thousand or two; the normal particle system will do. Particles that decide something in the game stay on the CPU.

**How**
- **Stateless** is simplest: position as a function of seed and time in the vertex shader. Enough for fireflies, dust, snow and
  rain; wrap positions in a box that travels with the camera. No compute support needed.
- **Compute-based** when particles must remember something: collisions, flow fields, attraction.
- Fireflies: slow noise drift, blinking with its own phase per seed, emissive color above 1 plus bloom, and a few real lights at
  most.
- Soft particles: fade where they cut into geometry. Vary size, brightness and speed.

**Cost.** Usually not the number but the **overdraw**: a few large smoke clouds in front of the camera cost more than 100,000 dots. Keep
particles small, few layers, lower resolution for smoke.

**Pitfalls.** Transparent sorting: additive needs none. Bounds that are too small make the whole effect vanish at the edge of the
picture. The Web and older phones may lack compute: have the stateless version.

**Check.** The camera inside the cloud (worst case), and the frame time there.
