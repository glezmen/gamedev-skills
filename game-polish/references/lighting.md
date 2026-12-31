# Lighting and atmosphere

Contents: HDR lighting · Soft shadows · Ambient occlusion · Global illumination · Fresnel rim light · Volumetric fog

All numbers are starting values to tune by eye. "Video" gives the time marks in the overview linked from SKILL.md.

## HDR lighting (image-based / environment lighting)

Video: 0:53, 1:14

**What it does.** A 360° high-dynamic-range picture, or a procedural sky, lights the scene from every direction. Shade gets
the sky's blue, undersides get the ground's color, metals get something to reflect. Changing the environment changes the
whole mood at once.

**Use when** shade is black or uniform gray, metals look dead, or the game needs times of day or biomes with their own mood.
**Not needed** in unlit, pixel-art or purely cel-shaded games.

**How**
- Convert the panorama to a prefiltered environment map (engines do this), use it for diffuse ambient and for reflections.
- Make the directional light agree with the sky: same direction, similar color. If the HDRI contains the sun and there is
  also a directional light, the sun counts twice; paint the sun out of the HDRI or lower the light.
- Balance: a white surface in the sun is about 4 to 8 times as bright as the same surface in the shade on a clear day, and nearly
  equal when overcast. This ratio is the mood. Compare the **surfaces**, not the lights' intensity numbers, whose units differ
  between engines (in Three.js a sun of about 3 is a normal start, and 1 is dim).
- Day cycle: a procedural sky, updated in steps over several frames, or a blend of two to four fixed environments.
- Cheap substitute: hemisphere light (sky color / ground color), or nine spherical-harmonics colors per frame. For flat-shaded
  low-poly that is almost indistinguishable from the full thing.

**Pitfalls.** Indoors and in caves the sky must be hidden (local probes, or a darkness factor), otherwise the walls glow blue.
A visible low-resolution background: use a separate sharp sky for display. HDRI licenses differ; CC0 sources exist.

**Check.** Put a gray, a white and a chrome sphere into the scene: the gray one must show light, shade and sky tint, and
the chrome one the surroundings.

## Soft shadows

Video: 1:18, 1:24

**What it does.** Ties objects to the ground and gives shadows a believable edge instead of a staircase. Only the contact-hardening
kind (4 below) also gets softer with distance from the caster; ordinary filtering has the same softness everywhere.

**Use when** things seem to float, or shadow edges are jagged or flicker.

**How**, from cheap to expensive
1. Blob or projected disc under characters: fine for mobile and stylized games, and it helps the player judge a jump.
2. Shadow map with PCF filtering: the standard.
3. Cascades (2 to 4) for outdoor scenes, so near shadows stay sharp while far ones exist at all.
4. PCSS or contact-hardening: penumbra grows with distance. More samples; high quality level only.

**Settings that matter more than the filter.** Fit the shadow camera tightly round what is seen, since resolution per meter
decides quality. Snap the shadow camera to whole texels, or the edges crawl when the camera moves. Raise bias only until
the stripes (acne) vanish; too much detaches the shadow from its object. Fade the shadow out at the end of its range.

**Cost.** Every caster is drawn again per cascade. Leave out grass and small debris, update far cascades every second frame,
bake static shadows where the sun does not move. **Trees should cast,** because their shadow is what plants them in the
landscape: draw their simplest level of detail into the shadow map. Custom instanced drawing often skips the shadow pass
altogether, so check whether they are in it.

**Check.** Move the camera slowly: no crawling. Look at contact points: no light gap. Low sun: long shadows are not cut off.

## Ambient occlusion

Video: 1:39, 1:54

**What it does.** Darkens corners, crevices and contact areas, so shapes separate from each other.

**Use when** interiors, rocks, buildings or piles of objects look like one mass.

**How**
- Static or low-poly assets: **bake it** into vertex colors or a texture. Free at run time and free of noise.
- Dynamic scenes: screen-space AO; prefer the ground-truth variant (GTAO) over older SSAO if the engine has it.
- Radius in world units, tied to the scene: about 0.3 to 1 m for characters and rooms, several meters for terrain.
- Half resolution plus a depth-aware blur is normally enough. Fade it out with distance.

**Pitfalls.** AO should darken **ambient** light only. Multiplied over the final picture it dirties sunlit walls, lamps and
fog; that is the well-known "dark halo" look. Apply it before fog and transparent objects. Do not stack strong baked and
strong screen-space AO.

**Check.** Show the AO buffer alone: white on open surfaces, soft gray in creases, no halos around foreground objects.

## Global illumination

Video: 11:22, 11:34 (red light on a boat)

**What it does.** Light bounces and carries color: a red lantern tints the boat, a sunlit meadow tints the wall beside it.

**Use when** colored lights or large colored surfaces visibly fail to affect their neighbors, or interiors lit through a
window are black.

**Choose by how much moves**

| Scene | Use |
|---|---|
| Static world, static light | Baked lightmaps, plus probes for moving objects |
| Static world, changing light | Probe grids with several baked states to blend, or real-time GI |
| Everything moves, strong hardware | The engine's real-time GI (Lumen, SDFGI, Surface Cache), or screen-space GI |
| Weak device, or one or two spots only | **Fake it:** a small shadowless light in the bounce color, or ground color in the hemisphere light |

The fake covers most stylized games. The lantern example is one point light with a short range and a warm color.

**Pitfalls.** Screen-space GI loses light when its source leaves the picture. Light leaks through thin walls; make walls
thicker than the probe or voxel spacing. Full-strength bounce from saturated ground paints everything green; reduce its
saturation to a half or less.

**Check.** Move a strongly colored object beside a white wall. Turn the light off: the bounce must go too.

## Fresnel rim light

Video: 11:51, 11:55

**What it does.** A bright edge where the surface turns away from the camera; it lifts the figure off the background.

**Use when** characters, enemies or pickups get lost, especially in dark or busy scenes. It is a readability tool first.

**How.** `rim = pow(1 - saturate(dot(N, V)), p) * strength`, with p from 2 (wide) to 5 (thin). Multiply by a direction term, for
example `saturate(dot(N, L_back))`, so that it appears on the side of the back light; an equal glow all round looks like a
sticker. Take the color from the sky or the key light. Use separate colors for friend, enemy and item only if the design
wants that.

**Pitfalls.** On flat-shaded models N is constant per face, so whole faces flash as they turn: use smoothed normals just for
the rim, or detect the edge in the depth buffer. Large flat surfaces (floors) light up at low angles: limit the effect to
characters. In shadow, reduce it. On realistic scenes a real back light is the better tool.

**Check.** Squint at a small, desaturated screenshot: can the figure still be found at once?

## Volumetric fog

Video: 12:55, 13:01 (lighthouse)

**What it does.** Mist that light passes through: beams, glow around lamps, distance that fades.

**Take the cheapest step that gives the picture**
1. **Distance and height fog.** Nearly free, and the largest gain in sense of scale. Its color must match the sky at the
   horizon; tint it warmer toward the sun.
2. **Beam mesh:** a cone or a few planes, additive, faded at the edges with Fresnel, along the length, and where it meets
   geometry (depth fade). Perfect for a lighthouse, headlights, windows.
3. **Screen-space light shafts:** radial blur from the sun's position. Only while the sun is near the picture.
4. **Ray-marched or froxel fog:** real shafts with shadows in them. Half or quarter resolution, jitter with blue noise,
   temporal filtering.

**Pitfalls.** Fog hides enemies and goals; agree on a minimum visible distance with the game design. Transparent objects and
particles need fog too, or they shine through it. Banding in dark gradients: add dithering. Without temporal filtering the
ray-marched version shows noise.

**Check.** Pan across the light: beams stay attached. Look at the horizon: no line between fog and sky.
