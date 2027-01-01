# Recording: a library of clean clips

Contents: Three ways · The recorder · Even motion · One scene, one clip · What to switch off · Cameras · Portrait ·
Light and weather · Sound · By hand · The library · What did not work

Good footage decides more than the editing. Record first, widely; choose afterwards.

## Three ways

| Way | When | Strength |
|---|---|---|
| **Scripted scenes in the engine**: place, time, weather, a scripted pilot or player, a scripted camera | An agent does the work, or the game changes often | Every clip can be recorded again after an update, in any size and language |
| **Replays**: the game's own replay or recorded input, filmed with a free camera | The game has one | Real play, several views of the same moment |
| **Played by a person**, recorded with a screen recorder | Fights, reactions, humor; no recorder possible | Looks alive |

Mix them if possible. Scripted play looks perfect but a little dead; let the scripted player correct, swerve, react.

## The recorder

Use what the engine has: Godot `--write-movie` with `--fixed-fps 60`, Unity a small component with
`Time.captureDeltaTime = 1f / 60f` or the Recorder package, Unreal the Movie Render Queue, browser games a step function
and screenshots. Commands and traps: `references/capture.md` of the skill `game-verify`, if installed. Otherwise look
them up for the installed version.

- **Fixed 60 frames per second** of game time, no matter how long a frame takes to compute. The film gets the same rate.
- Record in the final size or larger, at the **highest settings**, also those too slow for play: anti-aliasing, view
  distance, shadows.
- Write frames directly into ffmpeg, nearly lossless (H.264 CRF 12 or lower) and with the color space marked.
- Use a fresh save in memory or a copy. Never the player's own save.
- Muted for the loudspeaker, in a window that does not take the focus, or without one.

## Even motion

The most frequent fault of home-made recorders: the hero jumps by a few pixels now and then, the background does not.
Two causes, both in the recorder:

1. **The clock.** Something still counts real time, so a slow frame advances the game further. Every frame must be
   exactly 1/60 s, for physics, animation, particles, camera and effects that use unscaled time.
2. **The camera looks at the wrong position.** Physics runs in steps, the picture shows a position between two of them.
   The camera must follow the *drawn* position, not the physics one.

Measure it: log the hero's position in the picture for every frame and compare each step with the median of its
neighbors. More than about 1.5 pixels at 1080p can be seen. Small camera shakes of the game ("impact" effects) also look
like a fault in a slow shot; switch them off there.

## One scene, one clip

- 6 to 10 seconds, with the decisive moment in the middle and a second of run-up. Write down at which second it happens;
  the edit needs it (`moment`).
- **Every scene starts clean:** weather, drops on the lens, smoke, time of day, messages, other vehicles. Otherwise the
  storm leaves a rainbow in the next ten clips. Test: recorded alone and recorded in the full run, a scene has to look
  the same.
- **Every scene states what should happen** ("plane intact", "engine burning", "crashed at 5.5 s"). The recorder checks
  it afterwards and marks the clip as unusable if it is not so. Nobody notices otherwise that the helicopter has been
  missing from the whale scene for a week.
- If chance is involved: fixed seed, or several takes and take the best.
- Write a line per clip into a report: frames, state, largest jump.

## What to switch off

Cursor · version number, fps display, debug text · key hints and tutorial boxes · achievement and save messages ·
subtitles, chat, player names · waypoint columns and guide arrows that are not part of the look · warnings that are true
but disturb ("landing gear!").

**The HUD gets recorded twice:** each important scene once without it and once with a tidy one: instruments, map, timer,
score, but no messages. In the language of the film.

## Cameras

| Camera | Shows | Good for |
|---|---|---|
| Chase, the game's own | What the player sees | HUD shots, narrow places |
| Beside, moving along | The subject large, the world rushing by | Speed, vehicles, runs |
| Fixed near the ground, subject passes close by | Size and speed | Opening, accents |
| Orbit | The subject and where it is | Landings, bosses, buildings |
| Ahead, looking back | The danger behind | Chases, fire |
| High and far | Scale | One calm shot, no more |

- Something has to pass close to the camera: ground, walls, trees. Speed in an empty sky looks like standing still.
- The subject fills a quarter to half of the picture's width. What looks fine in full screen is a dot in a feed.
- Wider field of view for speed, narrower for size.
- Leave room in the direction of movement, and sky for a logo in the last shot.

## Portrait

- Render at 1080×1920. A crop from the wide picture is a last resort.
- Widen the vertical field of view by 15 to 30 %, and turn the camera so that the subject stays in the middle third.
  Scenes composed for wide pictures have it at the edge.
- Chase cameras in canyons, streets, tunnels and corridors work at once. Wide landscapes do not.
- Lower third: nothing important, the app covers it.

## Light and weather

- Low sun, from the side, gives shape. Noon is flat.
- For "night" record dusk: lamps and windows already lit, sky still blue, the subject visible against it. At real
  midnight only the lamps remain.
- Caves, forests, gorges: add some fill light for the recording, and say so in the report.
- Rain and snow are almost invisible in a full frame. Show them by what they do: wet ground, spray, lightning, a
  windscreen.
- Dark subject on dark ground, white on snow: change the time of day or the subject's color.
- Vary it on purpose. A library recorded at one time of day makes a trailer that seems to show one level.

## Sound

Render the game's own sound beside each clip into `<clip>.wav`, without playing it. Godot's movie writer does this; in
other engines look for the offline audio renderer. `cut.py` finds the file by its name. Without music, voices and menu
sounds.

## By hand

- Record at 60 fps and a high bit rate, in borderless full screen, notifications off.
- Play for the camera: no nervous looking around, no standing, no opening of the inventory. Ten takes are normal,
  professionals make dozens.
- Difficult action: let the game run at half speed, and speed up the clip afterwards.
- Do not get hit or die, unless that is the point of the shot.

## The library

`clips/library/<number>-<what>.mp4`, for example `038-slot-canyon.mp4`. Numbers stay, even if a clip is recorded again;
edit lists refer to them. With it a table:

| Clip | What happens | Subject | Place, time, weather | HUD | Best second |
|---|---|---|---|---|---|

`sheet.py clips/library --out sheets` draws eight pictures of every clip with their seconds and prints where the picture
changes most. Look at them: it shows at once whether the hero is missing, stands in the dark, or hangs still in the
frame. For the exact second of an event take a close look with `--from` and `--to`. Show the owner the sheets, not only
the finished trailer. Keep clips out of version control, but keep scenes, edit lists and the command in it.

## What did not work

From recordings that were thrown away: animals and people that are tiny from any distance at which they do not flee ·
simple models close up · explosions that are over after a few frames · an empty apron, sea or sky · city at midnight ·
fire outside the picture · subject dark in front of a dark mountain · a mission box over the best corner of the picture
· calm gliding between two fast shots.
