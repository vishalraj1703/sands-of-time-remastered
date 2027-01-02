import mmap,struct,json,re,numpy as np
from popbf import *
from concurrent.futures import ProcessPoolExecutor
SRC='../textures/work/pairs/photo.bf'
def one(a):
    pos,name=a; f=open(SRC,'rb'); f.seek(pos); n,=struct.unpack('<I',f.read(4)); raw=f.read(n)
    try: d=bytes(unpack(raw) if is_packed(raw) else raw)
    except Exception: return name,[]
    out=[]
    try: R=list(records(d))
    except ValueError: return name,[]
    for p,k,o,s in R:
        q=d[o:o+s]
        if q[:4]!=b'.gao' or len(q)<100: continue
        l=struct.unpack_from('<I',q,16)[0]
        if l>200 or 30+l+64>len(q): continue
        nm=q[20:20+l].split(b'\0')[0].decode('latin1')
        M=np.frombuffer(q,'<f4',16,30+l).reshape(4,4)
        if re.search(r'(?i)torch|flam|lamp|brasero|brazier|cand|lant|bougie|fire|feu|lustre|chandel',nm) and np.isfinite(M).all() and 1<np.abs(M[3,:3]).max()<2000: out.append((nm,[round(float(x),2) for x in M[3,:3]],s))
    return name,out
if __name__=='__main__':
    f=open(SRC,'rb'); b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    J=[(e.pos,e.name) for e in read_index(b) if '_wow' in e.name and e.size>3000]
    with ProcessPoolExecutor(6) as P: R=dict(P.map(one,J))
    json.dump(R,open('../textures/work/walls/lights.json','w'))
    import collections
    C=collections.Counter(re.sub(r'\d+','#',nm.split('.gao')[0]) for v in R.values() for nm,p,s in v)
    print(len(J),'level files;',sum(map(len,R.values())),'hits;',sum(1 for v in R.values() if v),'files with any')
    for k,c in C.most_common(70): print(c,k)
