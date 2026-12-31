---
name: game-plan
description: >-
  Turns a rough game idea or a big feature wish into a short, agreed brief before any code is written: asks the questions
  whose answers change the game, keeps the scope from growing, fixes what is deliberately left out, defines how "done" is
  recognized, and picks the smallest playable version that shows whether the core idea is fun. Use it whenever someone
  wants to start a new game or prototype, says "make me a survival game", rambles about an idea, asks for a game design
  document, a feature plan, a scope check or an implementation prompt for another agent, or wants a large feature such as
  crafting, economy, saving or multiplayer added to an existing game. Also for Hungarian requests: "csináljunk egy
  játékot", "van egy játékötletem", "tervezzük meg", "írj tervet a játékhoz", "mi legyen az első verzió", "kérdezz, mielőtt
  nekiállsz". Not for small bug fixes, single tweaks, questions about code, or work that already has an agreed plan.
---

# Game plan: agree on the game before building it

"Make a survival game" has hundreds of right answers, and only a few of them are the one in the user's head. Whatever
the request leaves open, the agent decides silently, and the user finds out hours later. The aim here is not a long
document. It is to leave few places where the user can be misunderstood.

Answer in the user's language, and write the brief in the language of the project's other documents.

## How much planning

| Request | Do |
|---|---|
| Bug, tweak, question | No plan. Just do it |
| Feature that fits in one session | Restate it in 3 to 5 lines with "done when" and "not included", then build |
| Large feature in an existing game | Short interview, brief of at most one page |
| New game | Full interview, brief, first playable |

## How to work

1. **Look at what exists.** In a project with a history, read its docs, decisions and code first. A question the
   repository already answers costs the user's patience, and a proposal that was rejected before costs their trust.
2. **Let them talk, then say it back.** Restate the idea in a few sentences of your own, including what you assumed. The
   wrong assumptions are the most useful part: they show where the idea has not come across yet.
3. **Ask what changes the game.** Ask 2 to 4 questions at a time, each with a recommended answer, so that "yes to all"
   is possible. Good questions are those where two answers lead to two different games. See "What to ask".
4. **Hold the scope.** Agents like to add: a mowing game soon has an economy, a skill tree and multiplayer. Mark every
   idea that is yours as yours, and put it under "Later" unless the user picks it. When the user adds something large,
   say what it costs and what it could replace.
5. **Separate what from how.** The user decides what the game is. Algorithms, libraries and architecture are for you to
   investigate and decide; ask only about technical choices the user will feel: engine, platforms, cost, license, saves
   that break.
6. **Do not write the brief or any code until the user says the discussion is finished.** A long text written too early
   becomes the plan by accident, and nobody questions it any more.
7. **Write the brief** in the format below, into the repository (`docs/brief.md`, or where the project keeps such
   things).
8. **Attack it once.** Reread it as someone who has to build from it alone. List contradictions, open points, and the
   assumption that would hurt most if it is wrong. Settle these now, while an answer costs a sentence and not a day.
9. **Start with the first playable**, not with the whole project.

If nobody can answer (a scheduled or unattended run), choose the simplest reversible reading, list the assumptions at
the top of the brief, and build only the first playable.

## What to ask

Skip what is already known. For a new game the first four rows matter most.

| Topic | Question behind it |
|---|---|
| Core loop | What does the player do every 30 seconds, and why do they do it again? |
| Feeling | Relaxed, tense, clever, powerful? Which moment should the player tell a friend about? |
| Reference games | Which game is close, and **what exactly** is taken from it: camera, pace, look, one mechanic? |
| Not wanted | What do similar games have that this one must not have? |
| Player and device | Who plays, on what, with which controls, for how long at a time? |
| Failure | Can the player lose? What is lost? How hard should it be, and on purpose? |
| Look and sound | One reference picture or style; who makes the assets, and under which license? |
| Size | Weekend, month, years? What is the smallest version worth showing to someone? |
| Hard to add later | Multiplayer, saves, mods, several languages, weak devices: yes, no, or never? |

The last row deserves an answer even when the answer is no. Each of these reaches into every system and is expensive to
retrofit.

## The brief

```markdown
# <Game or feature>

**In one sentence:** <what the player does, and why it is fun>
**Platform, engine, controls, session length:** …
**References:** <game or picture>: <what is taken from it>

## Must have
1. <feature>. Done when: <something a person can check>

## Not included
- <feature>: <reason>

## Decisions
- <decision>. Because: <reason>. (<date>)

## First playable
Shows whether: <the riskiest assumption>
Contains: … Placeholder for now: …
Go on if: … Stop or change if: …

## Open questions
- <question>: decided by <whom, or by which test>

## Later (not agreed)
- <idea> (<whose idea>)
```

One to two pages are enough. If it grows beyond that, the scope is too large or the "how" has crept in.

**Reasons belong to the decisions.** "Nights are deadly" looks like a balancing mistake to the next session, which will
helpfully make them easier. "Nights are deadly, because shelter has no purpose otherwise" survives.

### "Done when" has to be checkable

Without it the agent grades its own homework.

| Vague | Checkable |
|---|---|
| Runs well | 60 fps at 1080p on <weakest device> in the busiest scene, no frame over 33 ms |
| Better water | No repeating pattern visible from the pier; waves run toward the shore; compared with <reference clip> |
| Good jump | Reaches the 3 m ledge; a press up to 0.1 s after leaving the edge still jumps; the user has tried it |
| Saving works | Save during a fight, quit, load: same position, health, inventory and enemies |
| Fun | Three people play without help, and at least two start a second round unasked |

Fun, feel and beauty are judged by people. Write down who judges and on what occasion, instead of inventing a number.

## The first playable

The smallest thing that can prove the idea wrong. For a survival game that is one resource, one threat and one night
made of gray boxes, not the forest. Polishing before the core is proven is the most expensive mistake on this list,
because it makes a weak idea hard to give up.

- Take the riskiest assumption first. Usually it is "is this fun?", sometimes "can the engine do this?".
- Boxes and free sounds are enough. The controls are the exception: a stiff character makes every idea feel bad.
- The user has to play it. An agent can check that it runs, but not whether it is fun.
- Agree beforehand on what would make you stop. Afterwards everyone finds reasons to go on.

## Handing over

End with the path of the brief, the first step, and the open questions, if any. If another agent or a fresh session will
build it, the brief must stand alone: no "as discussed", and all paths and references named. For work that takes several
sessions or agents, continue with the `game-producer` skill if it is installed.

Based on lesson 3 of https://www.youtube.com/watch?v=zCUFOJzKhvg&t=248s, extended with game-specific questions.
