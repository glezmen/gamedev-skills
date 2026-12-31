---
name: game-polish
description: >-
  Picks the right rendering, animation or game-feel technique when a game should look better, feel better or run
  smoother, in any engine (Unity, Three.js, Godot, Unreal, custom) and style. Knows 27 techniques, among them HDR
  lighting, soft shadows, AO, GI, PBR, normal maps, noise, subsurface scattering, decals, AI 3D models, instancing, wind,
  Gerstner waves, caustics, reflections, particles, tone mapping, color grading, bloom, fog, depth of field, rim light,
  camera damping, squash and stretch, coyote time, hitstop, secondary motion. Use it whenever a game, scene, water,
  vegetation, character, camera, jump or hit should be prettier, more realistic, atmospheric or juicy, or looks flat,
  plastic, dull or lifeless, even if no technique is named. Also for Hungarian requests: "legyen szebb a játék", "jobban
  nézzen ki", "élettelen", "lapos a kép", "műanyag", "merev a kamera", "nem jó érzés ugrani", "szebb víz". Not for game
  rules, balancing, ordinary bug fixes, websites or app UIs.
---

# Game polish: which technique, when, and in what order

People ask for polish by feeling ("it looks flat", "the jump feels bad"), not by technique. The job is to translate the
feeling into its cause, pick the few techniques that treat that cause, and add them in an order in which they do not
fight each other. A long list of effects is the usual failure: ten half-tuned effects look worse than three good ones and
cost the frame rate too.

Answer in the user's language. Keep the technique's English name beside the translation, because that is the search term.

## How to work

1. **Look before advising.** Take or ask for a picture (for feel: play it, or read the movement and camera code). Without a
   picture, read the lights, materials and post-processing settings, and say which statements are inferred. Find out the
   engine and version, the renderer, the weakest target device, the art style, and the frame-time budget. Read the
   project's own docs and search the code for effects that already exist; proposing something the game already has costs
   the user's trust. If it exists but looks bad, the task is tuning it. Three traps in a project with a history:
   - A flaw listed in a doc may be fixed since. Confirm it in the code or in a current picture.
   - A picture may be older than the last change to what it shows. Compare the dates, or take a new one.
   - The user may have rejected or postponed the idea before. Look for past decisions, and do not offer it as new.
2. **Name the cause.** Use the symptom table below. Say what in the picture or the code shows it.
3. **Pick 2 to 4 techniques per complaint, 6 at most in all**, ranked by visible gain against cost. Check four things for
   each: does it fit the art style; does the engine and target platform support it
   ([references/engines.md](references/engines.md)); is its prerequisite in place (see "Order"); and will it be **seen**
   at the game's usual camera distance and speed? Caustics are wasted on a plane at 500 m.
4. **Read the reference section** of each technique picked, before proposing numbers or writing code; only those sections
   and your engine's column, not every file. They hold starting values, cheaper substitutes and the pitfalls that usually
   spoil the effect.
5. **Agree or go.** For an open request ("make it prettier") show the short proposal below and let the user choose, since
   taste is theirs. For a concrete one ("add wind to the grass") just build it.
6. **Build one technique at a time, behind a switch**, with its tuning numbers in one place. Without a switch nobody can
   tell whether it helped, and the weak devices have no way out.
7. **Prove it.** Same camera, before and after, in several situations (noon, sunset, night, indoors, against the sun), plus
   the frame time on the weakest target. Check that the player can still read the scene: enemies, pickups, edges, UI. An
   effect that does not survive its before/after picture goes out again.

### Proposal format

| What is wrong | Technique | Why this one | Cost | Needs first |
|---|---|---|---|---|

Drop the last column if nothing is needed first. Say whether a cost is an estimate or measured. Follow the table with one
line on what to do first, and one line on what was deliberately left out and why. The second line saves the user from
asking about every other effect they have heard of.

## Symptom → technique

First choice in bold. Details: L = [lighting.md](references/lighting.md), S = [surfaces.md](references/surfaces.md),
N = [nature.md](references/nature.md), I = [image.md](references/image.md), F = [game-feel.md](references/game-feel.md).

### The picture

| What the user says or the picture shows | Reach for | Details |
|---|---|---|
| Milky, hazy, washed out | No new effect: bloom threshold and strength, then fog density, then the ambient level | I, L |
| Flat, no mood, every hour looks the same | **HDR lighting**, then color grading | L, I |
| Shade is black, or one uniform gray | **HDR lighting** (sky ambient), then global illumination | L |
| Things float above the ground; trees look pasted onto the grass | **Soft shadows** (do they cast at all?), then ambient occlusion | L |
| Shadow edges are jagged, hard or crawling | **Soft shadows** | L |
| Corners, crevices and piles have no depth | **Ambient occlusion** | L |
| Colored objects or lamps do not affect what is beside them | **Global illumination**, often faked with one local light | L |
| Character or enemy gets lost in the background | **Fresnel rim light**, then color grading of the background | L, I |
| Far away looks as crisp as near, no sense of scale | **Volumetric fog**; plain distance/height fog first | L |
| Light beams wanted: lighthouse, window, forest | **Volumetric fog**; a beam mesh is often enough | L |
| Placeholder shapes, boxes and capsules | **3D AI models** or an asset pack | S |
| Everything looks like the same plastic | Rule out bloom haze and strong white ambient first. Realistic: **PBR materials** (roughness variation) with HDR lighting. Low-poly: sky-colored ambient and **noise** as color variation per face or copy | S, L |
| Metal looks black or gray | **HDR lighting** (it has nothing to reflect), then PBR | L, S |
| Surfaces are smooth and dead close up | **Normal maps** | S |
| The texture's tiling shows; large areas are one color | **Procedural noise** | S |
| Leaves, skin, wax, snow or cloth look like cardboard against the light | **Subsurface scattering** (cheap version) | S |
| The world does not react: no tracks, no marks | **Decals**, plus particles at the moment of impact | S, N |
| Bare ground, needs grass, forest, crowd, debris | **GPU instancing** | N |
| Vegetation or flags stand frozen | **Vertex animation** | N |
| Water is a flat blue plane | **Gerstner waves** + foam, depth color, Fresnel reflection | N |
| Good water, but its ripples form parallel lines or a grid | **Procedural noise**: warp the phase, vary the strength in patches | S, N |
| The shoreline is a hard edge | Foam and depth fade (see **Gerstner waves**), a dark, smooth wet band on the sand (**PBR**) | N, S |
| Shallow water or a pool looks empty | **Caustics** | N |
| Calm water, wet floor or mirror shows no surroundings | **Planar reflections**; probe or SSR if that will do | N |
| The air is empty: fireflies, dust, snow, sparks, embers | **GPU particles** | N |
| Bright areas burn out to white, colors clip | **Tone mapping** and exposure | I |
| Assets from different sources do not belong together | **Color grading**, one light setup, one roughness range | I, S |
| Lamps, magic, neon, engines do not seem to glow | **Emissive bloom** | I |
| No focus in a cutscene, menu, photo mode, close-up | **Depth of field** | I |

### The feel

| What the user says or the code shows | Reach for | Details |
|---|---|---|
| Camera is stiff, robotic, nailed to the player | **Camera damping** | F |
| Camera or character jitters | Update order first, then **camera damping** made frame-rate independent | F |
| "I pressed jump and it didn't jump" | Check the ground test first, then **coyote time** + jump buffering | F |
| Jumps feel floaty | The jump arc: stronger gravity while falling (see **Coyote time**) | F |
| Landings feel weightless | **Squash and stretch**, dust particles, landing sound | F, N |
| Hits have no weight | **Hitstop**, with flash, sparks, shake and sound | F |
| Characters move like a solid block | **Secondary motion** | F |

### It runs badly

Polish on a stuttering game is wasted, so measure first. Thousands of draw calls for repeated objects: **GPU instancing**.
Per-object wind or sway computed on the CPU: **vertex animation**. Tens of thousands of CPU particles: **GPU particles**.
GPU-bound at full resolution: lower the resolution of ambient occlusion, fog, bloom and reflections, before removing them.

## Order

Later layers are tuned on top of earlier ones. Grading a scene whose lighting is still wrong means doing it twice.

0. **Budget:** count draw calls, materials and frame time. Fix what already breaks the budget, or there is no room for anything.
1. **Color pipeline:** linear color space, HDR (16-bit float) buffer, exposure, tone mapping. Bloom, HDR lighting and
   emissive materials all misbehave without it.
2. **Main light:** sun or key light, HDR environment, soft shadows.
3. **Grounding and depth:** ambient occlusion, global illumination or its fake, fog.
4. **Surfaces and shapes:** models, PBR, noise, normal maps, subsurface, decals.
5. **Life:** instanced vegetation, wind, water, particles.
6. **Final image:** color grading, bloom, rim light where needed, depth of field where it belongs.

Game feel is independent of all this and costs almost no GPU time. If only the look was asked about but the code shows a
concrete feel problem, mention it in one line: such a fix often brings more per hour of work than a rendering effect.

Usual best start for a plain-looking game: tone mapping + HDR environment + good shadows + distance fog. It changes every
pixel, and needs no new assets.

## Fit to the style

| Style | Works well | Usually wrong |
|---|---|---|
| Realistic | HDR lighting, PBR, GI, AO, normal maps, SSS, SSR | Strong rim light, heavy squash and stretch |
| Low-poly, flat-shaded | Sky-colored ambient, fog, soft shadows, tone mapping, grading, per-face color noise, wind, vertex-baked AO | Normal maps and detailed textures on facets; per-pixel rim light on flat normals (whole faces flicker) |
| Cartoon, cel | Rim light, squash and stretch, bloom on few things, stylized foam, stepped light | Photographic AO, film grading, PBR noise |
| Pixel art, 2D | 2D lights, bloom, particles, hitstop, coyote time, squash and stretch, parallax fog | Depth of field, sub-pixel camera damping without snapping |

## Things that go wrong most often

- **Effects used to hide a problem.** Bloom does not fix dull lighting, and grading does not fix wrong exposure.
- **Everything turned up.** Tune until the effect is clearly visible, then go back to about half. Judge by switching it off:
  if the picture gets poorer, it works.
- **Tone mapping or gamma applied twice** (engine and own shader), or color textures read as linear and data maps as sRGB.
- **Frame-rate dependent feel code:** a fixed share per frame behaves differently at 30 and 144 fps (formula under Camera damping).
- **Looks good in the editor only.** Check the built game on the real device, where HDR formats, shader variants and
  compute support can differ.
- **No way out for the player.** Motion blur, shake, hitstop flashes and depth of field need a setting; some people get
  sick or have photosensitive epilepsy.
- **Changed simulation.** Visual effects must not consume the gameplay's random stream or change its timing, otherwise
  replays, tests and multiplayer drift apart.

## All 27 techniques by running cost

- **None or nearly none:** tone mapping, color grading, Fresnel rim light, vertex animation, cheap subsurface scattering, camera
  damping, squash and stretch, coyote time, hitstop; anything baked (AO, GI); faked bounce light and beam meshes.
- **Low:** HDR lighting, PBR materials, normal maps (texture memory), decals (mind the count), caustics, secondary motion, bloom at
  reduced resolution, a few octaves of procedural noise.
- **Medium:** soft shadows (every caster is drawn again), screen-space ambient occlusion, Gerstner waves on a fine mesh, depth of
  field.
- **High:** real-time global illumination, volumetric fog, planar reflections (the scene is drawn again), screen-space subsurface
  scattering for skin.
- **Depends:** GPU instancing saves CPU, but its triangles still cost; GPU particles are cheap to move and expensive when they
  overlap on screen; 3D AI models cost clean-up work, not frame time.

The costs are classes for choosing, not measurements. Measure in the actual game before promising anything.

The list is a toolbox, not a fence. When the cause lies elsewhere, say so: missing anti-aliasing, sound, animation quality,
level of detail, screen shake, composition, or simply too many different colors. Sound in particular is half of every
impact.

The list comes from a video overview with an example of each technique; the reference sections give the time marks:
https://www.youtube.com/watch?v=YKhldkWFodg (add `&t=<seconds>s`). Offer the link when the user wants to see what an effect
looks like.
