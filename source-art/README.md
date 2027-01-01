Beacon is original pixel art drawn for Iron Comet's milestone 6 sampling test.
The text master lists straight RGBA8 palette entries in hex followed by 32×24
indices in top-down order. Transparent magenta deliberately tests for leaks.
The packaged data/beacon.qoi is a direct transcription: qoif, big-endian
width/height, channels 4, colorspace 0, one FF + RGBA literal per index,
then the eight-byte QOI terminator. No external art or codecs used.

Milestone 7: the fighter, drones, exhaust frames, planet, industrial tiles,
lighting masks and 5×7 alphabet are original Iron Comet renderer test art.
The pixel rows and procedural masters are in atlas.blood. glyphs.txt stores
seven decimal 5-bit rows per character (most significant bit on the left).
Run tools/build-atlases from the project root to regenerate data/orbit.qoi
and data/type.qoi with Blood. Atlas coordinates exclude each tile's
one-pixel extruded border. RGB is straight, not premultiplied.

Milestone 10: the level uses the project's original fighter, smaller scouts,
drones, exhaust, planet, foundry skyline and alphabet from those masters.
foundry.blood extends orbit.qoi to 512×512 with the plated Anvil forge,
solar refinery, heavy gunner, armored locks, energy cell, projectile tiles
and six stages of explosion. render/mission.blood assembles the logo from
the font, rotates the furnace lights and draws the telegraphs and dashboard.
The six sectors and formation timings are hand authored in data/foundry.level.
The project's GLSL in shaders/ is the source of data/shaders/*.spv.

score.blood is the original offline master for all thirteen game WAVs.
Run tools/build-soundtrack. "Induction" is a 32-bar, 150 BPM electronic
loop (51.2 seconds): synthesized bass, glass arpeggios, stereo pad, brass
lead, delay and percussion. The twelve mono cues use swept oscillators,
seeded noise and envelopes. audio/score.blood maps them to game events.
No samples, external recordings, fonts, stock art or third-party codecs
are used. test-signals.blood and tests/fixtures/ remain diagnostic only.
