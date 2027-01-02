"""every level with the new light -> pairs/<name>.bf (copy of photo.bf, never written itself). Packed levels stay in their own place when they fit.
python gradeall.py <out name>"""
import sys,os,re,json,struct,mmap,shutil,time,collections,numpy as np
from concurrent.futures import ProcessPoolExecutor
SRC='../textures/work/pairs/photo.bf'

def lights():
    R=json.load(open('../textures/work/walls/lights.json')); A=collections.defaultdict(list)
    for name,v in R.items():
        for nm,p,s in v:
            q=A[name[:2]]
            if all(np.linalg.norm(np.subtract(p,x))>1.4 for x in q): q.append(p)
    return A

def work(a):
    pos,name,torch=a
    import numba; numba.set_num_threads(2)
    import gradest; from popbf import unpack,is_packed; from lzo2 import pack
    gradest.MODE='all'; gradest.TORCH=torch
    f=open(SRC,'rb'); f.seek(pos); n,=struct.unpack('<I',f.read(4)); raw=f.read(n)
    if not is_packed(raw): return pos,name,None,'not packed',(0,0,0)
    try:
        d=bytes(unpack(raw)); o,stat,k=gradest.level(d)
        if o is None or o==d: return pos,name,None,'nothing lit',(0,0,0)
        pk=pack(o); assert unpack(pk)==o
        return pos,name,pk,'',stat
    except Exception as e: return pos,name,None,'ERR '+type(e).__name__+' '+str(e)[:60],(0,0,0)

if __name__=='__main__':
    # the file is written again from the start with no gaps: the lit levels are a little bigger and it may not pass 4096 MB
    from popbf import read_index
    T=f'../textures/work/pairs/{sys.argv[1]}.bf'; t0=time.time()
    fh=open(SRC,'rb'); b=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ); I=read_index(b); cap,=struct.unpack_from('<I',b,0x20)
    gr=next(e for e in I if e.name=='size.grs'); gs,=struct.unpack_from('<I',b,gr.pos); g=bytearray(b[gr.pos:gr.pos+4+gs]); at={struct.unpack_from('<I',g,4+u)[0]:u for u in range(0,gs-7,8)}
    by=collections.defaultdict(list)
    for e in I: by[e.pos].append(e)
    A=lights(); J={}
    for e in I:
        if '_wow' in e.name and e.size>3000: J.setdefault(e.pos,(e.pos,e.name,A.get(e.name[:2],[])))
    order=sorted(p for p in by if p!=gr.pos); print('level files',len(J),'light places',sum(map(len,A.values())),flush=True)
    done=0; why=collections.Counter(); errs=[]; grew=0
    with open(T+'.tmp','wb') as o, ProcessPoolExecutor(6) as pool:
        o.write(b[:order[0]]); end=order[0]; q=collections.deque(J[p] for p in order if p in J); F={}; k=0
        def put(p,data):
            global end
            o.seek(end); o.write(data); o.write(bytes(-len(data)%2048))
            for e in by[p]: o.seek(0x44+e.index*8); o.write(struct.pack('<I',end))
            end+=(len(data)+2047)//2048*2048; assert end<2**32,'game file full at %d of %d levels'%(k,len(J))
        for p in order:
            if p not in J: put(p,b[p:p+4+max(e.size for e in by[p])]); continue
            while q and len(F)<14: j=q.popleft(); F[j[0]]=pool.submit(work,j)
            _,name,pk,err,stat=F.pop(p).result(); k+=1; old=max(e.size for e in by[p])
            if pk is None:
                why[err.split()[0]]+=1
                if err.startswith('ERR'): errs.append((name,err))
                put(p,b[p:p+4+old])
            else:
                S=len(pk); pk+=bytes(-(S+4)%2048); grew+=len(pk)-old; put(p,struct.pack('<I',len(pk))+pk); done+=1
                for e in by[p]: o.seek(0x44+cap*8+e.index*0x54); o.write(struct.pack('<I',len(pk))); struct.pack_into('<I',g,4+at[e.key]+4,S)
            if k%20==0: print(k,'/',len(J),'lit',done,'grew MB',grew>>20,'at MB',end>>20,'%.0fs'%(time.time()-t0),flush=True)
        put(gr.pos,bytes(g))
    os.replace(T+'.tmp',T)
    c=open(T,'rb'); m=mmap.mmap(c.fileno(),0,access=mmap.ACCESS_READ); N=read_index(m)
    assert len(N)==len(I) and all(e.pos+4+e.size<=len(m) for e in N)
    for x,y in zip(I,N):
        if x.name!='size.grs' and not ('_wow' in x.name): assert x.size==y.size and b[x.pos+4:x.pos+68]==m[y.pos+4:y.pos+68],x.name
    print('DONE lit',done,'left as they were',dict(why),'size MB',len(m)>>20,'%.0fs'%(time.time()-t0))
    for x in errs[:20]: print(x)
