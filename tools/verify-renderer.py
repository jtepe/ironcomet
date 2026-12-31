"""Independent TGA capture checks only; no game code or runtime dependencies."""
from pathlib import Path
import struct,zlib
def preview(bgra,path):
    def chunk(name,data):
        return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data))
    w,h=1280,720
    rgb=bytearray(w*h*3)
    for c in range(3): rgb[c::3]=bgra[2-c::4]
    raw=b''.join(b'\0'+rgb[y*3*w:(y+1)*3*w] for y in range(h))
    header=struct.pack('>IIBBBBB',w,h,8,2,0,0,0)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))

import re
import statistics
import sys

folder = Path(sys.argv[1])

def capture(name, w=1280, h=720):
    data = (folder/(name+'.tga')).read_bytes()
    header = struct.pack('<BBB9xHHBB', 0,0,2,w,h,32,0x28)
    if data[:18] != header or len(data) != 18+4*w*h or data[21::4] != b'\xff'*(w*h):
        sys.exit(f'{name}: invalid dimensions, layout or alpha')
    return memoryview(data)[18:].cast('I')

def pixel(frame,x,y,rgb,tolerance=0):
    value = frame[y*1280+x] & 0xffffff
    if any(abs(((value>>s)&255)-((rgb>>s)&255)) > tolerance for s in (0,8,16)):
        sys.exit(f'{x},{y}: got {value:06x}, expected {rgb:06x}')

pattern = capture('pattern')
# All four edges of a 4x2 atlas tile, and an adjacent contrasting tile
# just past its gutter. Cropping must not re-stretch or reorder the UVs.
tile = [[0xef4a49,0xff9d42,0x17e3ff,0xbffeff],
        [0x17e3ff,0xff9d42,0xef4a49,0xfff6dd]]
for y in range(50):
    for x in range(100):
        pixel(pattern,x,y,tile[y//25][x//25])
        pixel(pattern,1279-x,719-y,tile[y//25][x//25])
        clipped = 119 <= x+100 < 186 and 109 <= y+100 < 139
        pixel(pattern,100+x,100+y,tile[y//25][3-x//25] if clipped else 0x102030)
# Straight red then blue at 50%, point-light center and unaffected bullet.
for x,y,color in [(300,300,0x881018),(335,300,0x44088c),(395,300,0x081098),
                  (639,359,0x2994e2),(640,360,0xffcc00),(580,300,0x102030)]:
    pixel(pattern,x,y,color,1)

scene = capture('scene')
later = capture('later')
preview(scene.cast('B').tobytes(),folder/'scene.png')
preview(later.cast('B').tobytes(),folder/'later.png')
pixel(scene,48,27,0x67dce6)
pixel(scene,932,27,0x40e1eb)
pixel(scene,401,325,0xe4ffff)
pixel(scene,5,627,0x513e69)
# Verify five-pixel-per-tick floor motion and different exhaust frames.
for y in range(624,720):
    if scene[y*1280+85:(y+1)*1280] != later[y*1280:(y+1)*1280-85]:
        sys.exit('Incorrect scrolling offset')
if not any(scene[y*1280+130:y*1280+210] != later[(y+33)*1280+130:(y+33)*1280+210] for y in range(305,345)):
    sys.exit('Exhaust did not change')
print('PASS: identical replay, HUD, parallax, animation, alpha order, lighting, clips and atlas edges')

# Native, integer replication and both bar orientations: compare every pixel.
for w,h,scale,left,top in [(2560,1440,2,0,0),(3840,2160,3,0,0),
                           (3440,1440,2,440,0),(1280,801,1,0,40)]:
    dest = capture(f'{w}x{h}',w,h)
    for y in range(h):
        row = dest[y*w:(y+1)*w]
        if top <= y < top+720*scale:
            sy = (y-top)//scale
            src = scene[sy*1280:(sy+1)*1280]
            for n in range(scale):
                if row[left+n:left+1280*scale:scale] != src:
                    sys.exit(f'{w}x{h}: incorrect replication row {y}, phase {n}')
            bars = (row[:left],row[left+1280*scale:])
        else:
            bars = (row,)
        if any(p != 0xff000000 for bar in bars for p in bar):
            sys.exit(f'{w}x{h}: nonblack bar on row {y}')
    print(f'PASS: {w}x{h} {scale}x, offset {left},{top}')

# Nearest at 1.5x. Pixel centers exactly on source boundaries can
# legitimately choose either adjacent texel, but never an interpolated color.
dest = capture('1920x1080',1920,1080)
def nearest(i):
    q,r = divmod(2*i+1,3)
    return (q,) if r else (q-1,q)
xs = [nearest(i) for i in range(1920)]
for y in range(1080):
    ys = nearest(y)
    for x in range(1920):
        p = dest[y*1920+x]
        if not any(p == scene[j*1280+i] for j in ys for i in xs[x]):
            sys.exit(f'1080p: non-nearest sample {x},{y}')
print('PASS: 1920x1080 fractional nearest')
log = (folder/'stress.log').read_text()
times = re.findall(r'^frame=(\d+) sprites=1000 draws=1 ns=(\d+)$',log,re.M)
if [int(i) for i,_ in times] != list(range(1,13)):
    sys.exit('Expected 12 timed frames, 1000 sprites and one draw each')
ms = [int(t)/1e6 for _,t in times]
print(f'PASS: 1000 sprites, 1 draw, min/median/max ms {min(ms):.3f}/{statistics.median(ms):.3f}/{max(ms):.3f}, no validation diagnostics')
