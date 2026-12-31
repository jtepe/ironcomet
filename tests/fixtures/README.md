# Mixer test fixtures

These are original non-musical test signals, not game assets or music.
`source-art/test-signals.blood` synthesizes 14,400 mono PCM16 frames per file at
48 kHz. `tools/check-audio` rebuilds them before the integration test.
The chirp sweeps downward; the noise burst uses a fixed seed. The first
pair is hard-panned with a six-tick offset. The second pair starts together
at tick 36, centered, with separate gains and half master volume.
