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
