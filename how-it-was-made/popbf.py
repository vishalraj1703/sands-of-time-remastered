"""Small reader for The Sands of Time's prince.bf (v37 'BIG' archives)."""
import struct
from dataclasses import dataclass

BLOCK = 0x20000

@dataclass
class Entry:
    index: int; key: int; pos: int; size: int; packed: bool; name: str; parent: int

def lzo1x(src, n):
    """LZO1X decoder."""
    ip = 0; out = bytearray(); t = src[0]
    def ext(base):
        nonlocal ip
        while src[ip] == 0:
            base += 255; ip += 1
        base += src[ip]; ip += 1
        return base
    def copy(off, ln):
        s = len(out) - off
        if s < 0: raise ValueError("bad LZO offset")
        if off >= ln: out.extend(out[s:s+ln])
        else: out.extend((bytes(out[s:]) * (ln // off + 1))[:ln])
    state = 0
    if t > 17:
        ip = 1; ln = t - 17; out += src[ip:ip+ln]; ip += ln; state = 4 if ln >= 4 else ln
    while True:
        t = src[ip]; ip += 1
        if t < 16:
            if state == 0:
                ln = (ext(15) if t == 0 else t) + 3
                out += src[ip:ip+ln]; ip += ln; state = 4; continue
            b = src[ip]; ip += 1
            if state == 4: copy((b << 2) + (t >> 2) + 2049, 3)
            else: copy((b << 2) + (t >> 2) + 1, 2)
            state = t & 3
        elif t >= 64:
            b = src[ip]; ip += 1
            copy((b << 3) + ((t >> 2) & 7) + 1, (t >> 5) + 1); state = t & 3
        else:
            if t >= 32:
                ln = (ext(31) if not t & 31 else t & 31) + 2; hi = 1
            else:
                ln = (ext(7) if not t & 7 else t & 7) + 2; hi = 16384 + ((t & 8) << 11)
            d = src[ip] | src[ip+1] << 8; ip += 2
            off = hi + (d >> 2)
            if t < 32 and off == 16384: break
            copy(off, ln); state = d & 3
        if state:
            out += src[ip:ip+state]; ip += state
    if len(out) != n: raise ValueError(f"LZO size {len(out)} != {n}")
    return bytes(out)

def unpack(data):
    pos = 0; out = bytearray()
    while pos + 8 <= len(data):
        d, e = struct.unpack_from("<2I", data, pos)
        if not d or not e: break
        pos += 8; b = data[pos:pos+e]; pos += e
        out += b if d == e else lzo1x(b, d)
        if d < BLOCK: break
    return bytes(out)

def is_packed(b):
    if len(b) < 18: return False
    d, e = struct.unpack_from("<2I", b)
    return 0 < e < d and any(m in b[12:20] for m in (b"\x99\xc0\xff\xee", b"\x99\xc0\xff\xfe"))

def read_index(buf):
    magic, ver, files = struct.unpack_from("<4s2I", buf)
    assert magic == b"BIG\0" and ver in (37, 38), (magic, ver)
    cap = struct.unpack_from("<I", buf, 0x20)[0]
    a, b = 0x44, 0x44 + cap * 8
    res = []
    for i in range(min(files, cap)):
        pos, key = struct.unpack_from("<2I", buf, a + i*8)
        rec = buf[b+i*0x54:b+i*0x54+0x54]
        size = struct.unpack_from("<I", buf, pos)[0]
        res.append(Entry(i, key, pos, size, is_packed(buf[pos+4:pos+36]), rec[20:].split(b"\0")[0].decode("latin1"), struct.unpack_from("<I", rec, 12)[0]))
    return res

def load(buf, e):
    raw = buf[e.pos+4:e.pos+4+e.size]
    return unpack(raw) if e.packed else raw

def records(d):
    p = 0
    while p + 12 <= len(d):
        s, m, k = struct.unpack_from("<3I", d, p)
        if p + 12 + s > len(d): raise ValueError(f"record overruns at {p:#x}")
        yield p, k, p + 12, s
        p += 12 + s

def tex_header(d, o, s):
    """(type, width, height, extra mips, version) for a texture record, else None."""
    if s < 56 or struct.unpack_from("<I", d, o+24)[0] != 0xCAD01234 or struct.unpack_from("<I", d, o+32)[0] != 0xC0DEC0DE: return None
    v, t, w, h, m = struct.unpack_from("<5I", d, o+36)
    return t, w, h, m, v

def decode(d, o, s, pal=None):
    """Top mip as an RGBA PIL image; None for header-only stubs."""
    from PIL import Image
    t, w, h, m, v = tex_header(d, o, s)
    if t in (5, 6, 7):
        b = 8 if t == 5 else 16; a = o + (60 if t == 5 else 56); n = max(1,(w+3)//4)*max(1,(h+3)//4)*b
        if o + s - a < n: return None
        return Image.frombytes("RGBA", (w, h), bytes(d[a:a+n]), "bcn", {5:1,6:2,7:3}[t])
    if t == 0:
        n = w*h*4
        if s - 56 >= n: return Image.frombytes("RGBA", (w, h), bytes(d[o+56:o+56+n]), "raw", "BGRA")
        if s - 56 >= w*h*3: return Image.frombytes("RGB", (w, h), bytes(d[o+56:o+56+w*h*3]), "raw", "BGR").convert("RGBA")
    return None
