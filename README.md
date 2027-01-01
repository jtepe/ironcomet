# Iron Comet — Orbital Foundry

One original horizontal arcade shooter level for Linux x86-64. The current
build runs the whole game from input files, without a window or audio device.
It does **not** yet accept live keyboard input, present frames, or play audio.

## Build and check

Use Blood 0.0.28 and Clang. Run from this directory, not its parent.
On the Ubuntu Sprite, `tools/setup-vulkan` installs the locked packages from
`tools/ubuntu-vulkan.lock` under the user's home directory if needed.
`tools/lavapipe` scopes the local loader, validation layer and CPU driver to
one test command. Don't use this launcher as a desktop default.

```sh
tools/check-vulkan
tools/lavapipe blood test
blood check && blood lint
tools/lavapipe blood build --release -o ironcomet
tools/check-level
```

With a system Vulkan development library, use `blood test` and
`blood build --release -o ironcomet` directly. The complete runtime package
is **ironcomet + data/**, including the offline SPIR-V, QOI and WAV files.
Use `tools/build-atlases`, `tools/build-soundtrack` and `tools/build-shaders`
on the Sprite to regenerate them. See [asset origins](source-art/README.md).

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
