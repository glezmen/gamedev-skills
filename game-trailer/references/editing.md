# Editing: edit list, structures, text, sound

Contents: The edit list · Structure of a gameplay trailer · Structure of an overview trailer · Shorts · Reading the
music · Music · Sound · Text and end card

## The edit list

```json
{
  "out": "out/gameplay-30s.mp4", "size": [1920, 1080], "fps": 60,
  "music": {"file": "music/track.m4a", "from": 0.0},
  "beats": "music.json",
  "clips": "clips/library",
  "game_sound_db": -10,
  "font": "fonts/Game-Bold.ttf",
  "shots": [
    {"clip": "095-rolls.mp4",  "in": 0.8, "to": "first_bar", "subject": "prop"},
    {"clip": "107-jet.mp4",    "in": 2.6, "bars": 1,   "subject": "jet", "hud": true},
    {"clip": "115-canyon.mp4", "in": 1.0, "bars": 0.5, "subject": "heli"},
    {"clip": "071-crash.mp4",  "moment": 5.53, "at": "final_hit", "to": "end", "subject": "prop"}
  ],
  "texts": [{"text": "Caves, canyons, tight passages", "shots": [2, 3]}],
  "end": {"from": "final_hit", "logo": "logo.png", "text": "Free demo on Steam"}
}
```

| Field | Meaning |
|---|---|
| `fps` | 60, or 30 if the clips have only 30 |
| `bars`, `beats`, `seconds`, `to` | How long the shot lasts. `bars` may be 0.5. `to` is a time, see below |
| `in` | Second of the clip where the shot begins |
| `moment`, `at` | Instead of `in`: this second of the clip falls on that time. For crashes, landings, goals. Find it with `sheet.py --from --to` |
| `subject`, `hud` | For the count in `--plan`; warns if the same subject comes twice in a row |
| `music` | `from`: start inside the track, best on a bar line from the `.json`. `fade_out`: seconds of fading at the end. `gain_db` |
| `final_hit` | Only if `beats.py` chose the wrong one: the right time, for example `"bar 48"` |
| `length` | Length of the film, if it is to end before the track does |
| `game_sound_db` | Volume of the clips' own sound (in the clip, or a `.wav` of the same name beside it). Leave it out for music only. `gain_db` and `mute` per shot |
| `focus` | When a wide clip has to fill a tall film: 0 keeps the left part, 1 the right |
| `texts` | `shots` or `from`/`to`; `y` is the height in the picture from 0 to 1; `size` in pixels |
| `end` | `y`, `width`, `size`; `dim` from 0 to 1 darkens the picture, normally left out |
| `crf`, `lufs` | Quality, default 16, lower is better and larger. Loudness, default −14 |

**Times** (`to`, `at`, `final_hit`, and `from` of texts and `end`) can be written in four ways:

- a number: seconds of the film
- `"bar 12"` or `"bar 12.5"`: as numbered in the picture and the accents of `beats.py`
- `"track 87.28"`: second of the track, as in the `.json`
- `"first_bar"`: first bar line later than 0.4 s after the start of the film · `"final_hit"` · `"end"`: where the track
  ends, or `length`

Do not write cut times by hand from a tempo ("129 bpm, so every 1.86 s"). Real tracks drift, and after 20 cuts it shows.

## Structure of a gameplay trailer

30 seconds at about 128 bpm are 16 bars of 1.9 s: 17 to 20 shots. 20 seconds are 10 or 11 bars: 12 to 15 shots.

| Part | Of the film | Bars at 30 s | Shots |
|---|---|---|---|
| Opening | First shot | 1 | The second best moment, already in motion. Ends on a bar line |
| Groove | To 45 % | 2 to 7 | One bar per shot, twice two half-bar shots. The biggest pictures on the accents. HUD on, HUD off, in turns |
| Change of color | To 60 % | 8 to 10 | Other light or place: dusk, cave, storm, snow |
| Breakdown | To 85 % | 11 to 14 | The music thins out. Still action, but wider and a little longer. Under 25 s leave it out |
| Final hit | The rest | 15 to 16 | The climax exactly on the hit: explosion, victory, touchdown. End when the music has rung out, 1 to 3 s later |

This is a pattern, not a law: where the track has its break and its hits decides.

No logo, no text, no end card. Each subject gets about the same time.

What gets a shot in, in this order: something is at stake (fire, a narrow gap, an enemy close by) · speed near the
ground or near walls · something breaks, bursts or lights up · something nobody expects in this game · beauty. Pure
beauty is allowed once or twice.

## Structure of an overview trailer

60 to 90 seconds in chapters of four to six shots. Each chapter makes one statement, and the text line says it once.

1. Cold open, 2 to 6 s: gameplay. The logo may come over it or after it, for two bars at most; not on Steam.
2. What you do: the basic loop, understandable, with HUD.
3. Where: the worlds. 4. With what: the vehicles, heroes, tools. 5. What makes it hard: dangers, emergencies, opponents.
6. Breath: one or two calm pictures.
7. Faster than before, without text, half bars. 8. Final hit with end card, 3 to 6 s, while the game goes on.

A chapter that shows the third thing of the same kind should make the third one different or larger.

## Shorts

A short is a small story with a question that keeps people until the end. Structures that carried one:

| Structure | Goes like this | Example |
|---|---|---|
| **The rule** | A rule in the first line, ever tighter places, a counter; at the end it is broken | "Don't touch anything": hangar, canyon, bridge, then one little pole |
| **What would you do?** | Problem in the first frame, steps 1, 2, 3, result. One take | "Your engine is on fire" until the landing without engine |
| **Choose one** | Numbered candidates, one bar each; question at the end | "8 aircraft, you get one. Comment the number" |
| **One take** | The hardest run, uncut, with the game's own timer | The whole canyon in 38 s |
| **A day in …** | A clock runs over the picture, one place per hour | Sunrise to northern lights |
| **My job** | A list that gets ticked off, each item odder than the last | "Today at work I …" |
| **Before and after** | The early version, then the same place today | Gray boxes, then the finished level |
| **The mistake** | A funny bug or failure, then what caused it | The cow on the runway |

- First line in the first frame, at most seven words. Not the name of the game: nobody knows it yet.
- Numbers shown in the film (timer, speed, score) come from the game, not from the editor.
- The last 2 to 3 seconds: name of the game, and what one can do now.
- Write the last second first. If there is no payoff, it is a clip, not a short.

## Reading the music

Open the picture written by `beats.py`:

- Brightness is loudness per bar: dark bars get long, calm shots, bright ones get short ones.
- Yellow triangles are accents. The biggest pictures start there.
- The red line is a suggestion for the final hit: the last bar line that is nearly as loud as the loudest near the end.
  After it the track should only ring out. If not, set `final_hit` in the edit list. A loop has no final hit at all.
- **Compare the first bar lines with the waveform.** In a soft intro the script, like every other one, can be a few
  tenths of a second off. A visible jump in loudness beside a line is the real place.
- Wrong tempo by half or double: `--bpm`. Right beats, wrong "one": `--shift 1`, `2` or `3`. Not in four: `--meter 3`.

**A track that is longer than the film:** a real ending is worth more than any fade. So first try to use the track's own
ending: set `from` to the bar line that lies one film length before the end of the track, and its final hit closes your
film. If the strongest part is elsewhere, take that, end on a bar line with `"fade_out": 1`, or ask for an edit with a
proper ending.

## Music

- **Good trailer music** has an arc: an opening, a build-up, a break, a last hit. An even loop makes an even trailer.
- **Rights.** Find out where the track comes from, and read its tags (`ffprobe`). Questions: may it be used
  commercially, on these platforms, in advertisements; will it trigger a claim on YouTube? For generated music the plan
  at the time of generation usually decides. If you cannot find out, say so and leave it to the owner. Never take a
  known song "for now".
- The game's own soundtrack is the safe choice and already fits.
- Ask the owner or a music generator for a track of the exact length with a final hit. That is easier than cutting one
  to size.

## Sound

- Music leads, the game sounds lie 8 to 14 dB below it. At a climax let the game be loud: in the crash the music may
  stop for a moment, which is stronger than any effect.
- For shorts and clips the game's own sound matters more: engine, impact, crowd.
- Radio chatter, tutorial voices and menu clicks from cut-off clips sound like mistakes: `mute` those shots.
- `cut.py` brings the mix to −14 LUFS and keeps peaks below −1 dBTP.
- You cannot judge it by ear. Say that, and ask the owner to listen once on a phone.

## Text and end card

- Text says what the picture cannot: "Build your own airline", not "Amazing graphics". If the line fits any other game,
  leave it out.
- 2 to 6 words, at least 1.5 s, one font, one place. The font of the game or its logo.
- Never over the subject. Look at every text in `shots-1.jpg`.
- Spelling: let someone else read it. Each language is a version of its own; ask before making more than one.
- End card: put the logo where the last shot is empty, usually the sky, so that the subject stays in view. Choose or
  record the last shot for that.
- One call to action, and it must be true today. Check that the page or demo opens without being logged in.
