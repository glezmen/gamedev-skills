# Models and surfaces

Contents: 3D AI models · PBR materials · Normal maps · Procedural noise · Subsurface scattering · Decals

## 3D AI models

Video: 2:20, 2:41 (Tripo)

**What it does.** Turns text or a picture into a textured mesh. Tripo is the tool in the video; Meshy, Rodin, Hunyuan3D and
others do the same job. The field changes monthly, so check the current state instead of relying on memory.

**Use when** placeholders have to go and there is neither an artist nor a fitting asset pack.
**Good for** props, rocks, statues, plants, background figures. **Weak at** exact mechanical shapes, parts that must move
separately, clean topology for facial animation, and a matching set of many pieces.

**Compare first:** a CC0 or bought asset pack is often faster and more consistent. In low-poly games, models built in code or by
hand from simple shapes can look more deliberate than generated ones.

**How**
1. Fix the style first: one reference picture, one palette, one triangle budget. Use the same prompt frame for every asset.
2. Picture to 3D gives more control than text to 3D. Neutral light, plain background, a three-quarter view.
3. Clean up every model: scale in meters, pivot at the base, facing direction, triangle count (remesh or decimate), levels of
   detail, a simple collision shape. Generated meshes tend to be dense and to have light baked into the texture.
4. Put it into the game's own material, map its colors to the game's palette, and look at it beside the existing assets.
5. Moving parts (doors, propellers, wheels) must be separate objects; generate or cut them separately.

**Before using any service.** It means uploading pictures to a third party, usually with an account and a price: ask the user
first. Check the license of the chosen plan for commercial use, and whether the store requires AI content to be declared
(Steam's content survey asks about it).

**Check.** Turntable beside an old asset in game lighting; wireframe; triangle count; silhouette at the usual game distance.

## PBR materials

Video: 3:26, 3:29

**What it does.** Describes a surface by base color, roughness and metalness, so that it looks right in any light.

**Use when** everything looks like the same plastic, or materials only work at one time of day.
**Needs** HDR lighting: without surroundings to reflect, metals are black and roughness hardly shows.

**How**
- **Roughness is what the eye reads.** Vary it: worn edges smoother, dust rougher, wet areas 0.05 to 0.2, cloth 0.8 to 1.
- Metalness is 0 or 1; values between only at transitions such as rust or dirt.
- Base color without painted light or shadow. Avoid pure black and pure white: roughly 30 to 240 in sRGB.
- Color maps (base color, emission) are sRGB; roughness, metalness, AO and normals are linear data.
- Pack roughness, metalness and AO into the channels of one texture.
- Low-poly does not need textures: one roughness and metalness value per material already separates wood, metal, glass and
  paint. Clear coat suits car or aircraft paint.

**Pitfalls.** Mixed asset sources with different roughness conventions (smoothness = 1 − roughness). Wrong color space: too pale
or too dark. Too many unique materials break batching; use atlases or per-instance values.

**Check.** The same object at noon, at sunset and at night, beside a gray sphere.

## Normal maps

Video: 4:44, 5:18

**What it does.** Gives light the impression of bumps, seams and grain without extra triangles.

**Use when** surfaces look dead at close range and the style wants detail. **Not** for flat-shaded low-poly, for what is only ever
seen from afar, or for relief large enough to show in the silhouette, which needs geometry.

**How.** Bake from a high-detail model, derive from a height map, or use tiling detail maps on top of a large one. Strength 0.5
to 1. Two maps scrolling against each other make small water ripples.

**Pitfalls**
- **Green channel.** OpenGL style (Y+): Unity, Godot, Three.js, glTF. DirectX style (Y−): Unreal. The wrong one makes bumps look
  like dents: flip the green channel.
- Import as normal map or linear data, never as sRGB.
- Glitter and shimmer at a distance: use mipmaps, fade the strength with distance, raise roughness as the detail vanishes.
- Tangents missing or mirrored: visible seams.

**Check.** Move a light around the object; bumps must light up on the side facing the light.

## Procedural noise

Video: 5:38, 5:53

**What it does.** Breaks up repetition and flat color with calculated irregularity.

**Use when** tiling shows, terrain is one green, or many copies look identical.

**How**
- Multiply base color by 0.85 to 1.15 with **two very different scales**: patches of 5 to 20 m, and regions of 50 to 200 m. The large
  scale removes the visible grid. Shift hue slightly too (dry grass, moss), not only brightness.
- Drive roughness and blend masks (moss on top, dirt below, snow by slope and height) with the same noise.
- World-space or triplanar coordinates avoid UV seams on terrain and rocks.
- Low-poly: vary color per face or per instance instead of per pixel; it keeps the style and costs nothing.
- Per instance: small random scale, rotation and tint hide that ten trees are the same tree.

**Pitfalls.** Many octaves in a full-screen shader are expensive: use a small tiling noise texture. Far from the origin, precision
runs out and patterns swim: use camera-relative or wrapped coordinates. Fine noise flickers in the distance: fade it.
Take random numbers from their own stream, not from the gameplay's.

**Check.** A high aerial view for tiling, a close view for blur, a camera flight for flicker.

## Subsurface scattering

Video: 6:31, 6:45

**What it does.** Light enters, spreads and comes out elsewhere: glowing leaves against the sun, soft skin, wax, snow, milk.

**Use when** thin or soft things look like painted cardboard, above all when lit from behind.

**How**, from cheap to expensive
1. **Wrap lighting:** `saturate((dot(N,L) + w) / (1 + w))`, w from 0.2 to 0.5. Soft terminator for skin, snow, clouds.
2. **Back-lit translucency:** `pow(saturate(dot(V, -normalize(L + N * d))), p) * thickness * color`, d about 0.2, p from 2 to 8. For
   leaves, ears, sails. The color is more saturated than the surface: yellow-green for leaves, red for skin.
3. **Screen-space or profile-based** scattering of the engine: only for realistic faces in close-up.

Nearly every game gets by with 1 and 2.

**Pitfalls.** Without shadow, leaves glow behind a wall too: multiply by the sun's shadow. Too much makes everything look like
rubber or jelly. Thickness from a map or vertex color, otherwise the trunk glows like the leaf.

**Check.** Circle a tree with a low sun: it should light up against the sun and be calm with the sun behind you.

## Decals

Video: 6:53, 6:58

**What it does.** Lays a texture over existing surfaces: footprints, tire tracks, scorch marks, blood, dirt, road markings, posters.

**Use when** the world does not react to the player, or large surfaces need local detail without new textures.

**How**
- **Projected decal** (engine feature) on uneven ground; **simple quad** just above flat ground; **trail mesh** for tire tracks and skis.
- Use a pool with a fixed maximum (for example 100 to 300). Recycle the oldest, and fade out over a few seconds instead of popping.
- Rotate and scale at random; have 3 to 4 variants. Change roughness and normal too: a wet or burnt spot is more than a dark color.
- Combine with particles and sound at the moment of impact; the decal is what remains.

**Pitfalls.** Z-fighting on quads: depth offset. Stretched on steep faces: fade by the angle to the projection. Decals on moving
characters: restrict by layer. Large overlapping decals cost fill rate on phones.

**Check.** Edges, stairs and slopes; fire a lot of them and watch count and frame time.
