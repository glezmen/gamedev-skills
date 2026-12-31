---
name: game-review-panel
description: >-
  Has a game, milestone, feature, 3D model or level judged by independent reviewer agents who try to find what is wrong,
  each from one viewpoint: first-time player, genre veteran, art director, performance specialist, bug hunter, architect,
  accessibility, nitpicker. Then verifies the findings, has them fixed and reviews again, with a pass condition and a limit
  on rounds. Use it when someone wants critical or honest feedback on their game, a second opinion, an adversarial review, a
  review panel or personas, asks "is this good enough to ship?", "what would players dislike?", "find everything that is wrong",
  or finishes a milestone, demo or large overhaul. Also for Hungarian requests: "mondj kritikát a játékról", "nézesd át
  több szemmel", "mit szólna hozzá egy új játékos", "mi a baj a játékkal", "kész van-e a demó", "keress benne hibákat". Not
  for writing press or store reviews of games, small changes, plain code review of a diff, or choosing visual effects.
---

# Game review panel: let others look for the faults

Whoever built something reviews it with the same assumptions with which they built it. "Make no mistakes" does not help;
a second agent does, whose only job is to find faults and who never saw the reasoning behind the work. Several of them,
each with one viewpoint, find more than one who is supposed to watch everything.

It costs accordingly. Use it for milestones, demos and large overhauls. For a small change, one check in the running
game is enough. If the user has not asked for a panel, say in one line how many reviewers and rounds you have in mind
before starting.

## How to work

1. **Set the gate.** What must be true to pass? Take it from the brief or the task, otherwise agree on it. Default: no
   confirmed blocker or major finding is left.
2. **Prepare the evidence once.** A build that starts, the steps to reach the relevant place, screenshots or a short
   frame sequence, frame times, the log. Reviewers who only read code will review only code. If the `game-verify` skill
   is installed, use it for this.
3. **Pick 2 to 4 reviewers** from the table, by what could fail here. Not all of them each time.
4. **Brief them** with the template below. Start them in parallel, read-only, each in its own context.
5. **Verify every finding before acting.** Reproduce it or see it in the picture. Reviewers told to find faults will
   find some even where there are none. Merge duplicates, drop what cannot be confirmed, and note why.
6. **Sort out taste.** A finding that contradicts a recorded decision is not a bug. Collect those for the user, with the
   original reason beside them, and change nothing on your own.
7. **Fix**, most severe first. One agent per file, never two at once.
8. **Review again**, with a fresh reviewer who gets the requirements, the current state and the list of open findings.
   Only the open and the changed parts, not everything from the start.
9. **Stop** when the gate is passed, or after three rounds, or when a round brings only small things. If something
   serious is left after three rounds, the approach is probably wrong. Report it to the user instead of starting a
   fourth.

## Reviewers

| Reviewer | Asks | Needs | Example of a pass condition |
|---|---|---|---|
| First-time player | Do I understand in 2 minutes what to do? Where am I stuck, bored, lost? | Build or recording from the very start, no explanation | First goal reached without outside help |
| Genre veteran | Is there depth? What is the dominant strategy, what gets old, what do rivals do better? | Rules, numbers, a longer session | No strategy beats all others |
| Art director | Does it read at a glance? Does everything belong to one world? What catches the eye wrongly? | Stills in all situations, reference pictures | Player, enemies and exits recognizable in every still |
| Performance specialist | What is slow, when, why, and what does it cost on the weakest device? | Profiler data, frame times, code | Worst 1 % of frames within budget |
| Bug hunter | What breaks if I do it in the wrong order, twice, or at the wrong moment? | Build, save files, input list | No crash, no lost progress, no dead end |
| Architect | What will hurt in three months: saves, update order, coupling, hidden state? | Code, brief, planned features | Next planned feature fits without a rewrite |
| UI and accessibility | Readable on the target screen? Playable with pad, without color, without sound, without flashes? | Screens at real size, settings | No information by color or sound alone |
| Nitpicker | What small thing would annoy me every time? | Everything visible and audible | List only, never blocks |

Make up others where the game calls for it: speedrunner, parent of a six-year-old, streamer, translator. A persona
directs the attention, but the criteria do the work. "You are an art director" alone brings general talk.

**Models, levels and pictures** are reviewed like code. Give the reviewer renders from several fixed angles beside the
reference picture, and ask about one thing at a time: outline, proportions, structure, material, then details. The
outline comes first, because no texture repairs wrong proportions.

## Briefing a reviewer

Give the original requirements and the real thing. Your own summary would pass on your blind spots, and praise or
worries color the result.

```
You are <reviewer>. Your job is to find what is wrong with <thing>, not to improve or praise it.
Requirements: <path to brief or the user's original words>
Deliberate decisions, not to be reported as faults: <list with reasons>
Look at: <build and how to start it, pictures, data, code paths>
Judge by: <3 to 5 criteria for this viewpoint>
Do not change any files.

For each finding: severity (blocker, major, minor) | what happens | where and how to see it (steps, picture, file and line)
| why it matters to the player | how sure you are.
At most 10 findings, most severe first. If you find nothing serious, say so; do not fill the list.
End with what you could not examine.
```

- **Blocker:** crash, lost progress, cannot continue, unplayable. **Major:** many players notice it, or it hurts the
  core of the game. **Minor:** the rest.
- Use a strong model for judgment (feel, look, architecture). A cheaper one is enough for closed checks: "which of these
  40 screenshots have text outside its box?".
- An agent sees pictures and data; it does not feel controls or timing. Let it judge feel from numbers and frames only,
  and mark that as weak evidence.

**Without subagents:** write the briefing to a file and run it in a fresh session. As a last resort, do one pass per
viewpoint yourself, and tell the user that this was a self-review.

## Report to the user

```
Gate: passed / not passed after <n> rounds (<reviewers>)
Fixed: …
Open: <finding, severity, proposal>
Your decision: <findings that contradict a decision or are a matter of taste>
Rejected: <n> findings, because …
Not examined: …
```

A panel finds obvious problems early and cheaply. It does not replace people: whether the game is fun shows only when
someone who owes you nothing plays it. After a passed gate, recommend exactly that, with one or two things worth
watching for.

Based on lesson 5 of https://www.youtube.com/watch?v=zCUFOJzKhvg&t=974s, with reviewers and criteria for games added.
