# Iron Comet — Orbital Foundry

One original horizontal arcade shooter level for Linux x86-64. Use `--play`
for native Wayland/Vulkan and ALSA, or `--headless` for deterministic replay.
The desktop path has passed software integration tests only. Fedora/KDE,
physical keyboard input, the target GPU and audible output are still pending.

## Build and check

Use Blood 0.0.28 and Clang. Run from this directory, not its parent.
On the Ubuntu Sprite, `tools/setup-vulkan` installs the locked packages from
`tools/ubuntu-vulkan.lock` and `tools/ubuntu-desktop.lock` under
`~/.local/opt/ironcomet-deps/`. No system packages are changed.
`tools/lavapipe` scopes the local loader, validation layer and CPU driver to
one test command. Don't use this launcher as a desktop default.

```sh
tools/check-vulkan
tools/lavapipe blood test
blood check && blood lint
tools/lavapipe blood build --release -o ironcomet
tools/check-platform  # includes tools/check-level and the preceding suites
```

With system Vulkan, Wayland client and ALSA development libraries, use `blood test` and
`blood build --release -o ironcomet` directly. The complete runtime package
is **ironcomet + data/**, including the offline SPIR-V, QOI and WAV files.
Use `tools/build-atlases`, `tools/build-soundtrack` and `tools/build-shaders`
on the Sprite to regenerate them. See [asset origins](source-art/README.md).

## Play on Fedora 45 / KDE Plasma Wayland

Use the system loader and Radeon driver, **not** `tools/lavapipe` or the
Ubuntu packages. Build with the linker names supplied by `vulkan-loader-devel`,
`wayland-devel` and `alsa-lib-devel`. Run from the package directory, or
supply `--asset-root /absolute/path/to/data`.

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

Audio opens ALSA `default`, not a hardware device. Check that `pipewire-alsa`
is installed and that the game appears in `wpctl status` / `pw-top` while
playing. If output fails, fix routing or explicitly use `--silent`.
`./ironcomet --audio-test` tests the default PCM for 48,000 frames;
`--audio-test --null` uses ALSA's non-audible, unclocked null sink instead.
Only the worker touches the PCM and mixer. The game uses a four-tick,
nonblocking cue queue; the worker writes at most 240 stereo frames at a
time according to device availability. Check dropped batches on exit.

For acceptance, record `rpm -q kwin-wayland mesa-vulkan-drivers pipewire-alsa`,
`vulkaninfo --summary`, the session type, the game's **Wayland GPU** line
(expect RX 9070, not llvmpipe), and PipeWire stream details. Test both modes,
focus changes, resizing, different scale factors, clean close/restarts and
a full playthrough with sound. `--pacing` logs monotonic intervals between
returns from presentation, not physical scanout timestamps. Use `--frames N`
to end after N successful frames; omit for normal play.

## Optional Sprite Wayland integration test

The additional SHA-512 lock `tools/ubuntu-weston.lock` is for Weston 14.0.2
and its local runtime libraries only. No X server or network port is used.
After starting the private service, wait for its `ic-test` socket before
running the check. Remove the service afterward.

```sh
tools/setup-vulkan --with-weston
sprite-env services create ironcomet-weston --cmd "$PWD/tools/test-weston"
tools/check-platform --weston
sprite-env services delete ironcomet-weston
```

This tests Wayland protocol order, presentation, scale change and swapchain
recreation under synchronization validation, both initial fullscreen requests
and windowed launches, silent mode and a process-local null ALSA default.
The kiosk compositor sets the same size in both modes and supplies no physical
keyboard. Listener ABI tests inject key, focus, configure and close events.
None of these checks verifies desktop interaction, GPU pacing or audibility.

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
