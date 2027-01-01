---
name: game-test-writer
description: >-
  Writes and runs automated tests for games in any engine (Unity, Godot, Unreal, Three.js, custom): picks what deserves a
  test and at which level, keeps tests deterministic, proves that each one can fail, and runs them without sound, window or
  other disturbance on the developer's machine and in random order with a printed seed. Use it whenever tests for game code
  are written, extended, run, repaired or set up: unit, play mode, integration, smoke, save/load, replay, soak and bot
  tests, a regression test for a bug, a test command or CI, tests that are flaky, slow, depend on each other, pass alone but
  fail together, or play sounds and steal the focus. Also for Hungarian requests: "írj teszteket", "teszteld le a mentést",
  "futtasd a teszteket", "hang nélkül fussanak a tesztek", "véletlen sorrendben", "néha elbukik a teszt", "legyen rá
  regressziós teszt". Not for judging how the running game looks or feels, reviewing a game's quality, or tests of websites
  and business apps.
---

# Game test writer: tests that find bugs and disturb nobody

A test is worth its upkeep if it fails when the game breaks, and only then. Agents write tests quickly, so the danger is
not too few of them but many that cannot fail. Tests say whether the rules are right; whether the game looks and feels
right is a matter for the running game (skill `game-verify`, if installed).

## How to work

1. **Look at what exists:** test framework, folders, helpers, the command in `AGENTS.md`, `CLAUDE.md` or the CI file.
   Use that. Do not bring in a second framework.
2. **Take the expected result from outside the code:** the brief, the bug report, the user. An expectation computed the
   way the code computes it repeats the code's mistake and passes. If nobody has said what is right, ask. If you cannot
   ask, leave the game as it is, check only what surely holds, and put the question into the report.
3. **Choose the lowest level that can show the fault**, see the table below.
4. **See it fail once.** For a bug: write the test before the fix. For existing code: break the rule on purpose, watch
   the test turn red for the expected reason, then undo exactly your change and check with `git diff`. Not with
   `git checkout`: that would throw away the user's uncommitted work too. A test never seen red is a guess.
5. **Run it silently and in random order**, as described below. If it involves frames, physics, threads, loading or
   chance, or if you are repairing a flaky test, repeat it at least ten times with different seeds.
6. **Make silent and random the default.** Put the options into the test tool's configuration, so that a run from the
   editor gets them too, or else into the project's test command. Note the command in `AGENTS.md` or `CLAUDE.md`, and
   create the file if there is none.
7. **Report** as shown at the end.

Commands and traps for each engine and test tool: [references/running.md](references/running.md). Read only the part you
need.

## Running on the developer's machine

Someone is working, listening to music or sitting in a call on the computer where the tests run. This applies to every
automated start of the game, including captures and bots.

| Rule | How |
|---|---|
| **No sound** | Switch off the audio output from outside: a start option, a dummy driver, an environment variable. Do not change the project's audio settings or the user's volume; that gets committed or forgotten |
| No window, no focus | Headless where possible. Tests that need the GPU: off-screen, or a small window that does not come to the front |
| Hands off mouse and keyboard | Feed input into the game's input layer, never into the operating system. Do not capture the mouse pointer |
| Leave their data alone | Own save folder, own settings, own port. A test that clears the real save file is a disaster |
| Leave them some computer | For runs of more than a few seconds: low priority (`nice`), about half of the cores. Heavy suites on CI or when the user agrees |
| End by itself | A time limit on every run that starts the game or an engine. Afterwards stop what you started, by process id |

Silence belongs into the shared test command or test setup, not into the single test, otherwise the next new test is
loud. Play sound only if the user wants to hear it, through an explicit switch such as `--with-sound`.

Silent does not mean untested. Check what the game asked for ("landing requested `land_grass` once"), on the event or
audio interface. With a dummy driver or volume zero, players usually still report that they are playing.

## Random order

Tests that always run in the same order come to depend on it: one leaves something behind, the next one needs it. Then a
test fails when run alone, or a harmless new test breaks ten others.

- **Shuffle every run**, locally and on CI: the files, and the tests inside each file.
- **Print the seed** at the start and keep it in the report. A failure without its seed cannot be repeated.
- **The order seed is not the game's seed.** The game's random numbers stay fixed within each test, see below.
- If the tool cannot shuffle, add it in a hook or wrapper. For GUT in Godot use
  [scripts/gut_shuffle_hook.gd](scripts/gut_shuffle_hook.gd).

**It fails only in some orders:** repeat with the same seed, then run the test alone. If it passes alone, something
before it leaks: halve the list of earlier tests until one is left. If it fails alone, it has been living off another
test. Repair the leak. Fixing the order or adding a retry only hides it, and the leak may be a real bug: what survives
between two tests often survives between two rounds of the game as well.

What leaks in games: singletons, autoloads and static fields · event subscriptions · pooled objects that were not reset
· time scale and pause · the global random generator · held keys · loaded scenes and objects waiting for deletion ·
physics settings · language · save files and preferences.

Every test builds its own starting state. Do not rely on the game's own reset for that ("new round", "new game"): a fault
in the reset then stays hidden, or breaks tests that have nothing to do with it. Test the reset on its own.

Steps that build on each other are one test with several checks, not several tests in a fixed order.

## What to test, and where

| Level | For | Cost |
|---|---|---|
| **Logic**, without the engine | Damage, inventory, crafting, economy, quest states, saving, generators | Milliseconds; most tests belong here |
| **Small world**: an empty scene with two or three real objects, some ticks, then check | Enemy loses sight of the player and searches; item lands on the belt; door opens with the key | Tenths of a second |
| **Data**: one test over all content | Every item has icon, name and price; every recipe can be made; every level loads; no missing reference or translation | Cheap, and finds a lot |
| **Whole path** | Start, new game, play, save, quit, load. Three to ten of these, not a hundred | Seconds to minutes |
| **Random player** | Random or simple bot input for minutes; only rules that always hold are checked | Long; at night or on CI |

If logic can only be tested with a running scene, move the rule into a plain class or function and leave the engine
object as a thin shell around it. Do that for the code at hand, not as a rewrite of the project.

**Rules that always hold** suit games well, because nobody can list all situations: health between 0 and maximum, no
item duplicated or lost in a trade, nobody below the floor, no invalid numbers in positions, money never negative, no
error in the log. Store the seed and the input of a failing run; that is the regression test.

**Worth having in almost every game:**

- **Save round trip:** save in a busy moment, **change everything**, load, compare. Without the change, a field that is
  never restored passes. Include used-up and removed things; they like to come back. Keep one save file of every
  released version and load them all.
- **Same seed and input twice, same result.** Required for replays, lockstep multiplayer and reproducible bugs. Factorio
  goes further and saves and reloads in every tick, comparing checksums.
- **Frame rate:** jump height, speed and cooldown at 30, 60 and 144 steps per second agree within a tolerance.
- **Interruptions:** pause, scene change, death or disconnect in the middle of an action.

**Leave out:** how it looks and feels, the engine's own functions, private details, and tuning values. `damage == 17`
breaks with every balancing round. Test the relation ("heavy hits harder than light", "three hits kill the first enemy")
or set the values inside the test.

## Deterministic, or it will be ignored

- **Count ticks, do not sleep.** Advance the game by N fixed steps. This is also faster: two seconds of game time can
  take milliseconds.
- **Waiting for something:** a condition with an upper limit in ticks and a message saying what did not happen. In a
  much-cited study of flaky tests, waiting wrongly was the most frequent cause, before concurrency and test order.
- **Own random generator with a seed**, passed in. One generator per system, so that an additional spark does not change
  the loot.
- **Clock, date, network, platform services:** passed in, and replaced in the test.
- **Input as an action on a tick** ("jump on tick 12"), not as a key at a time of day.
- **Floats with a tolerance** that fits the question. Physics results differ between machines and engine versions, so
  check "stands on the platform", not the seventh decimal.
- **Sound runs in real time**, even if the game is stepped faster. Never wait for a sound to end.

## When a new test is red because the game is wrong

That is the best result a test can have. If the user asked for a repair, repair the game. If they asked only for tests,
leave the game alone, report the bug first, and leave the test red; do not mark it as skipped or expected without asking.
Try the repair for a moment and take it back, to be sure that the test can turn green.

## Mistakes agents make with tests

- **Weakening a red test** until it passes: a wider tolerance, a deleted check, `skip`, a longer wait. First decide
  whether the game or the test is wrong, and say which. Changing what is expected needs a reason outside the code.
- **Believing the exit code.** A file that does not compile is silently left out by some runners, and the rest is green.
  Compare the number of tests with the number you expect, and search the log for errors.
- **Testing the stand-in.** If everything around the code is mocked, the test checks the mocks. Use real objects, and
  replace only what is slow, random or outside the game.
- **Checks that hold anyway:** "not null", "no exception", or an `if` around the check.
- **Updating all snapshots** because they are red. Look at each difference.
- **Filling up numbers.** Ten tests that each name the bug they would catch are better than fifty.

**Flaky test:** first make it fail with the old code, by repeating it with different seeds, and note the seed. Otherwise
nobody knows whether the repair repaired anything. A retry tells you that it is flaky; it is not a cure. Repair it
within the same piece of work, or take it out of the blocking run with a written reason and a date. A suite that is
sometimes red for no reason is soon ignored when it is red for a good one.

## Which tests when

| Run | Contains | Aim |
|---|---|---|
| After each change | Logic, data, the small worlds concerned | Under 10 seconds |
| Before a merge | Everything except the long ones | A few minutes |
| At night, on CI, before a release | Random player, all levels, all old saves, speed, other platforms | As long as it takes |

If the first group gets slow, people and agents stop running it. Move tests down a level before you delete any.

## Report

```
Tests: <passed / failed / skipped, expected number>   Order seed: <n>   Repeated: <times, with different seeds>
Command: <as written in the project, silent and shuffled>
New: <test>: catches <which bug>; seen failing by <what was broken>
Found: <bugs in the game, causes of flaky tests; fixed or only reported>
Changed, replaced or removed tests: <none, or which and why>
Open questions: <assumptions about what is right>
Not covered: <what only playing shows, platforms, long runs>
```

Green tests are not the end of a change that can be seen or felt: start the game as well.

Sources: silent and shuffled runs are the owner's rules. Small worlds, save and reload in every tick:
https://factorio.com/blog/post/fff-60 and https://factorio.com/blog/post/fff-315. Levels of gameplay tests: Rare on Sea of
Thieves, https://gamedeveloper.com/design/how-rare-automates-testing-for-ai-and-more-in-sea-of-thieves-part-4-of-4-.
Expectations from outside the code: https://stackoverflow.blog/2026/12/21/so-your-agent-is-testing-its-own-assumptions/.
Causes of flaky tests: Luo et al. 2014, https://doi.org/10.1145/2635868.2635920 (read in summaries only).
