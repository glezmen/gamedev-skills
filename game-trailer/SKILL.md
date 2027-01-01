---
name: game-trailer
description: >-
  Makes game trailers and short gameplay videos from real in-game footage: plans the hook and the shots, records a clip
  library, measures the music and cuts on its beat with bundled scripts, and delivers versions fitted to Steam, YouTube,
  Shorts, TikTok, Reels and X. Use it whenever someone wants a trailer, teaser, gameplay video, store page video, short,
  reel, TikTok or X clip of a game, wants one faster, cut to the music, without logo or text, in portrait, or recorded
  again from the current build, or asks why a trailer does not work, what a good one needs, or which video a platform
  accepts. Also for Hungarian requests: "csinálj trailert", "készíts előzetest", "pörgős gameplay videó", "vágd a zene
  ütemére", "logó nélkül", "shorts videó", "álló videó TikTokra", "videó a Steam-oldalra". Not for cutscenes inside the
  game, screenshots for testing, or videos that are not about a game.
---

# Game trailer: show the game, fast, on the beat

People who meet a trailer are about to leave. On a store page they jump along the timeline looking for gameplay; in a
feed their thumb is already moving. So the game itself, in motion, comes first, and everything that is not the game
(logos, slogans, slow pans) has to earn its place. The second half of the job is craft: clean footage, cuts that sit on
the music, and a file the platform does not ruin.

## How to work

1. **Look at what exists:** earlier trailers and their edit lists, capture scripts, clip folders, logo, font, music, and
   past decisions of the owner ("no logo", "English only"). Repeat what was approved; do not repeat what was rejected.
   If the project has its own cutting script, use it when it can do what is asked, and take `sheet.py` and `check.py`
   from here. Use `cut.py` when there is none, or when it would have to be rebuilt first.
2. **Settle four things.** Ask only for what you cannot find, in one message:
   - Where will it be shown? That decides the kind, see the table below.
   - What is the one thing this game has that others do not? One sentence. It is the hook.
   - Which music, and may it be used there? See "Music" in [references/editing.md](references/editing.md).
   - What can a viewer do today: wishlist, play a demo, buy? Check that the page is public before a film sends people
     there.
3. **Write the shot list before recording.** One line per shot: what happens, who is on screen, time of day, HUD or not,
   why it is in. Mark the hook and the final moment. **If a clip library exists,** turn it around: look at it with
   `sheet.py`, note the best second of each clip, write the shot list from that, and record only what is missing.
4. **Record a clip library**, two to three times as many clips as needed, each 6 to 10 seconds, by a script that can
   record them again: [references/capture.md](references/capture.md). Swapping a shot later then takes a minute.
5. **Measure the music** with `beats.py` and look at its picture. Long shots go on the quiet parts, the strongest
   pictures on the accents, the climax on the final hit.
6. **Cut a draft** with `cut.py --draft`, run `check.py`, and **look at its picture sheets yourself**. Replace the three
   weakest shots. Two rounds are enough if nothing new can be recorded; then name the shots that are still weak.
7. **Render the final film and the versions** for the other places. A portrait version is recorded in portrait, not
   cropped.
8. **Hand over** as described at the end. Uploading or publishing is a separate step that needs the owner's yes.

Platform rules, sizes, and what works where: [references/platforms.md](references/platforms.md). Read only the part
about the platform at hand.

## Which kind

| Kind | For | Length | Shots | Logo, text | HUD |
|---|---|---|---|---|---|
| **Gameplay trailer** | First video on Steam, the default | 30 s (15 to 60) | 1 to 2 s, the fastest moments only | None | In about every second shot |
| **Overview trailer** | YouTube, press, website, second video on Steam | 60 to 90 s | 2 s, grouped in chapters | Three to five short lines, end card | Where it explains something |
| **Short** | Shorts, TikTok, Reels | 10 to 35 s | One idea from start to end | Hook line from the first frame, end card | Only if it is part of the idea |
| **Clip** | X, Discord, a GIF | 5 to 20 s | One to three, the whole loop of the game | One line at most | As the player sees it |

If nobody says what they want, make the gameplay trailer. It serves the store page, and its clips serve the rest.

**Shot length follows the game.** A racer, shooter or flight game can change the picture every second. In a strategy,
building or puzzle game one second shows nothing: hold 3 to 5 seconds, until cause and effect are visible. In every
trailer at least one passage should show the player doing something and what comes of it; otherwise people have seen
pictures and still do not know what they would do in the game.

## Rules that hold for all of them

**The beginning**
- The first frame is the game, moving. No studio logo, no engine logo, no fade from black, no slow pan over a landscape.
- Start with the second most exciting moment. The best one goes to the end.
- On a store page the game's logo stands next to the video. Leave it out of the opening there.

**The pictures**
- A shot must be understood in one second at the size of a thumbnail. If you have to explain it, it is out.
- Enter a shot when the action is already running and leave before it is over.
- **Share the screen time.** If the game has six vehicles, heroes or worlds, all of them appear about equally often, and
  never the same one twice in a row. `cut.py` counts this if every shot has a `subject`. If the fast clips nearly all
  show the same one, record fast clips of the others; if that is not possible, the better shot wins over the equal
  share, and you say so when handing over.
- Also alternate place, light, distance and direction of movement. No place and no composition (the hero from behind,
  flying through a ring) more than three times.
- Something must move against the background. A vehicle that hangs still in the frame while the camera keeps pace is a
  photo, however fast it is.
- Nothing covers the thing the shot is about: no logo, no text, no mission box, no end card.
- "Night" means dusk: lights on, sky still blue. Real night is a black picture on a phone.
- Views in which the hero disappears (cockpit, map, menu) only if they are what the game is about.

**The music**
- Cuts land on beats, most of them on bar lines. Not on every beat: change between whole and half bars.
- Put the event on the accent, not only the cut: the explosion, the landing, the goal. `moment` and `at` in the edit
  list do that.
- After a climax, one calmer shot. Without a low there is no high.

**The end**
- The climax falls on the final hit. The film ends when the music has rung out, 1 to 3 seconds later, never in the
  middle of a sound.
- The end stays bright: no darkening, no fade to black, unless the owner wants it.
- An end card, if any, appears over the last shot while the game goes on: logo, one line, one thing to do. No list of
  platforms.

**Honesty**
- Only what is in the game, recorded from the current build in its real look. Better light for a dark cave is fine if
  you say so; features that do not exist are not. Steam makes developers promise that the game matches its marketing.
- Old footage ages fast. After a visible change to the game, say which videos are out of date.

**The machine**
- Someone may be working at this computer. Record and render without playing sound and without taking the focus.

## The scripts

They need ffmpeg and Python with numpy and Pillow (`uv run` fetches the packages by itself).

```bash
S=<skill folder>/scripts
python3 $S/sheet.py clips/library --out sheets   # what is in the clips: eight pictures of each, with seconds
python3 $S/sheet.py clip.mp4 --from 4 --to 6     # ten pictures per second, to find the exact moment of an event
python3 $S/beats.py track.m4a --out music        # music.json and music.png: bars, accents, final hit
python3 $S/cut.py edit.json --plan               # times of all shots, screen time per subject
python3 $S/cut.py edit.json --draft              # half size, seconds to render; without --draft the real film
python3 $S/check.py film.mp4 --for steam --beats music.json --music-from 0 --out check   # cut.py prints this line
```

- **The edit list** is a small JSON file, described in [references/editing.md](references/editing.md) with ready-made
  structures. Keep it in the project: it is the source of the film.
- **You cannot hear.** The bar lines are usually right, but not always. `beats.py --click check.wav` writes the track
  with clicks; ask the user to listen to it for ten seconds if the script says "poor", or if the picture shows the loud
  hits beside the lines. Look especially at the first bars of a track with a soft intro.
- **`check.py` finds mistakes, not boredom.** It knows wrong sizes, washed-out colors, doubled frames, cuts beside the
  beat, black ends, loudness and a sound that is cut off. Then look at `opening.jpg` (would you stay?), `shots-1.jpg`
  (beginning, middle and end of every shot: repeats? dull ones? is the event over before the cut, or not there yet?),
  `micro.jpg` (about what Steam makes of it) and `clear.jpg` (does an app's button cover the text?).

## What goes wrong most often

| Seen | Cause | Do |
|---|---|---|
| "It is a slideshow" | Shots without an event, or all equally long | Replace calm shots, mix whole and half bars, put events on accents |
| "What do you do in this game?" | Only pretty views, HUD hidden everywhere | Show the HUD in half of the shots, one passage with cause and effect |
| "Always the same plane" | Clips chosen one by one | Count subjects with `--plan`, record what is missing |
| The hero jumps back and forth by pixels | The recorder's clock or the camera, not the game | "Even motion" in capture.md |
| It stutters | 30 fps clips in a 60 fps film | Record again at 60, or make the film with `"fps": 30` |
| The explosion is missing | `moment` guessed from a few pictures | `sheet.py --from --to`, then look at the last picture of the shot |
| Blurry, blocky | Enlarged, or compressed twice with few bits | Cut from the original clips, high bit rate for the upload |
| Gray or too dark after upload | Color range not marked or not converted | `cut.py` writes limited-range BT.709; do not change it afterwards |
| Cuts feel late | Bars taken from a tempo, or a wrong first bar | Measure, look at the picture, compare with the click track |
| Good views, no wishlists | No call to action, or nothing to click | Say it in the film itself; see platforms.md for where links work |

## Hand over

```
Film: <file, length, size, made for which platform>
Hook: <what the first two seconds show>   Ends with: <…>
Shots: <table: time, what, subject, HUD>, so that "replace 0:10 to 0:13" is enough as an order
Checked: <result of check.py, what you saw in the sheets>
Weakest shots: <two or three, and what could replace them>
Not judged: <sound by ear; music license; what the user has to decide>
```

If the film is going to be uploaded, also write title, description and tags into a text file beside it, in the language
of the audience. Say plainly which shots you find weak: the owner decides faster with that than with praise.

Sources: the owner's rules come from the trailers and shorts of a low-poly flight game (November and December 2026).
Opening, HUD, pacing, logos: Derek Lieu, https://www.derek-lieu.com/blog and
https://www.gamedeveloper.com/business/the-simplest-trailer-to-make-for-your-steam-page. What shoppers do with a
trailer: Chris Zukowski, https://howtomarketagame.com/2025/03/10/when-should-i-post-my-steam-coming-soon-page/. This is
experience and observation, not controlled measurement. Platform facts have their own sources in platforms.md.
