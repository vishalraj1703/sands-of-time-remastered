"""ops.bin + data.bin -> release/patch/remastered.001 ... + checksums.txt ; and counts how much of the new bytes is still original game data"""
import zlib,struct,os,hashlib,sys,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor
W='../release/work/'; O='../release/patch/'; os.makedirs(O,exist_ok=True); C=1<<23; LIM=1500<<20
def z(b): c=zlib.compressobj(6,zlib.DEFLATED,-15); r=c.compress(b)+c.flush(); return struct.pack('<2I',len(b),len(r))+r
for f in glob.glob(O+'remastered.*'): os.remove(f)
st={'n':0,'f':None,'l':0}; H=[]
def out(b):
    while b:
        if st['f'] is None or st['l']==LIM:
            if st['f']: st['f'].close()
            st['n']+=1; st['l']=0; st['f']=open(O+f"remastered.{st['n']:03d}",'wb')
        k=min(len(b),LIM-st['l']); st['f'].write(b[:k]); st['l']+=k; b=b[k:]
out(b'REBORN01')
with ThreadPoolExecutor(6) as ex:
    for n in('ops.bin','data.bin'):
        out(struct.pack('<q',os.path.getsize(W+n))); f=open(W+n,'rb')
        while True:
            L=[x for x in(f.read(C) for _ in range(12)) if x]
            if not L: break
            for r in ex.map(z,L): out(r)
st['f'].close()
def sha(p):
    h=hashlib.sha256(); f=open(p,'rb')
    while b:=f.read(1<<24): h.update(b)
    return h.hexdigest()
with ThreadPoolExecutor(3) as ex: P=sorted(glob.glob(O+'remastered.*')); R=list(ex.map(sha,P))
open(O+'checksums.txt','w',newline='\r\n').write(''.join(f'{r}  {os.path.basename(p)}\n' for p,r in zip(P,R)))
print([(os.path.basename(p),os.path.getsize(p)>>20) for p in P])
