# Final image

Contents: Tone mapping · Color grading · Emissive bloom · Depth of field · Order of the passes

## Order of the passes

HDR scene → AO/GI/reflections → fog → transparent objects → exposure → depth of field, motion blur → bloom → HDR grading (white balance,
contrast, lift/gamma/gain) → tone mapping → LDR grading (LUT made for screen colors) → film grain, vignette → sRGB → UI.

Engines differ in where grading sits. Unity URP, for example, grades before tone mapping in its High Dynamic Range mode and after it
in Low Dynamic Range mode. Look it up, since the same numbers give different pictures. Anti-aliasing sits either in the scene (MSAA), before the lens effects (temporal), or after tone
mapping (FXAA, SMAA). The UI comes last, so that neither tone mapping nor bloom touches it.

## Tone mapping

Video: 10:19, 10:30

**What it does.** Fits the scene's unlimited brightness into what a screen can show, without burning out.

**Use when** sun, sky or lamps turn into white patches, or colors clip. It is the base for HDR lighting, bloom and emissive materials,
so it comes **first**.

**Which curve**

| Curve | Character | Suits |
|---|---|---|
| Neutral (Khronos or the engine's own) | Keeps hues and base colors | Stylized, low-poly, brand colors |
| AgX | Soft highlights, bright colors fade to white gracefully | Strong lights, sunsets, neon, realism |
| ACES | Contrasty, cinematic, shifts hues, darker | Dramatic, realistic |
| Reinhard | Flat, harmless | Fallback |

**How.** Render into a 16-bit float buffer. Set exposure first, with a gray sphere in sunlight landing at mid-gray, then choose the curve,
then adjust lights. With automatic exposure, limit its range and speed.

**Pitfalls.** Applied twice (renderer setting plus own pass): dull, grayish. After switching curves everything must be retuned, so
decide early. Hand-picked colors look different after it; judge colors in the game, not in the color picker.

**Check.** Look into the sun, at a white wall and into a dark corner; all three keep some detail.

## Color grading

Video: 10:41, 10:50 (with a tuning panel)

**What it does.** Gives the whole picture one mood and ties assets from different sources together.

**Use when** exposure and lighting are right but the picture lacks character, or places and times of day should feel different.

**How**
- **Build a tuning panel.** Sliders live in the running game, an on/off switch for comparison, and a button that exports the values.
  Trying values by rebuilding takes hours; with sliders it takes minutes, and the user can do it to their own taste.
- Order: white balance → contrast → shadows/midtones/highlights → saturation. Exposure belongs to tone mapping and is settled
  before grading starts.
- Proven start: shadows slightly cool, highlights slightly warm, contrast +5 to +15 %, saturation −10 to +10 %.
- One preset per place, time or state (danger, dream, victory), blended over 1 to 3 seconds.
- A finished look can be baked into a lookup texture (LUT, 32³), which costs next to nothing.

**Pitfalls.** Crushed blacks hide enemies. Saturation above about +20 % makes greens poisonous. A grade tuned on one scene ruins the
others. Team and warning colors must stay distinguishable, also with color blindness.

**Check.** At least four very different scenes side by side with the same preset, and on a second screen.

## Emissive bloom

Video: 12:20, 12:29

**What it does.** Light from bright things spills over their edges, so the eye takes them for glowing.

**Use when** lamps, neon, lava, magic, engines, stars or fireflies look like painted color.

**How**
- Emissive color well above 1 (2 to 10) in the HDR buffer; bloom threshold about 1, counted **after exposure** (scale it if the engine
  applies exposure later). Then only what really glows blooms.
- Blur over a chain of smaller and smaller pictures (5 to 7 levels): wide, soft and cheap.
- Strength: the blurred light should add about 5 to 30 % of the source's brightness around it. The slider's scale differs by engine;
  read how it is multiplied. Three.js' `UnrealBloomPass` is strong: begin at 0.1 to 0.3.
- **Compare the sky, sunlit white and snow with the threshold** before anything else. If they lie above it, the whole picture blooms.
- A lamp should also light its surroundings: pair it with a small real light.

**Pitfalls.** Threshold too low: milky haze over the whole picture. Single very bright pixels flicker: limit brightness on the first
downsample. White walls and snow in sunlight glow: lower the light or raise the threshold; exposure helps only if the engine applies it
before bloom. Without an HDR buffer there is no difference between "white" and "glowing".

**Check.** Bloom off and on: only the light sources may differ. Move slowly past fine bright details: no flicker.

## Depth of field

Video: 13:27, 13:38

**What it does.** Sharp subject, blurred rest: directs the eye and gives a photographic or miniature look.

**Use when** the game directs the view: cutscene, dialogue, menu, model viewer, photo mode, death or victory shot, isometric miniature
look. **Avoid in normal fast play:** the player looks where they want, not where the blur allows, and distant targets
vanish. A very light blur of the far background is the most that works.

**How.** Focus on the subject, not on the picture's center, and let focus distance follow with damping (0.2 to 0.5 s). Blur at half
resolution. Fade the effect in and out.

**Pitfalls.** Sharp foreground bleeding into the blurred background: use an implementation that separates near and far. Transparent
objects and particles write no depth and get the blur of what is behind them. Text in the world becomes unreadable.

**Check.** Hair, fences and leaves in front of a distant background; offer a setting to turn it off.
