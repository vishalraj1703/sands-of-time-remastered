"""makes the patch: python pk_make.py  -> ../release/work/{target.bin,ops.bin,data.bin}
target = our prince.bf without the leftovers between files + the 5 outfit files.
ops: list of 'zeros', 'copy from the player's original', 'copy from what is already written', 'new bytes' (data.bin)."""
import mmap,sys,os,time,struct,numpy as np,numba
from popbf import read_index
W='../release/work/'; T=W+'target.bin'; t0=time.time(); say=lambda *a:print('%.0fs'%(time.time()-t0),*a,flush=True)
A=np.memmap('../game/prince.bf.original',np.uint8,'r'); bm=lambda p:(lambda f:mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ))(open(p,'rb'))
a={e.key:e for e in read_index(bm('../game/prince.bf.original'))}; Bm=bm('../game/prince.bf'); b=sorted(read_index(Bm),key=lambda e:e.pos); N=len(Bm)
bins=[f'../game/outfits/{c}.bin' for c in('Blue','Black','Green','Purple','Red')]
if not os.path.exists(T):
    with open(T,'wb') as f:
        p=b[0].pos; f.write(Bm[:p])
        for e in b:
            f.write(bytes(e.pos-p)); q=e.pos+4+e.size
            for s in range(e.pos,q,1<<24): f.write(Bm[s:min(q,s+(1<<24))])
            p=q
        f.write(bytes(N-p)); [f.write(open(x,'rb').read()) for x in bins]
    say('target written')
V=np.memmap(T,np.uint8,'r')
@numba.njit(cache=True)
def unlzo(s,ip,out,o):
    t=s[ip]; st=0
    if t>17:
        ip+=1; ln=t-17
        for j in range(ln): out[o]=s[ip]; o+=1; ip+=1
        st=4 if ln>=4 else ln
    while True:
        t=int(s[ip]); ip+=1; ln=0; of=0
        if t<16 and st==0:
            if t==0:
                ln=15
                while s[ip]==0: ln+=255; ip+=1
                ln+=s[ip]; ip+=1
            else: ln=t
            for j in range(ln+3): out[o]=s[ip]; o+=1; ip+=1
            st=4; continue
        if t<16:
            q=int(s[ip]); ip+=1
            if st==4: of=(q<<2)+(t>>2)+2049; ln=3
            else: of=(q<<2)+(t>>2)+1; ln=2
            st=t&3
        elif t>=64:
            q=int(s[ip]); ip+=1; of=(q<<3)+((t>>2)&7)+1; ln=(t>>5)+1; st=t&3
        else:
            m=31 if t>=32 else 7; ln=t&m
            if ln==0:
                ln=m
                while s[ip]==0: ln+=255; ip+=1
                ln+=s[ip]; ip+=1
            ln+=2; d=int(s[ip])|int(s[ip+1])<<8; ip+=2; of=(1 if t>=32 else 16384+((t&8)<<11))+(d>>2)
            if t<32 and of==16384: return o
            st=d&3
        for j in range(ln): out[o]=out[o-of]; o+=1
        for j in range(st): out[o]=s[ip]; o+=1; ip+=1
def ref(e):
    r=A[e.pos+4:e.pos+4+e.size]
    if not e.packed: return np.array(r)
    raw=r.tobytes(); L=[]; p=0
    while p+8<=len(raw):
        d,c=struct.unpack_from('<2I',raw,p)
        if not d or not c: break
        L.append((p+8,d,c)); p+=8+c
        if d<0x20000: break
    out=np.zeros(sum(x[1] for x in L)+16,np.uint8); o=0
    for q,d,c in L:
        if d==c: out[o:o+d]=r[q:q+d]
        else: assert unlzo(r,q,out,o)==o+d
        o+=d
    return out[:o]
@numba.njit(cache=True)
def h8(s,i):
    x=np.uint64(0)
    for j in range(8): x|=np.uint64(s[i+j])<<np.uint64(8*j)
    return np.int64((x*np.uint64(0x9E3779B97F4A7C15))>>np.uint64(41))
@numba.njit(cache=True)
def vi(O,o,x):
    while x>=128: O[o]=(x&127)|128; o+=1; x>>=7
    O[o]=x; return o+1
MR=12; MO=48
@numba.njit(cache=True)
def enc(V,s,e,R,HR,G,O,D):
    """ops: litlen, matchlen*2+(1 if from written part), offset. HR 2^23 int32, G 2^25 int64 (positions in V)"""
    HR[:]=-1; nr=len(R)
    for i in range(nr-7): HR[h8(R,i)]=i
    o=0; d=0; lit=s; i=s; roll=np.uint64(0); M=np.uint64(0x100000001b3); P=np.uint64(1); last=0; rb=0
    for j in range(32): P*=M
    done=s; rolls=s   # rolling hash over [rolls-32,rolls)
    while i<e:
        bl=0; bk=0; bo=0; back=0
        if i+8<=e and nr>8:
            for c in (np.int64(last+(i-s)), np.int64(HR[h8(V,i)])):          # same distance as last time, then the table
                if 0<=c<nr-7:
                    l=0; mx=min(e-i,nr-c)
                    while l<mx and V[i+l]==R[c+l]: l+=1
                    if l>bl: bl=l; bk=0; bo=c
        # roll the 32-byte window up to i+32
        while rolls<i+32 and rolls<e:
            roll=roll*M+np.uint64(V[rolls])+np.uint64(1)
            if rolls-32>=s: roll-=P*(np.uint64(V[rolls-32])+np.uint64(1))
            rolls+=1
        if rolls==i+32 and i+32<=e and i+32-s>=32:
            z=(roll*np.uint64(0x9E3779B97F4A7C15))
            if z>>np.uint64(58)==0:
                k=np.int64((z>>np.uint64(20))&np.uint64((1<<25)-1)); c=G[k]
                if c>=0 and c<i:
                    l=0
                    while i+l<e and V[i+l]==V[c+l]: l+=1
                    q=0
                    while i-q>lit and c-q>0 and V[i-q-1]==V[c-q-1]: q+=1
                    if l+q>=MO and l+q>bl: bl=l+q; bk=1; bo=c-q; back=q
                G[k]=i
        if (bk==0 and bl>=MR) or bk==1:
            i-=back; n=i-lit; o=vi(O,o,n); D[d:d+n]=V[lit:i]; d+=n; o=vi(O,o,bl*2+bk)
            if bk==0: x=bo-(last+(i-s)); o=vi(O,o,(x<<1) if x>=0 else ((-x)<<1)-1); last=bo-(i-s)
            else: o=vi(O,o,i-bo)
            # keep a few sample points inside long copies too
            i+=bl; lit=i
            if i>rolls: roll=np.uint64(0); rolls=max(s,i-32)
            if i-32>=s and rolls==i-32:
                roll=np.uint64(0)
                while rolls<i: roll=roll*M+np.uint64(V[rolls])+np.uint64(1); rolls+=1
        else: i+=1
    n=e-lit; o=vi(O,o,n); D[d:d+n]=V[lit:e]; d+=n; o=vi(O,o,0)
    return o,d
def main():
    G=np.full(1<<25,-1,np.int64); HR=np.zeros(1<<23,np.int32); seg=[]; fo=open(W+'ops.bin','wb'); fd=open(W+'data.bin','wb'); S=[0,0,0]
    def diff(s,e,R,kind,op,osz):
        O=np.empty((e-s)*2+64,np.uint8); D=np.empty(e-s,np.uint8); n,d=enc(V,s,e,R,HR,G,O,D); fo.write(struct.pack('<BqqiI',kind,op,e-s,osz,n)+O[:n].tobytes()); fd.write(D[:d].tobytes()); S[0]+=e-s; S[1]+=d; S[2]+=n
    zero=lambda n: n and fo.write(struct.pack('<BqqiI',0,0,n,0,0))
    p=b[0].pos; s=0
    for s in range(0,p,1<<22): e=min(p,s+(1<<22)); diff(s,e,np.array(A[s:e]),3,s,e-s)
    say('header',S); k=0
    for e in b:
        zero(e.pos-p); q=e.pos+4+e.size; x=a[e.key]
        if x.size==e.size and np.array_equal(A[x.pos:x.pos+4+x.size],V[e.pos:q]): fo.write(struct.pack('<BqqiI',1,x.pos,q-e.pos,0,0))
        else:
            diff(e.pos,q,ref(x),2 if x.packed else 3,x.pos+4,x.size); k+=1
            if k%30==0 or k<4: say(k,e.name,[v>>20 for v in S])
        p=q
    zero(N-p); q=N
    for x in bins: n=os.path.getsize(x); diff(q,q+n,np.zeros(0,np.uint8),3,0,0); q+=n
    assert q==len(V); fo.close(); fd.close(); say('done MB total/new/ops',[v>>20 for v in S])
if __name__=='__main__': main()
