---
name: game-producer
description: >-
  Runs game development that is too big for one session or one agent, the way a producer runs a team: milestones that
  are playable, work split among subagents without conflicts in scenes and assets, the right model per task,
  worktrees, handoff documents, decisions with reasons, rules for unattended runs, and knowing when to stop. Use it
  when someone wants to build a whole game or a large part of it, work with several agents in parallel, let agents run
  overnight, continue or resume a game project where the last session stopped, write or update a HANDOFF, AGENTS.md or
  CLAUDE.md for a game, or complains that agents forget decisions, undo earlier work, overwrite each other, go in
  circles or burn through the usage limit. Also for Hungarian requests: "dolgozzatok rajta párhuzamosan", "több
  ágenssel", "fusson éjszaka", "folytassuk ott, ahol abbahagytuk", "írj átadót", "elfelejti, mit döntöttünk",
  "körbe-körbe megyünk". Not for small tasks, for planning what the game should be, or for in-game campaign levels.
---

# Game producer: many agents, many days, one game

The lead is the agent the user talks to. It understands the goal, cuts the work, hands it out, checks what comes back
and keeps the memory of the project. Its context is the scarcest resource: whatever a worker can read, try or search
should not pass through it.

## Is it worth it?

Every worker starts from zero and has to be briefed and checked. Do the task yourself if it takes a handful of steps, if
briefing takes longer than doing, or if the parts depend on each other step by step. Delegate for wide searching and
reading, for parts that are truly independent, and for work that would fill your context with things needed only once.

## Before starting

1. **A goal with a finish line.** What is being built, what is not, how "done" is recognized. If that is missing, settle
   it first (skill `game-plan`, if installed). Agents without a finish line go on expanding.
2. **Milestones that can be played.** "Player can gather, craft and survive one night" is a milestone. "Inventory
   backend finished" is not: nobody can see whether it is right. The riskiest one comes first, polish last. Check each
   in the running game before the next begins.
3. **A free hand, with limits.** Agree on what may happen without asking. A sensible default:

| Decide and write down | Wait for the user |
|---|---|
| Names, structure, placeholder assets, tuning within the agreed range, small reversible choices | Core rules, difficulty, art direction; dropping or adding a feature |
| Fixing bugs in the current milestone | Deleting assets, scenes or levels; breaking old save games |
| Commits on a branch | Engine upgrade, new paid or licensed things, publishing, pushing to shared branches |

## Splitting the work

**Split by files, not by topics.** Two agents in one file is a conflict, and games have files that merge badly or not at
all:

- **Scenes, prefabs, levels, blueprints** (`.unity`, `.tscn`, `.umap`, `.uasset`): one owner at a time. Let each feature
  live in its own prefab or sub-scene, and let only the lead place it in the main scene.
- **Project settings, input map, layers, autoloads, package list:** the lead only. Workers report what they need.
- **Shared interfaces** (save format, events, item data): the lead writes them first, then the workers start.
- **Binary assets:** no merging. One owner, Git LFS with locks if several people work on them.

Good parallel cuts: water, vegetation, UI, saving, audio, one enemy type each. Bad ones: movement and camera, or combat
and animation. These have to be tuned against each other.

**Worktrees** give each worker its own copy. In games, mind four things: import caches (`Library/` in Unity, `.godot/`
in Godot, `DerivedDataCache/` in Unreal) are not in Git, so the first start in each copy takes long and needs disk
space; running games need different ports and save folders; a new copy may start from the main branch and not from your
current work; and merging is part of the job, one branch at a time, starting the game after each. Begin with two or
three workers: merging and checking become the bottleneck long before the number of agents does.

## Which model

Use the cheapest one that does the task reliably, and move up when it struggles twice.

| Work | Level | Claude, as of the end of 2026 |
|---|---|---|
| Extracting, listing, classifying, checking pictures against a closed question | small | Haiku |
| Exploring code, clearly described implementation, tests | medium | Sonnet |
| Leading, design of systems, tricky bugs, judging reviews | large | Opus |
| Problems on which the others have failed | largest | Fable |

Do not optimize each choice; a rule that is right most of the time costs less than thinking about it. If the user has
named models or a budget, that applies.

## Briefing and taking back

A worker knows only what is in the briefing. It contains: the goal, files it may change, files it must not touch, the
interfaces, how to prove that it works, and what to return. Templates:
[references/templates.md](references/templates.md).

It returns a short report: what changed, evidence, open problems, decisions made. A report is a claim. Before you call
it done, look at the diff and start the game: parts that work alone often fail together.

## The memory of the project

Sessions end and contexts are compressed. What is not in a file is gone.

| File | Holds | Rule |
|---|---|---|
| `AGENTS.md` / `CLAUDE.md` | What always applies: commands to build, run and capture, conventions, limits, delegation rules | Short. Add a line when a mistake happens the second time |
| `HANDOFF.md` | The current state: done, next, open problems, how to start | Rewrite it, do not append. At most one page |
| Decisions (in the brief or `docs/decisions.md`) | What was decided, **why**, when, what was rejected | Append only; replace a decision explicitly |

**The reason is the important part.** A fresh session sees a hard survival game and suggests making it easier, although
a week went into making it hard. With the reason written down it leaves it alone, or argues against the reason and not
against a supposed mistake.

Update the handoff at every milestone, before a long unattended phase, and before the context gets tight, while you
still know everything. Outdated documentation is worse than none: delete what is no longer true.

**Continuing a project:** read the instructions, handoff and decisions, then compare them with `git log`, `git status`
and the running game. Trust the game when they disagree, and correct the document. Tell the user in a few lines where
things stand and what you will do next. Do not reopen decisions; if you see a real reason to, present it as such.

**Fresh session or compression?** A new milestone or topic: handoff and fresh session. In the middle of a connected
task: let the harness compress, but well before the window is full, since answers get worse in a crowded context. Where
to set this differs per tool and version; in Claude Code it is the environment variable
`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (a percentage, checked in December 2026).

## Unattended runs

Before the user leaves: settle open questions, confirm the limits, name the finish line, and update the handoff. Then:

- Small uncertainty: choose the reversible option, write it down, go on. Large one: put it on the list for the user and
  work on something independent. If nothing independent is left, stop.
- Commit after each working step, so that every state can be recovered.
- Set limits: rounds per problem, and an end condition for the whole run. "Until it is perfect" is not one.
- **Usage limits** can end a run in the first hour. Say so beforehand. If the harness offers scheduled continuation, use
  that. Otherwise a background timer can wake the lead after the reset, for example `sleep` until then, started as a
  background task whose end notifies the session. It only avoids idle time and does not provide more usage. The computer
  must stay awake for it.
- At the end: what is finished, with pictures; what was decided and why; what waits for the user; what failed.

## When to stop

- **The same problem for the third time:** stop. Write down symptom, evidence and what has been ruled out, and give this
  to a fresh agent, without your theory. If that fails too, the approach is in question, not the implementation.
- **Changes going back and forth** (easier, harder, easier): a decision is missing. Get it from the user and record it
  with its reason.
- **Many commits, no visible difference in the game:** return to the milestone and ask what the player gets from this.
- **Checking takes longer than building:** reduce the checking to what the change deserves.

The user keeps the direction: what the game is, whether it is fun, what goes out. Bring them decisions with a
recommendation, not finished facts, and give them something to play at every milestone.

Based on lessons 2, 4, 5, 6 and 8 of https://www.youtube.com/watch?v=zCUFOJzKhvg&t=649s; the parts on scenes, assets and
engine caches are additions.
