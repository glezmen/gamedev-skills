# Templates

Contents: Worker briefing · Worker report · HANDOFF.md · Decision · Agent instructions for a game

Leave out lines that do not apply. An empty heading is noise.

## Worker briefing

```
Goal: <what exists afterwards, from the player's view>
Why: <one sentence, so that the worker can decide small things sensibly>
Read first: <2 to 5 files>
May change: <files or folders>
Must not touch: <main scene, project settings, input map, other workers' folders>
Interfaces: <signatures, events, data format; fixed, report it if they do not fit>
Not included: <what the worker might be tempted to add>
Done when: <checkable points>
Prove it by: <test, command, screenshot or frame sequence of …>
If stuck: after <n> attempts stop and report what you ruled out.
Return: the report below, at most 20 lines. No file dumps.
```

Example:

```
Goal: The game saves by itself every 60 seconds and when entering a house.
Why: Players lost up to an hour after a crash.
Read first: src/save/save_system.gd, docs/decisions.md
May change: src/save/, tests/save/
Must not touch: scenes/main.tscn, project.godot, src/player/
Interfaces: SaveSystem.save(slot: int) -> Error stays as it is. Emit "autosave_done"; the UI worker listens to it.
Not included: several slots, cloud, menu.
Done when: no frame above 20 ms while saving; killing the process during a save leaves the old save readable.
Prove it by: test for the interrupted save, frame times of 3 autosaves in the village.
If stuck: after 3 attempts stop and report.
```

## Worker report

```
Done: …
Changed files: …
Evidence: <test output in one line, paths of pictures, numbers>
Decided on my own: <what and why>
Open or doubtful: …
Needed from the lead: <scene placement, input action, setting>
```

## HANDOFF.md

```markdown
# Handoff, <date>, commit <hash>

**Goal:** <one sentence>. Brief: <path>. Decisions: <path>
**Current milestone:** <name>. Done when: …

## Start and check
<commands to run, test and capture>

## Done
- <what works, and how it was checked>

## Next
1. <next step, concrete enough to begin>

## Open problems
- <symptom>. Ruled out: … Suspected: …

## Waiting for the user
- <question, with a recommendation>

## Traps
- <what cost time and is not visible in the code>
```

Test it with one question: could someone who knows nothing else go on working after five minutes? Finished milestones
shrink to one line.

## Decision

```markdown
### <date>: Nights stay deadly without shelter
Because: otherwise building has no purpose; in the test nobody built anything.
Rejected: weaker enemies at night, a warning before dusk.
Look at it again if: new players give up on the first night.
```

"Look at it again if" keeps a decision firm without making it eternal.

## Agent instructions for a game

A section for `AGENTS.md` or `CLAUDE.md`. Only what applies in every session.

```markdown
## Commands
- Run: … Test: … Capture: <command that starts at a given place and saves frames>

## Rules
- Engine <name, version>. Do not upgrade.
- `<main scene>` and project settings are changed only by the lead agent.
- Tuning values are in <file>, not in the code.
- Visual changes are checked in the running game, not by tests alone.
- Read <decisions> before changing balance, difficulty or look.

## Delegation
- Exploring and listing: small or medium model. Implementation with a clear briefing: medium. Design and tricky bugs: large.
- One owner per file. Worktree for work in parallel.

## Without asking
- Allowed: … Ask first: …
```
