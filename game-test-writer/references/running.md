# Running tests silently and in random order

Contents: Godot · Unity · Unreal · Three.js and other browser games · Own engine and plain code · Traps

Checked on January 1, 2027. Run on macOS: Godot 4.8 with GUT 9.7.1 and gdUnit4 7.0.0, Unity 6.7 with Test Framework 1.9,
Playwright 1.66, Vitest 5.1, pytest with pytest-randomly, Go. Unreal 5.9 and the other tools: read in their
documentation only. Entries marked (unchecked) are from general knowledge. Look at the installed version (`--help`)
before relying on an option.

## Godot

`--headless` stands for no window and the `Dummy` audio driver, so it is silent by itself. A run that needs a real
picture has no `--headless`; add `--audio-driver Dummy` there.

For GUT, copy two files into the project and adapt the two lines at the top of the first:

- [../scripts/godot_gut_tests.sh](../scripts/godot_gut_tests.sh), as `run_tests.sh` beside `project.godot`: starts
  everything silently, with a time limit, low priority and its own save folder. For Linux and macOS; on Windows use it in
  Git Bash (unchecked).
- [../scripts/gut_shuffle_hook.gd](../scripts/gut_shuffle_hook.gd), into `res://test/`: shuffles scripts and tests, since
  GUT has no option for that.

```bash
./run_tests.sh                                  # prints TEST_SEED=<n>
TEST_SEED=<n> ./run_tests.sh                    # repeats an order
TEST_REPEAT=10 ./run_tests.sh                   # ten different orders
TEST_MIN=0 ./run_tests.sh -gselect=test_save    # only some
```

- **Tests of the save system write to `user://`, which is the player's real save folder.** The script redirects it. Started
  from the editor, GUT does not go through the script, so let save tests protect themselves:

```gdscript
func should_skip_script():
	return false if OS.get_user_data_dir().ends_with("mygame_test") else "Start with ./run_tests.sh"
```

- **GUT leaves out a test script with a syntax error and still ends with 0.** `MINIMUM` in the script catches that. Raise
  it when tests are added. gdUnit4 ended with an error in the same case.
- Commit the `.uid` files that Godot writes beside new scripts.
- **gdUnit4 has no option either.** It runs the files in the order given, so pass one `-a res://test/x_test.gd` per file
  in shuffled order: `godot --headless --path . -s res://addons/gdUnit4/bin/GdUnitCmdTool.gd -a … -a …`. That leaves the
  order inside a file fixed.
- Choose the plugin version that belongs to the Godot version; each has a table in its README.
- Ticks: `await wait_physics_frames(n)` in GUT. With `--fixed-fps 60` the game runs as fast as it can: 120 ticks took 1
  ms instead of 2 s. Sound does not speed up, so a test waiting for `finished` of an `AudioStreamPlayer` fails there.
- Input: `Input.action_press("jump")`, and release it again in the clean-up; or `Input.parse_input_event()` followed by
  `Input.flush_buffered_events()`. Both work with `--headless`.
- Own save folder without the script: an `override.cfg` beside `project.godot` during the run, with `[application]`,
  `config/use_custom_user_dir=true` and `config/custom_user_dir_name="mygame_test"`. There is no command line option.
- Clean-up: `add_child_autofree()` in GUT, `auto_free()` in gdUnit4. Autoloads stay alive between tests: set their
  fields back in `before_each()`.

## Unity

```bash
SEED=$((RANDOM + 1)); echo "order seed $SEED"
Unity -batchmode -projectPath . -runTests -testPlatform PlayMode -randomOrderSeed $SEED \
  -testResults results.xml -logFile test.log
```

- **Order:** `-randomOrderSeed` takes any whole number except 0; the log lists it among the arguments. With it, the
  one-time setup for the whole assembly ran again before almost every test, without it only once, so it must tolerate
  that.
- **Sound:** the audio engine keeps running with `-batchmode`. In PlayMode tests, a setup for the whole assembly is
  enough to mute it:

```csharp
[SetUpFixture]                       // outside of any namespace: applies to all tests of the assembly
public class SilentTests {
    [OneTimeSetUp] public void Mute() => AudioListener.volume = 0f;
}
```

- If the game sets `AudioListener.volume` itself (options menu), it gets loud again. Then let the game's own audio code
  obey a start option such as `-mute`, which also serves built games.
- In an EditMode test, `EnterPlayMode` sets the volume back to 1. Mute after entering.
- `EditorUtility.audioMasterMute` is the mute button of the Game view. It is a preference of the user **for all
  projects**: put the old value back, or leave it alone.
- Do not add `-quit`; the editor would leave before the tests have finished. `-nographics` only for tests without
  rendering.
- The project cannot be open in a second editor. If the user has it open, ask, or test the logic in a plain .NET
  project.
- Time: `Time.captureDeltaTime = 1f / 60f` makes each frame one step, however fast it runs (2 s of game time took 0.02
  s). Set it back to 0. Physics: `Physics.simulationMode = SimulationMode.Script`, then `Physics.Simulate(dt)`. Put the
  mode back.
- Input: `InputTestFixture` of the Input System package (unchecked).
- Repeating: `-repeat 20` runs each test until it fails or the number is reached. `-retry` hides flaky tests; avoid it.
- Leaks to watch: static fields when domain reload is switched off, `DontDestroyOnLoad` objects, `Time.timeScale`,
  `PlayerPrefs`, changed ScriptableObjects (these are even written to disk).
- `Application.persistentDataPath` cannot be redirected: pass the save folder into the save system.

## Unreal

```bash
UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTest MyGame.Logic;Quit" -unattended -nullrhi -nosound \
  -nosplash -ReportExportPath="$OUT" -AbsLog="$OUT/test.log"
```

- `-nosound` is in the list for 4.26 but not in the one for 5.9. Check in the log that no audio device is opened;
  otherwise mute in the test map or through the game's own option.
- `-nullrhi` renders nothing. For tests that need a picture: `-RenderOffScreen`.
- **Order:** no option is documented. The documentation says that tests may run out of order, so they must not rely on
  it. To shuffle, pass the names yourself in random order, `RunTest A+C+B` (whether the order is kept: unchecked), or
  use Low Level Tests, which are built on Catch2.
- `-Deterministic` stands for `-UseFixedTimeStep -FixedSeed`.
- Result: read the JSON in the report folder, not only the exit code.
- From Epic's guidelines: do not assume a state of the game or editor, leave files as you found them, and expect that
  the last run ended badly, so clean up before the test as well.

## Three.js and other browser games

Logic with Vitest or Jest in Node, without a browser. Whole path with Playwright.

```bash
npx vitest run --sequence.shuffle            # prints the seed; repeat with --sequence.seed=<n>
npx playwright test --shuffle                # 1.64 and later; prints the seed; repeat with --shuffle <n>
npx jest --randomize                         # prints the seed; repeat with --seed=<n>
```

- **As the default:** `sequence: { shuffle: true }` under `test` in the Vitest configuration also covers runs from the
  editor. Through an npm script, options need `--`: `npm test -- --sequence.seed=<n>`.
- **Sound:** Playwright passes `--mute-audio` to Chromium only when headless. Set it always, so that `--headed` and
  `--ui` are silent too: `use: { launchOptions: { args: ['--mute-audio'] } }` in the Chromium project. Firefox:
  `firefoxUserPrefs: { 'media.volume_scale': '0.0' }` (unchecked). WebKit has no such option: let the game obey
  `?mute=1`.
- `AudioContext` keeps running with `--mute-audio`, so audio code can still be tested.
- Playwright shuffles single tests only with `fullyParallel: true`, otherwise just the files.
- Ticks: a hook such as `window.__step(1 / 60)` in development mode, as in the skill `game-verify`. Waiting:
  `page.waitForFunction()`, never `waitForTimeout()`.
- Repeating: `--repeat-each 20`. Against hidden flakiness: `--fail-on-flaky-tests` if retries are switched on.
- Each test gets a fresh browser context, so `localStorage` is clean. A server shared by the tests is not.

## Own engine and plain code

| Tool | Random order | Repeat an order |
|---|---|---|
| GoogleTest | `--gtest_shuffle` | `--gtest_random_seed=<n>`, `--gtest_repeat=20` |
| Catch2 | `--order rand` | `--rng-seed <n>` |
| doctest | `--order-by=rand` | `--rand-seed=<n>` |
| pytest | plugin `pytest-randomly`, active once installed | `--randomly-seed=<n>`, printed at the start |
| Go | `go test -shuffle=on` | `-shuffle=<n>`, `-count=20` |
| Rust | `cargo test -- -Z unstable-options --shuffle`, nightly compiler only | `--shuffle-seed <n>` |
| busted (Lua) | `--shuffle` | `--seed=<n>` |

Silent without touching the code, through environment variables:

| Library | Sound off | Window off |
|---|---|---|
| SDL 3 | `SDL_AUDIO_DRIVER=dummy` | `SDL_VIDEO_DRIVER=dummy` |
| SDL 2, pygame | `SDL_AUDIODRIVER=dummy` | `SDL_VIDEODRIVER=dummy` |
| OpenAL Soft | `ALSOFT_DRIVERS=null` | |

Otherwise give the engine an audio backend that does nothing and a start option for it. That is a small class, and it
lets the tests ask which sounds were requested.

## Traps

- **Green without tests.** Wrong folder, wrong filter, a file that does not compile, a run that stops early. Compare the
  number of tests. Exit codes alone prove little, in Godot especially: a broken script or a failed import often ends
  with 0.
- **Silent only in the normal case.** Debugging with a visible window, a single test from the editor, a capture script:
  each way to start the game needs the mute.
- **Cut-off output.** In `command | tail`, the exit code is that of `tail`. Write a log file and read that.
- **Hanging runs.** A dialog, a breakpoint or a missing `-gexit` waits forever. Use `timeout 300 …` (older macOS
  versions need coreutils for it).
- **Parallel runs** share ports, save folders and the import cache. Give each its own, or run one after the other.
