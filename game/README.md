# Simulation fixture (milestone 9)

From `~/src/ironcomet`, run `tools/check-simulation` to rebuild and check the complete offscreen suite. For the fixed six-second diagnostic alone, run `tools/lavapipe ./ironcomet --sim-test [--capture] [LEVEL]`. The default is `tests/fixtures/simulation.level`. The fixture uses seed 9427 and scripted inputs from `game/replay.blood`. It writes `artifacts/simulation.wav` on both paths. `--capture` also writes five `artifacts/sim-*.tga` frames; the checker makes PNG previews. These are test assets, not the full level or its soundtrack.

## Level rows

UTF-8 text, maximum 256 KiB. Skip empty lines and whole lines beginning with `#` after trimming. Each of at most 4,096 events occupies one row of up to 256 trimmed bytes. Use five whitespace-separated fields:

```
# tick archetype x y amount
0 gunner 1220 180 3
90 energy 1260 348 1
120 bulkhead 1280 544 160
```

Ticks are zero-based, nondecreasing integers in 0..1,000,000. Equal ticks spawn in file order before movement. Coordinates are centers in virtual pixels, x=0..1536, y=72..624; positive y is downward. Offscreen x permits staging. The last column depends on the archetype:

- `scout` or `gunner`: 1..8 ships in a staggered column. Each successive row is 60 pixels lower; odd rows start 36 pixels farther right. All starting center heights must be in 112..584. Scouts have one hit point and award 100 points, gunners three and 250. Only gunners shoot, with seeded reload timing.
- `energy`: 1..5 charges. A pickup advances the highlighted meter by that many slots. Hold out for another pickup to change selection, or press X to spend the selected cost. The bank holds 15. Slots cost 1 double, 2 laser, 3 missiles, 4 shield, 5 drones. An already equipped slot costs nothing and does not reactivate. A shield is consumed by one hit.
- `bulkhead`: even height from 16 to 552, entirely inside y=72..624. Solid width is 48. A bulkhead blocks projectiles and damages the player. The decorative towers in the background are not solid.

## Tick contract

Use `game.start(seed)` once per run. Feed `game.step` one `game.Input` snapshot per tick (direction booleans, Z held as `fire`, X held as `activate`; the simulation detects X edges). `Accumulator.advance(elapsed_ns)` returns up to five ticks per call and retains fractional phase in billionths of a tick. No clock or output device is read by the simulation. Render from `render.gameplay(state, fraction)`; `1.0` shows the latest position. Consume `state.sounds` before the next tick clears it. Sound logs label the zero-based input tick; captures count **completed** ticks. `game.checksum` is a regression diagnostic for this pinned compiler and state layout, not a portable serialization format.

Transient limits are 64 enemies, 64 terrain/pickup objects, 256 shots and 64 sound events per tick; excess requests are discarded in insertion order. Sweeps test relative motion and resolve the first obstruction, with terrain winning an exact tie. Death removes control for 45 ticks; respawn grants 90 ticks of immunity. At zero lives state advancement stops. No menu, retry or boss logic is part of the fixture.
