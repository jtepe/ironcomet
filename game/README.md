# Orbital Foundry

## Mission and replay format

`game.title(seed)` creates the title screen. Call `game.update` once per
60 Hz tick with `game.Keys`, consume `world.sounds` once, then optionally
draw `render.mission` at a presentation fraction. The mission owns the world,
bounded explosion history, boss, menu edges and one in-memory gameplay
checkpoint. No renderer, mixer or filesystem state is in that checkpoint.

A replay (UTF-8, 256 KiB maximum) is a list of strictly increasing,
zero-based input ticks followed by the **entire** set of held keys, or
`-` to release all. Empty lines and whole-line # comments are ignored.
A row holds until the next change, initially no keys. For example:

```
0 enter
1 z
285 z x
286 z
300 up z
320 -
```

Use `left right up down` to steer, hold `z` for fire and tap `x` to buy
the highlighted slot. Each pip below a gold cell advances the selector once.
`enter` launches, retries after defeat, or starts a new game after victory.
`esc` toggles pause; `n` starts fresh from pause or either end screen.
Menu commands are rising-edge triggered. Paused ticks are silent and hold
the mixer cursor. Replay time continues; gameplay time freezes on menus.
An event logged at input tick K starts at sample frame K×800 and its state
is visible at capture K+1. Frame 0 shows the title.

`data/foundry.level` uses the grammar below plus a required last row
`10800 boss anvil - -`. Leave at least 560 ticks after gunners, 330 after
scouts and 320 after objects for the approach to clear. The six 30-second
sectors introduce the equipment chain, then alternate high/low locks, paired
escorts and tighter gates. Even the fast locks are 130 ticks apart; traversing
the playable height takes 86 ticks. Gunner muzzles light before firing.

The boss checkpoint retains the approach's lives, upgrades, score, player
position and RNG but clears transient shots and effects before the entrance.
Defeat permits unlimited retries there, or from wave one if not yet reached.
New games discard the checkpoint and reseed. Aim at the luminous core:
Anvil's twin guns telegraph a spread for 48 ticks, then fire an aimed follow-up.
Below half armor the core turns pink, the spread staggers, and a rail locks
onto the pilot's lane. Move outside the marked band within 60 ticks and stay
clear for 24 ticks. Destroying the core awards 10,000 points.

## Simulation fixture (milestone 9)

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
