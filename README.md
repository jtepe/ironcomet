# Iron Comet — Orbital Foundry

<p align="center">
  <img src="docs/gameplay.gif" alt="Iron Comet gameplay: the fighter battles through Last Press and dodges Anvil’s beam">
</p>

One original horizontal arcade shooter level for Linux x86-64. Use `--play`
for native Wayland/Vulkan and ALSA, or `--headless` for deterministic replay.
The desktop path has passed software integration tests only. Testing on a
Wayland desktop with physical keyboard input, hardware rendering and audible
output is still pending.

## Build and check

Native builds require **Blood 0.0.30** (pinned in `package.blood`),
**Clang 16 or newer**, a system linker and the C development libraries.
Blood uses Clang to link the game. To upgrade an existing Blood installation,
run `blood toolchain install 0.0.30` and verify `blood --version` from the
repository root.
Put `clang` on `PATH` or set `BLOOD_CC=/path/to/clang` for Blood commands.
The `tools/check-bindings` script calls `clang` directly, so the full check
suite needs it on `PATH` even if `BLOOD_CC` is set.

Run commands from the repository root. With system Vulkan, Wayland client
and ALSA development libraries, run `blood test` and
`blood build --release -o ironcomet` directly.

### Headless Ubuntu setup

The headless checks use software rendering and need no desktop session or
physical GPU. The pinned packages target Ubuntu 26.04 (amd64); other
Ubuntu-based systems need compatible system libraries. Setup requires Bash,
curl, dpkg, GNU coreutils, xargs and Python 3.

Install Blood separately. On Ubuntu, install the native toolchain and
check that `clang` reports version 16 or newer:

```sh
sudo apt install clang build-essential
clang --version
```

`tools/setup-vulkan` does not install the compiler or linker. It extracts
the packages listed in
`tools/ubuntu-vulkan.lock` and `tools/ubuntu-desktop.lock` under
`~/.local/opt/ironcomet-deps/`. No system packages are changed.
`tools/lavapipe` scopes the local loader, validation layer and CPU driver to
one test command. Don't use this launcher as a desktop default.

```sh
tools/setup-vulkan
tools/check-vulkan
tools/lavapipe blood test
blood check && blood lint
tools/lavapipe blood build --release -o ironcomet
tools/check-platform  # includes tools/check-level and the preceding suites
```

The complete runtime package is **ironcomet + data/**, including the offline SPIR-V, QOI and WAV files.
Use `tools/build-atlases`, `tools/build-soundtrack` and `tools/build-shaders`
after headless setup to regenerate them. See [asset origins](source-art/README.md).

## Play on Linux with Wayland

Use your system's Vulkan loader and a driver that supports Wayland presentation.
To build from source, follow [Build and check](#build-and-check). The compiled
game does not require Clang. Run from the package directory, or supply
`--asset-root /absolute/path/to/data`.

```sh
blood build --release -o ironcomet
env -u DISPLAY ./ironcomet --play
./ironcomet --play --windowed --pacing
./ironcomet --play --silent
```

Default is fullscreen. F11 toggles windowed/fullscreen; use the compositor's
resize and close controls (e.g. Alt+F4 to quit). Enter starts or retries,
arrows move, hold Z to fire, X spends energy, Escape pauses/resumes, and N
starts fresh from pause or an end screen. These are physical key positions.
Focus loss releases held controls and pauses active play. Requires xdg-shell,
wl_compositor v4+ and a wl_seat v5+ keyboard. Buffer scale uses the v6 surface
preference or the largest entered v3 output scale on older compositors.
The Vulkan device needs FIFO, swapchain transfers and nearest blit support
to BGRA8 or RGBA8 UNORM. Resize never changes the 1280×720 simulation.

Audio opens ALSA `default`, not a hardware device. If you use PipeWire,
check that its ALSA plugin is installed and that the game appears in
`wpctl status` or `pw-top` while playing. If output fails, fix routing or explicitly use `--silent`.
`./ironcomet --audio-test` tests the default PCM for 48,000 frames;
`--audio-test --null` uses ALSA's non-audible, unclocked null sink instead.
Only the worker touches the PCM and mixer. The game uses a four-tick,
nonblocking cue queue; the worker writes at most 240 stereo frames at a
time according to device availability. Check dropped batches on exit.

For acceptance, record the Wayland compositor and version, `vulkaninfo --summary`,
the game's **Wayland GPU** line and the audio output in use. Test both modes,
focus changes, resizing, different scale factors, clean close/restarts and
a full playthrough with sound. `--pacing` logs monotonic intervals between
returns from presentation, not physical scanout timestamps. Use `--frames N`
to end after N successful frames; omit for normal play.

## Optional headless Wayland integration test

The additional SHA-512 lock `tools/ubuntu-weston.lock` is for Weston 14.0.2
and its local runtime libraries only. No X server or network port is used.
In one terminal, install the additional packages and start Weston:

```sh
tools/setup-vulkan --with-weston
tools/test-weston
```

Leave Weston running. In a second terminal, from the repository root,
check for the private Wayland socket and run the suite:

```sh
test -S "$HOME/.local/opt/ironcomet-deps/runtime/ic-test" && tools/check-platform --weston
```

If the socket is not ready, check the Weston log in the first terminal and
retry. Stop Weston with Ctrl+C when the suite finishes.

This tests Wayland protocol order, presentation, scale change and swapchain
recreation under synchronization validation, both initial fullscreen requests
and windowed launches, silent mode and a process-local null ALSA default.
The kiosk compositor sets the same size in both modes and supplies no physical
keyboard. Listener ABI tests inject key, focus, configure and close events.
None of these checks verifies desktop interaction, GPU pacing or audibility.

## Capture gameplay GIFs

Install Pillow 9.1+ for Python 3 (`sudo apt install python3-pil` on Ubuntu).
After the [headless setup](#headless-ubuntu-setup), run:

```sh
# Rebuild the two-clip GIF at the top of this README.
tools/build-preview

# Capture a custom five-second clip.
tools/capture-gif --replay tests/victory.replay --start 9990 \
  --duration 5 --fps 20 --width 640 --output artifacts/last-press.gif
```

`--start` is a simulation tick (60 per second). Repeat it to join clips in
order; `--duration` applies to each clip. Captures longer than 128 frames are
batched automatically. Both commands build a temporary release executable,
remove raw frames after use and only replace the GIF after encoding succeeds.
Add `--system` to either command to use system libraries and a Vulkan driver
instead of the local Lavapipe setup.

## Replay

```sh
# Only the simulation: no Vulkan calls, no graphics or audio data needed.
tools/lavapipe ./ironcomet --headless --replay tests/victory.replay --seed 9427 --frames 11800

# Run from anywhere, e.g. outside the source tree.
root="$HOME/src/ironcomet"
"$root/tools/lavapipe" "$root/ironcomet" --headless --asset-root "$root/data" \
  --replay "$root/tests/victory.replay" --seed 9427 --frames 11800 \
  --capture-dir /tmp/foundry --capture-ticks 0,250,10166,11070,11340,11388,11700 \
  --wav /tmp/foundry/mix.wav
```

`--headless` comes first. Supply `--replay FILE` and `--frames N` (1..36000
ticks at 60 Hz). Seed defaults to 9427. The asset root defaults to `data`
relative to the working directory; other input and output paths are independent.
Without `--capture-dir` the renderer stays off. With it, capture the last frame
or specify up to 128 increasing, comma-separated completed ticks in 0..N.
Each selected tick renders independently to a 1280×720 top-down TGA.
`--wav FILE` independently enables 48 kHz PCM16 stereo export, 800 sample
frames per input tick. Create the output parent first unless it is the capture
directory. The 10-minute run limit bounds the in-memory WAV export.

`tools/check-level` regenerates assets, rebuilds, runs the earlier regression
suites and checks a copied release from a different working directory. See
`artifacts/mission/` for the full mix and PNG previews, including title (0),
pause (1610), each sector (250, 2040, 4050, 6270, 7580, 10166), gun phase
(11070), rail lock (11340), beam (11388), victory (11700) and game overs
(1040 and 11590). With no arguments the executable still prints the Vulkan
loader report. See [game notes](game/README.md) for controls and file formats.
