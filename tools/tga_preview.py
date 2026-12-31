"""Lossless preview of validated 1280x720 top-down TGA payloads."""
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
