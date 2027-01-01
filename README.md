# gamedev-skills

Skills for AI coding agents that help with game development. A skill is a folder of instructions that the agent opens by
itself when a request fits. They work in Claude Code and in Codex, and are written for any engine and any game.

## Skills

| Skill | What it is for | Try it with |
|---|---|---|
| [game-plan](game-plan/SKILL.md) | Agreeing on a new game or a large feature before any code: the questions that change the game, what is left out, how "done" is recognized, and the smallest playable version that shows whether the idea is fun | "I have an idea for a survival game, let's plan it" |
| [game-producer](game-producer/SKILL.md) | Work too big for one session or one agent: playable milestones, splitting work without conflicts in scenes and assets, which model for what, handoff documents, decisions with reasons, unattended runs, when to stop | "Build this with several agents, it may run overnight" |
| [game-test-writer](game-test-writer/SKILL.md) | Automated tests that find bugs and disturb nobody: what to test at which level, deterministic tests, proof that each can fail, runs without sound or window on the developer's machine and in random order with a printed seed, for Unity, Godot, Unreal and browser games | "Write tests for the save system and run them" |
| [game-verify](game-verify/SKILL.md) | Checking changes in the running game instead of trusting tests: starting and capturing it in each engine, logs, frame time, and a script that finds flicker, popping and frozen frames in a one-second burst | "The tests pass, but the shadows flicker. Look at it yourself" |
| [game-review-panel](game-review-panel/SKILL.md) | Independent reviewers with different viewpoints (new player, genre veteran, art director, performance, bug hunter …) look for faults; findings are verified, fixed and reviewed again, with a limit on rounds | "Is the demo good enough to publish? Be harsh" |
| [game-polish](game-polish/SKILL.md) | Making a game look, feel and run better. Goes from the complaint ("it looks flat", "the jump feels bad") to its cause, and picks from 27 rendering, animation and game-feel techniques: lighting, shadows, materials, vegetation, water, particles, color, camera, impact | "My platformer looks lifeless, what should I change?" |
| [game-trailer](game-trailer/SKILL.md) | Trailers and short gameplay videos from real footage: the hook and the order of the shots, recording a clip library, scripts that show what is in the clips, measure the music, cut on its beat and check the finished film, and what Steam, YouTube, Shorts, TikTok, Reels and X each want | "Make a fast 30 s gameplay trailer for Steam, no logo, cut to this music" |

## Install

Clone the repository, then link the skills into the folders the agents read. With links, a `git pull` updates them.

```bash
git clone https://github.com/glezmen/gamedev-skills.git
cd gamedev-skills
mkdir -p ~/.claude/skills ~/.agents/skills
for s in */SKILL.md; do
  d="$PWD/$(dirname "$s")"
  ln -sfn "$d" ~/.claude/skills/"$(basename "$d")"   # Claude Code
  ln -sfn "$d" ~/.agents/skills/"$(basename "$d")"   # Codex
done
```

`game-verify` and `game-trailer` contain small Python scripts that need numpy and Pillow, and ffmpeg for videos (`game-trailer`
always needs it). `game-test-writer` contains a start script and a hook for GUT (Godot), which are copied into the game's project.

Run the loop again after a new skill has been added. Sessions that are already open may need a restart to see it.

To install a skill for one project only, link or copy its folder into `.claude/skills/` (Claude Code) or `.agents/skills/`
(Codex) inside that project.

## Use

Just describe what you want; the agent decides whether a skill fits. To call one by name, type `/game-polish` in Claude Code or
`$game-polish` in Codex. Codex may show its model only the skills' names, without the descriptions, so there the name is the
safer way.

## Add a skill

```
my-skill/
├── SKILL.md         required: name, description, instructions
└── references/      optional: details, opened only when needed
```

- `SKILL.md` starts with a YAML header holding `name` (the same as the folder) and `description`.
- Choose a name that says what the skill is for; some agents see nothing else before they open it.
- The description decides when the skill is used. Say what it does, when to use it, in words people really type, and when
  not to. Keep it under 1024 characters.
- Keep `SKILL.md` short: the way of working and the decisions. Put details into `references/` and say when to open which file.
- Keep it general: no paths, names or rules of a single game.
- Facts about engines age. Note the version they were checked against, and tell the agent to look at the installed one.
- Try it on a few real requests, including some where it should stay out of the way, then add it to the table above.
