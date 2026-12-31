# What the engines bring along

Checked against the official documentation at the end of December 2026: Unity 6.7, Three.js r188, Godot 4 (stable docs). The
Unreal column is from general knowledge of version 5 and was not checked. Engines change quickly, so **before relying on an
entry, look at the installed version and its documentation**, above all for names of classes and settings. Read only your engine's column.
Three.js changes: https://github.com/mrdoob/three.js/wiki/Migration-Guide

"own" = not built in; write it yourself or use an add-on.

| Technique | Unity URP | Three.js | Godot 4 | Unreal 5 |
|---|---|---|---|---|
| HDR lighting | Skybox as ambient source, reflection probes, Adaptive Probe Volumes | `HDRLoader` (before: `RGBELoader`) → `scene.environment` | WorldEnvironment with Sky | Sky Light, HDRI Backdrop |
| Soft shadows | Soft Shadows + cascades; no PCSS | `PCFShadowMap` (soft since `PCFSoftShadowMap` was deprecated), VSM, CSM add-on, `SunLight` add-on with cascades | Light size > 0 gives PCSS; for the sun in Forward+ only | Virtual Shadow Maps |
| Ambient occlusion | GTAO (since 6.7, default of the Volume override) or SSAO; check the mode on an existing renderer feature | `GTAONode`, `SSAONode` (WebGPU only since r188) | SSAO; not in Mobile | Lumen, SSAO |
| Global illumination | Baked, probe volumes, Surface Cache GI (6.7; needs compute, not on the Web) | `SSGINode` (WebGPU), `LightProbeGrid`, lightmaps from Blender | LightmapGI everywhere; SDFGI, VoxelGI, SSIL in Forward+ only | Lumen |
| Rim light | Shader Graph: Fresnel node | `onBeforeCompile` or TSL | Material property "Rim" | Material: Fresnel |
| Volumetric fog | Only distance fog in 6.7; shafts and volumes: own (17.7 holds a disabled volumetric fog, so check newer versions) | `FogExp2`, `GodraysNode`, `VolumeNodeMaterial` | Forward+ only; depth and height fog everywhere | Exponential Height Fog, volumetric |
| PBR, normal maps | Lit | `MeshStandardMaterial`, `MeshPhysicalMaterial` | StandardMaterial3D | Standard material; normal maps Y− |
| Subsurface | Own in the shader (built-in in HDRP) | `MeshSSSNodeMaterial`, `transmission` | Forward+ only; "Backlight" for leaves | Subsurface, Two Sided Foliage |
| Decals | Decal Renderer Feature, opaque receivers only | `DecalGeometry` | Decal node, limits per surface outside Forward+ | Decal Actor |
| Instancing | GPU Resident Drawer, `RenderMeshIndirect` | `InstancedMesh`, `BatchedMesh` | MultiMeshInstance3D | Foliage tool, HISM, Nanite |
| Vertex animation | Shader Graph, vertex stage | `onBeforeCompile` or TSL `positionNode` | `vertex()` in the shader | World Position Offset |
| Gerstner water, caustics | Own (HDRP has a water system) | `Water` / `WaterMesh` as a base, otherwise own | Own | Water plug-in |
| Planar reflections | Own mirrored camera; SSR built in (not on WebGL) | `Reflector` (WebGL), TSL `reflector()` and `SSRNode` (WebGPU) | Own, with a SubViewport; SSR in Forward+ | Planar Reflection actor, Lumen |
| GPU particles | VFX Graph (needs compute), Particle System on the CPU | Points with own shader, TSL compute | GPUParticles3D | Niagara |
| Tone mapping | Neutral, ACES, AgX (from 6.7) | `NeutralToneMapping`, `AgXToneMapping`, `ACESFilmicToneMapping` | Reinhard, Filmic, ACES, AgX | Filmic (ACES-like) |
| Color grading | Volume overrides, LUT | `Lut3DNode`, `LUTPass` | Adjustments with color correction | Post Process Volume |
| Bloom | Bloom override | `BloomNode`, `UnrealBloomPass` | Glow | Bloom |
| Depth of field | Gaussian, Bokeh | `DepthOfFieldNode`, `BokehPass` | CameraAttributes; not in Compatibility | Cine Camera |
| Camera damping | Cinemachine, `SmoothDamp` | `MathUtils.damp`, `damping` in the controls | Own; `position_smoothing` in Camera2D | Spring Arm: Camera Lag |
| Hitstop | `Time.timeScale` + unscaled time | Own clock | `Engine.time_scale` | Global or Custom Time Dilation |
| Secondary motion | Animation Rigging, add-ons | Own, VRM spring bones | SpringBoneSimulator3D | AnimDynamics, Spring Controller |

Coyote time and squash and stretch are a few lines of own code in every engine.

## Platform limits to know before proposing

- **Browser.** WebGL 2 has no compute: no compute particles, no Surface Cache GI, no SSR in Unity. Godot uses only the Compatibility
  renderer there: no volumetric fog, SDFGI, SSR or depth of field. Three.js offers the most with `WebGPURenderer`; check what is
  left in its WebGL 2 fallback.
- **Three.js post effects** exist twice: `...Pass` for `WebGLRenderer` with `EffectComposer`, `...Node` for `WebGPURenderer` with
  `RenderPipeline` (called `PostProcessing` before). They cannot be mixed. With a composer, tone mapping belongs in `OutputPass`
  at the end. Without it the result depends on the last pass, so read that pass before claiming that tone mapping is missing.
- **Three.js anti-aliasing:** `antialias: true` does not reach the composer's own buffers. Give it a render target with `samples: 4`, or add
  an SMAA or FXAA pass.
- **Three.js r188 removed** `GTAOPass`, `SSAOPass`, `SAOPass`, `SSRPass`, `TAARenderPass` and `Water2` from the WebGL side. For screen-space
  AO or SSR, move to `WebGPURenderer`, stay on an older release, or bake. Tutorials older than that no longer work as written;
  the migration guide in the three.js wiki lists every change. `SSSNode` means screen-space *shadows*, not subsurface scattering.
- **Phones.** Every full-screen pass costs memory bandwidth, battery and heat. Keep to: baked light, one shadow map, tone mapping and
  grading in a single pass, cheap bloom, distance fog. Screen-space AO, SSR, volumetric fog and planar reflections only on strong
  devices, and at half resolution. Measure after ten minutes, when the device is hot.
- **Handheld PCs and integrated graphics.** Resolution is the best lever: internal resolution or half-resolution effects first.
- **VR.** No depth of field, motion blur, shake, forced camera movement or hitstop of the head; every effect is drawn for two eyes.

## Quality levels

| Level | Contains |
|---|---|
| Low | Tone mapping, grading, distance fog, one shadow map or blobs, wind, all game-feel techniques |
| Medium | + cascades, soft shadows, half-resolution AO, bloom, denser vegetation, probes for reflections |
| High | + full AO, SSR or planar, volumetric fog, real-time GI, dense particles |

The art direction has to work at Low; High adds richness, but no information the player needs.
