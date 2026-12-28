"""better packer for the game's files (longer search), same format; every block is unpacked again and compared"""
import struct,numpy as np,numba
from popbf import *
@numba.njit(cache=True)
def key(s,i): return ((np.int64(s[i])|np.int64(s[i+1])<<8|np.int64(s[i+2])<<16)*np.int64(506832829)>>11)&0xffff
@numba.njit(cache=True)
def add(s,i,n,H,P):
    if i+3<=n:
        k=key(s,i)
        if H[k]!=i: P[i]=H[k]; H[k]=i
@numba.njit(cache=True)
def best(s,i,n,H,P):
    if i+3>n: return 0,0,0
    c=H[key(s,i)]; bl=0; bo=0; bs=0
    if c==i: c=P[i]
    for _ in range(96):
        if c<0 or i-c>=49000: break
        l=0
        while i+l<n and s[c+l]==s[i+l]: l+=1
        of=i-c
        if l>=3:
            if l<=8 and of<=2048: g=l-2
            elif l>=4: g=l-3-(1 if l>(33 if of<=16384 else 9) else 0)
            else: g=0
            if g>bs: bs=g; bl=l; bo=of
        c=P[c]
    return bl,bo,bs
@numba.njit(cache=True)
def _lzo2(src, out):
    n = len(src); H = np.full(1 << 16, -1, np.int64); P = np.full(n + 1, -1, np.int64); o = 0; lit = 0; i = 0; first = True
    while True:
        ln = 0; off = 0
        if i < n:
            ln, off, sc = best(src, i, n, H, P)
            if ln:
                while i + 1 < n:                       # a longer match one byte later is worth a literal
                    add(src, i, n, H, P); l2, o2, s2 = best(src, i+1, n, H, P)
                    if s2 > sc + 1: i += 1; ln, off, sc = l2, o2, s2
                    else: break
                for j in range(i+1, min(i+ln, n)): add(src, j, n, H, P)
            else: add(src, i, n, H, P)
        if ln == 0 and i < n: i += 1; continue
        r = i - lit                                   # pending literals
        if r:
            if first and r <= 238: out[o] = 17 + r; o += 1
            elif r <= 3 and not first: out[o-2] |= r
            elif r <= 18 and r > 3: out[o] = r - 3; o += 1
            else:
                out[o] = 0; o += 1; e = r - 18
                while e > 255: out[o] = 0; o += 1; e -= 255
                out[o] = e; o += 1
            for j in range(lit, i): out[o] = src[j]; o += 1
            first = False
        if i >= n: break
        if ln <= 8 and off <= 2048:
            out[o] = ((ln-1) << 5) | (((off-1) & 7) << 2); out[o+1] = (off-1) >> 3; o += 2
        else:
            if off <= 16384: base = 32; mx = 31; d = (off-1) << 2
            else: base = 16 | (((off-16384) & 0x4000) >> 11); mx = 7; d = ((off-16384) & 0x3fff) << 2
            if ln - 2 <= mx: out[o] = base | (ln-2); o += 1
            else:
                out[o] = base; o += 1; e = ln - 2 - mx
                while e > 255: out[o] = 0; o += 1; e -= 255
                out[o] = e; o += 1
            out[o] = d & 255; out[o+1] = d >> 8; o += 2
        i += ln; lit = i
    out[o] = 17; out[o+1] = 0; out[o+2] = 0
    return o + 3

def pack(data):
    res=bytearray()
    for p in range(0,len(data),BLOCK):
        b=data[p:p+BLOCK]; buf=np.zeros(len(b)*2+64,np.uint8); n=_lzo2(np.frombuffer(b,np.uint8),buf); e=buf[:n].tobytes()
        if n>=len(b): e=b
        else: assert lzo1x(e,len(b))==b,"compression check failed"
        res+=struct.pack("<2I",len(b),len(e))+e
    return bytes(res)+bytes(4)
