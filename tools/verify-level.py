"""Independent acceptance checks; no game or runtime code."""
from array import array
from collections import defaultdict
from pathlib import Path
import re
import struct
import sys
import wave

from tga_preview import preview

tmp, out = map(Path, sys.argv[1:])
def check(condition, reason):
    if not condition:
        sys.exit(reason)

def states(log):
    result = {}
    lines = (tmp/log).read_text().splitlines()
    for line in lines:
        if line.startswith('frame '):
            _, n, rest = line.split(' ', 2)
            result[int(n)] = rest
        if not line.startswith('Saved '):
            continue
        n = int(re.search(r'tick=(\d+)', line)[1])
        path = out/f'frame-{n}.tga'
        data = path.read_bytes()
        check(data[:18] == struct.pack('<BBB9xHHBB',0,0,2,1280,720,32,40)
              and data[21::4] == b'\xff'*(1280*720), f'Invalid capture: {n}')
        preview(data[18:],path.with_suffix('.png'))
    return result

win, defeat, retry = map(states, ['win','defeat','retry'])
check(win[1] == defeat[1051] == retry[14001] and 'saved=false tick=0 score=0 lives=3' in win[1], 'dirty new game')
check('Mode.Defeat paused=false saved=false' in defeat[1033], 'expected early defeat')
check(win[1601].replace('paused=true','paused=false') == win[1631], 'pause changed world')
check(win[10832] == retry[11601] == retry[12801] and 'saved=true tick=10800 score=32150 lives=2' in win[10832], 'bad boss restore')
check('Mode.Defeat paused=false saved=true' in retry[11588] and 'overdrive=true' in retry[11588], 'expected rail defeat')
check(retry[12773] == retry[13973] and 'Mode.Defeat' in retry[12773], 'repeated retry diverged')
check('overdrive=true' in win[11228] and 'Mode.Victory' in win[11633] and 'score=42150' in win[11800], 'win trace diverged')
print('PASS: pause, defeat, two boss phases, victory, both retry paths and clean first wave')

def pcm(path, channels):
    with wave.open(str(path),'rb') as w:
        check((w.getnchannels(),w.getsampwidth(),w.getframerate()) == (channels,2,48000), f'format: {path}')
        return array('h', w.readframes(w.getnframes()))

bank = Path('data/audio')
music = pcm(bank/'induction.wav',2)
mix = pcm(out/'full.wav',2)
check(len(mix)==11800*1600 and len(music)==2457600*2, 'audio length')
check(max(mix)<32767 and min(mix)>-32768, 'clipped mix')
names = dict(zip('Fire EnemyFire Kill Pickup Upgrade Absorb Death Respawn Lock Beam Breach Clear'.split(),
                 'pulse spit shred charge upgrade deflect wreck launch alarm ray rupture clear'.split()))
clips = {key:pcm(bank/(name+'.wav'),1) for key,name in names.items()}
events = defaultdict(list)
ticks = defaultdict(list)
for t, cue, x in re.findall(r'^event (\d+) Cue\.(\w+) x=(-?\d+)', (tmp/'dry').read_text(), re.M):
    ticks[cue].append(int(t))
    events[int(t)].append((cue,int(x)))
check(ticks.keys()==names.keys() and ticks['Lock']==[11317,11527] and ticks['Beam']==[11377,11587]
      and ticks['Breach']==[11227] and ticks['Clear']==[11632], 'boss cue timing')
# Compute independent reference samples at the start, middle and end of
# every tick, including active tails over pause and all three loop seams.
active = []
cursor = 0
for tick in range(11800):
    if 1600<=tick<1630:
        check(not any(mix[tick*1600:(tick+1)*1600]), 'pause not silent')
        continue
    if tick==10831:
        active.clear()
    active = [v for v in active if cursor-v[0] < len(v[1])]
    for cue,x in events[tick]:
        gain = 0.16 if cue in ('Fire','EnemyFire') else 0.35 if cue=='Kill' else 0.72
        pan = max(-0.8,min(0.8,x/800-0.8))
        active.append((cursor,clips[cue],(gain*min(1,1-pan),gain*min(1,1+pan))))
    check(len(active)<=16, 'unexpected voice pressure')
    for i in (0,31,271,400,693,799):
        for ch in (0,1):
            value = music[(2*(cursor+i)+ch)%len(music)]
            value += sum(w[cursor+i-start]*g[ch] for start,w,g in active)
            check(abs(mix[tick*1600+2*i+ch]-value)<=1, f'mix timing tick={tick} sample={i} channel={ch}')
    cursor += 800
print(f'PASS: {sum(map(len,ticks.values()))} cues across {len(ticks)} effects, {len(mix)//2} stereo frames; music, pause, pan and timing')
