# Starting, capturing and reading the log

Contents: Godot · Unity · Unreal · Three.js and other browser games · Own engine, or no way in · Traps

Checked at the end of December 2026 against the documentation of Godot (stable), Unity 6.7, Unreal 5.9 and Playwright.
The Godot command (4.8) and the Playwright sample (Chromium 156) were also run, on macOS. Entries marked (unchecked) are
from general knowledge. Look at the installed version (`--help`, its documentation) before relying on a flag. First
search the project: it may already have a capture script, a test scene or a debug camera.

## Godot

The built-in movie writer is the simplest burst of all engines: fixed time step, every frame saved, no code needed.

```bash
godot --path . --write-movie "$OUT/frame.png" --fixed-fps 60 --quit-after 120 --log-file "$OUT/run.log" res://scenes/test.tscn
```

- A `.png` name gives a numbered image sequence plus a `.wav`; `.avi` gives a video. Create the folder first.
- `--quit-after` counts frames from the start, including loading. For a still
  scene, capture more and look at the last second; for a fault while walking, keep the whole walk.
- The frames have the project's window size. `--resolution` is documented for this, but had no effect on the frames in
  4.8. A temporary `override.cfg` beside `project.godot` works: `[display]`, then `window/size/viewport_width=1280` and
  `window/size/viewport_height=720`. Delete it afterwards.
- Not with `--headless`: that uses a dummy display, so there is nothing to capture. It is right for tests and imports.
- A fresh checkout has to import its assets once: `godot --headless --path . --import`.
- One picture from inside the game: wait for `RenderingServer.frame_post_draw`, then
  `get_viewport().get_texture().get_image().save_png(path)`.
- Movement during the capture: nobody presses keys, so let a small wrapper scene do it, in a copy of the project or
  development only. Its `_ready()` loads the real scene as a child and calls `Input.action_press("ui_right")` with the
  game's own action name. Start the wrapper instead of the real scene.
- Own parameters go after `--` and are read with `OS.get_cmdline_user_args()`.
- Check with the renderer that ships: `--rendering-method forward_plus`, `mobile` or `gl_compatibility`.
- Speed: `--print-fps`, `--gpu-profile`, `--disable-vsync`.

## Unity

There is no capture flag; put a small component into a development build or a test scene.

```csharp
// Development only. Start: MyGame -capture <folder> -screen-width 1280 -screen-height 720 -screen-fullscreen 0 -logFile <file>
IEnumerator Capture(string dir, int frames) {
    Time.captureDeltaTime = 1f / 60f;              // fixed step, however long saving takes
    for (int i = 0; i < frames; i++) {
        yield return new WaitForEndOfFrame();
        var t = ScreenCapture.CaptureScreenshotAsTexture();
        File.WriteAllBytes($"{dir}/frame{i:D4}.png", t.EncodeToPNG());
        Destroy(t);
    }
    Application.Quit(0);
}
```

- `ScreenCapture.CaptureScreenshot(path)` takes one picture of the final image. Relative paths start at the project
  folder on desktop, and at `Application.persistentDataPath` on phones.
- `captureDeltaTime` does not affect `Time.unscaledTime`; animations based on that run on in real time.
- `-batchmode` in a built game displays nothing, and `-nographics` starts no graphics device at all. Capture in a normal
  window.
- Log: `-logFile <file>`, or `-logFile -` for the console. With `-nographics` there is no log unless `-logFile` is
  given.
- Editor without a window: `-batchmode -projectPath … -executeMethod Class.Method -logFile -`. Do not combine
  `-runTests` with `-quit`: the editor then quits before the tests have finished.
- The same project cannot be open in two editors at once. If the user has it open, use a build or ask.

## Unreal

```bash
UnrealEditor <Project>.uproject <Map> -game -windowed -ResX=1280 -ResY=720 -Deterministic -AbsLog="$OUT/run.log" -ExecCmds="HighResShot 1280x720"
```

- `-Deterministic` stands for `-UseFixedTimeStep -FixedSeed`. `-RenderOffScreen` renders without a window; `-nullrhi`
  renders nothing.
- `HighResShot 2` or `HighResShot 1920x1080` in the console takes one picture, `Shot` a normal one. They land in
  `Saved/Screenshots/<Platform>/`.
- `-ExecCmds` runs at the start, often before the level has finished streaming. For a reliable time, call the command
  from the level or a test after loading.
- Burst: `-dumpmovie` exists as a flag (behavior unchecked); Movie Render Queue is the maintained way for sequences
  (unchecked).
- Speed: `stat unit`, `stat gpu`, Unreal Insights (unchecked).

## Three.js and other browser games

Playwright starts the page, takes the pictures and hears the errors.

```js
import { chromium } from 'playwright';
const errors = [];
const browser = await chromium.launch({ channel: 'chromium' });       // new headless mode: uses the real GPU
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });   // shader errors arrive here
page.on('pageerror', e => errors.push(String(e)));                               // uncaught exceptions
await page.goto('http://localhost:5173/?seed=1&cam=pier&time=18');
await page.waitForFunction(() => window.__ready === true);
for (let i = 0; i < 60; i++) {
  await page.evaluate(() => window.__step(1 / 60));                   // advance and render exactly one frame
  await page.screenshot({ path: `${out}/frame${String(i).padStart(4, '0')}.png` });
}
await browser.close();
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
```

- `__ready` and `__step` are hooks you add to the game in development mode: stop the normal loop, then update and render
  with the given time step. Without `__step`, screenshots come at uneven times and are useless as a burst.
- Without changes to the game: `browser.newContext({ recordVideo: { dir } })`; the file is written when the context is
  closed. The video is compressed, so fine flicker may get lost.
- **Which GPU?** Without `channel: 'chromium'` Playwright starts a separate headless shell, which rendered on the CPU in
  our test (SwiftShader), while the new headless mode used the real GPU. Read the name through
  `WEBGL_debug_renderer_info` and log it. With SwiftShader, frame times mean nothing, and fine differences in the
  picture may come from it.
- WebGPU needs a secure page (`https` or `localhost`). If `navigator.gpu` is still missing, try `headless: false`.
- `canvas.toDataURL()` gives an empty picture unless the frame was drawn in the same task or `preserveDrawingBuffer` is
  set. `page.screenshot()` avoids the question.

## Own engine, or no way in

- Own engine: write the back buffer to PNG after the last pass and before the swap, controlled by a start parameter.
- A finished program or a console: record the screen with the operating system's tool or a capture card, then give the
  video to `burst.py`. Record at the display's refresh rate and with a high bit rate, otherwise compression hides or
  adds flicker.
- Phone: `adb exec-out screencap -p`, `adb shell screenrecord`, `xcrun simctl io booted screenshot` / `recordVideo`
  (unchecked). A simulator does not show the speed or the GPU faults of the device.
- If nothing works, say so, and ask the user for a short recording from an exact place, with exact steps.

## Traps

- **Too early.** The first frames show loading, missing textures, compiling shaders and unsettled exposure. Wait for the
  ready signal or drop the first second.
- **An old build.** Check the time stamp of the build, or show the commit in the window. Many "unfixed" bugs are stale
  builds.
- **Fixed time step hides stutter and time-step bugs.** Use it for looks. Check feel and speed in real time, and
  movement also at 30 and 144 fps.
- **Another window, sleep or a permission dialog** can end up in the picture. Capture from inside the game, not from the
  desktop.
- **Sound.** Someone may be working at this computer: capture without sound unless sound is what you check. How to switch it
  off in each engine: skill `game-test-writer`, if installed.
- **Leftover processes.** End the game you started, by its process id, also after a failure.
