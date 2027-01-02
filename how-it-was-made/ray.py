"""ray-traced soft shadows and one coloured light bounce, stored in the game's own per-point wall light. level(d) -> new bytes"""
import struct,sys,os,time,numpy as np,collections as C
from numba import njit
from popbf import *; import wmesh,smoothw,types
U=lambda b,i:struct.unpack_from('<I',b,i)[0]
THR=float(os.environ.get('RT','1.7')); KA=float(os.environ.get('RA','.62')); KB=float(os.environ.get('RB','.75')); NR=int(os.environ.get('RN','96'))
# same splitter as the rounder objects, but the surface stays exactly where it is
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'smoothw.py'),encoding='utf-8').read(); _a="M[L<np.maximum(MIND,.006*el)]=0; go=np.linalg.norm(M,axis=1)>0"; assert _s.count(_a)==1
_s=_s.replace(_a,"M[:]=0; go=el>LONG"); split=types.ModuleType('split'); split.LONG=1.; exec(compile(_s,'split','exec'),split.__dict__)
split.corners=lambda v,W:(np.tile(np.array([0,0,1.]),(len(W),3,1)),0)
@njit(cache=True)
def grid(P,lo,cs,n):
    cnt=np.zeros(n[0]*n[1]*n[2]+1,np.int32)
    for ps in range(2):
        if ps==1:
            s=0
            for i in range(len(cnt)): c=cnt[i]; cnt[i]=s; s+=c
            it=np.empty(s,np.int32); pos=cnt.copy()
        for t in range(len(P)):
            a=np.empty(3,np.int64); b=np.empty(3,np.int64)
            for k in range(3): a[k]=int((min(P[t,0,k],P[t,1,k],P[t,2,k])-1e-4-lo[k])/cs); b[k]=int((max(P[t,0,k],P[t,1,k],P[t,2,k])+1e-4-lo[k])/cs); a[k]=max(0,min(n[k]-1,a[k])); b[k]=max(0,min(n[k]-1,b[k]))
            e1=P[t,1]-P[t,0]; e2=P[t,2]-P[t,0]; nx=e1[1]*e2[2]-e1[2]*e2[1]; ny=e1[2]*e2[0]-e1[0]*e2[2]; nz=e1[0]*e2[1]-e1[1]*e2[0]; r=.5*cs*(abs(nx)+abs(ny)+abs(nz))*1.001+1e-9
            for x in range(a[0],b[0]+1):
                for y in range(a[1],b[1]+1):
                    for z in range(a[2],b[2]+1):
                        if abs(nx*(lo[0]+(x+.5)*cs-P[t,0,0])+ny*(lo[1]+(y+.5)*cs-P[t,0,1])+nz*(lo[2]+(z+.5)*cs-P[t,0,2]))>r: continue
                        c=(x*n[1]+y)*n[2]+z
                        if ps==0: cnt[c]+=1
                        else: it[pos[c]]=t; pos[c]+=1
    return cnt,it
@njit(cache=True)
def shoot(o,d,P,E1,E2,st,it,lo,cs,n,far):
    x=int((o[0]-lo[0])/cs); y=int((o[1]-lo[1])/cs); z=int((o[2]-lo[2])/cs); best=far; bt=-1; bs=0.; c=[x,y,z]; sp=[0,0,0]; tm=[1e30,1e30,1e30]; td=[1e30,1e30,1e30]
    for k in range(3):
        if d[k]>1e-9: sp[k]=1; tm[k]=(lo[k]+(c[k]+1)*cs-o[k])/d[k]; td[k]=cs/d[k]
        elif d[k]<-1e-9: sp[k]=-1; tm[k]=(lo[k]+c[k]*cs-o[k])/d[k]; td[k]=-cs/d[k]
    while True:
        if not(0<=c[0]<n[0] and 0<=c[1]<n[1] and 0<=c[2]<n[2]): break
        q=(c[0]*n[1]+c[1])*n[2]+c[2]
        for i in range(st[q],st[q+1]):
            t=it[i]; a=E1[t]; b=E2[t]; h0=d[1]*b[2]-d[2]*b[1]; h1=d[2]*b[0]-d[0]*b[2]; h2=d[0]*b[1]-d[1]*b[0]; D=a[0]*h0+a[1]*h1+a[2]*h2
            if abs(D)<1e-12: continue
            s0=o[0]-P[t,0,0]; s1=o[1]-P[t,0,1]; s2=o[2]-P[t,0,2]; u=(s0*h0+s1*h1+s2*h2)/D
            if u<0 or u>1: continue
            q0=s1*a[2]-s2*a[1]; q1=s2*a[0]-s0*a[2]; q2=s0*a[1]-s1*a[0]; v=(d[0]*q0+d[1]*q1+d[2]*q2)/D
            if v<0 or u+v>1: continue
            r=(b[0]*q0+b[1]*q1+b[2]*q2)/D
            if 1e-4<r<best: best=r; bt=t; bs=D
        k=0 if tm[0]<=tm[1] and tm[0]<=tm[2] else (1 if tm[1]<=tm[2] else 2)
        if best<=tm[k] or tm[k]>far: break
        c[k]+=sp[k]; tm[k]+=td[k]
    return best,bt,bs
@njit(cache=True)
def trace(O,N,P,E1,E2,col,st,it,lo,cs,n,nr,reach,far):
    A=np.zeros(len(O)); B=np.zeros((len(O),3)); g=np.pi*(3-5**.5)
    for i in range(len(O)):
        w=N[i]; a=np.array([1.,0,0]) if abs(w[0])<.6 else np.array([0,1.,0]); x=np.cross(a,w); x/=np.sqrt((x**2).sum()); y=np.cross(w,x); ph=((i*7919)%1000)/1000*6.2832
        for r in range(nr):
            q=(r+.5)/nr; s=np.sqrt(q); f=ph+r*g; d=x*(s*np.cos(f))+y*(s*np.sin(f))+w*np.sqrt(1-q); t,h,sg=shoot(O[i],d,P,E1,E2,st,it,lo,cs,n,far)
            if h<0: continue
            if t<reach: A[i]+=(1-t/reach)
            if sg>0: B[i]+=col[h]          # the side that is lit and seen
    return A/nr,B/nr
def scene(d,R,at):
    use=[]
    get=lambda k:d[at[k][1]:at[k][1]+at[k][2]]; info={}; mean={}
    def tc(k):
        if k not in mean:
            c=None
            if k in at and at[k][2]>600 and tex_header(d,at[k][1],at[k][2]):
                x=decode(d,at[k][1],at[k][2])
                if x is not None: x=np.asarray(x.resize((32,32)),float); c=np.r_[x[...,:3].mean((0,1))/255,(x[...,3]>110).mean()]
            mean[k]=np.array([.45,.42,.38,1.]) if c is None else c
        return mean[k]
    for p,k,o,s in R:
        q=d[o:o+s]
        if q[:4]!=b'.gao': continue
        nl=U(q,16); pm=30+nl
        if nl>200 or pm+64>s: continue
        for i in range(pm+60,min(s-24,416)):
            g=U(q,i)
            if g in at and d[at[g][1]:at[g][1]+8]==b'\1\0\0\0\7\0\0\0':
                nv=U(d,at[g][1]+16); M=np.frombuffer(q,'<f4',16,pm).reshape(4,4).astype(float)
                if U(q,i+18)!=nv or i+22+4*nv>s or not np.isfinite(M).all(): break
                if not .02<np.linalg.norm(M[0,:3])<50: break
                if g not in info:
                    mt=U(q,i+4); mb=get(mt) if mt in at else b''; ms=[U(mb,12+4*j) for j in range(U(mb,8))] if len(mb)>=12 and U(mb,0)==4 and len(mb)>=12+4*U(mb,8) else [mt]; info[g]=[tc(U(get(x),44)) if x in at and at[x][2]>=48 and U(get(x),0)==5 else tc(0) for x in ms]
                use.append((p,o,s,g,i,M)); break
    return use,info
def level(d):
    R=list(records(d)); at={k:(p,o,s) for p,k,o,s in R}; use,info=scene(d,R,at); st=[0,0,0]; bad=[]
    if not use: return None,st,bad
    sc=C.defaultdict(float); ok={}
    for p,o,s,g,i,M in use: sc[g]=max(sc[g],max(np.linalg.norm(M[k,:3]) for k in range(3)))
    G={}; ob={p:d[o:o+s] for p,o,s,g,i,M in use}; refs=C.Counter()
    for p,k,o,s in R:                      # a mesh also used by something without stored light keeps its points
        q=d[o:min(o+s,o+416)]
        if s>40 and (q[:4]==b'.gao' or q[4:8]==b'.gao'):
            for i in range(8,len(q)-3):
                g=U(q,i)
                if g in sc: refs[g]+=1; break
    cnt=C.Counter(x[3] for x in use); new={}
    for g in sc:
        b=d[at[g][1]:at[g][1]+at[g][2]]
        try: m=wmesh.parse(b)
        except Exception: continue
        G[g]=b
        if refs[g]!=cnt[g] or m['vb'] is None or len(m['v'])>9000: continue
        try:
            split.LONG=THR/sc[g]; r=split.smooth(b,3)
            if r is None or U(r[0],16)>16000: continue
            L=[(p,smoothw.gao(ob[p],g,r)[0]) for p,o,s,g2,i,M in use if g2==g]
            for p,x in L: ob[p]=x
            st[0]+=(U(r[0],16)-len(m['v']))*len(L); G[g]=r[0]
        except Exception as x: bad.append('split %08x %s'%(g,repr(x)[:60]))
    Pm={g:wmesh.parse(b) for g,b in G.items()}; TP,TC,ON=[],[],[]
    items=[]
    for p,o,s,g,i,M in use:
        if g not in Pm: continue
        m=Pm[g]; q=ob[p]; nv=len(m['v']); assert U(q,i+18)==nv,'light count'; L=np.frombuffer(q,'u1',nv*4,i+22).reshape(nv,4).astype(float); v=m['v'].astype(float)@M[:3,:3]+M[3,:3]; T=np.concatenate(m['tri']).astype(int)[:,:3]
        if not len(T): continue
        fl=np.sign(np.linalg.det(M[:3,:3])) or 1; P=v[T]; Nf=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*fl; c=np.concatenate([np.tile((info[g][mi] if mi<len(info[g]) else info[g][0]),(len(t),1)) for t,(_,mi) in zip(m['tri'],m['sub'])]); solid=c[:,3]>.93; ext=np.ptp(v,0)
        if fl<0: P=P[:,[0,2,1]]
        if ext.max()<400: TP.append(P[solid]); TC.append(np.clip(c[solid,:3],0,.85)*L[T[solid],:3].mean(1))
        N=np.zeros((nv,3)); CT=np.zeros((nv,3)); W=np.zeros(nv); ar=np.linalg.norm(Nf,axis=1)
        for j in range(3): np.add.at(N,T[:,j],Nf); np.add.at(CT,T[:,j],P.mean(1)*ar[:,None]); np.add.at(W,T[:,j],ar)
        l=np.linalg.norm(N,axis=1); good=(l>1e-9)&(W>1e-9); N=np.where(good[:,None],N/(l[:,None]+1e-12),[0,0,1]); CT=np.where(good[:,None],CT/(W[:,None]+1e-12),v); dv=CT-v; dl=np.linalg.norm(dv,axis=1); O=v+dv*np.minimum(.25,.12/(dl+1e-9))[:,None]+N*.03
        items.append((p,i,g,L,O,N,good,W,solid.mean()))
    if not TP or not sum(map(len,TP)): return None,st,bad
    P=np.concatenate(TP); K=np.concatenate(TC); a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); k=a>1e-7; P,K=P[k],K[k]; lo=P.min((0,1))-.5; hi=P.max((0,1))+.5; cs=max(.6,(np.prod(hi-lo)/3e6)**(1/3)); n=np.ceil((hi-lo)/cs).astype(np.int64)
    gs,it=grid(P,lo,cs,n); O=np.concatenate([x[4] for x in items]); N=np.concatenate([x[5] for x in items]); A,B=trace(O,N,P,P[:,1]-P[:,0],P[:,2]-P[:,0],K,gs,it,lo,cs,n,NR,2.4,45.)
    L=np.concatenate([x[3][:,:3] for x in items]); W=np.concatenate([x[7] for x in items])*np.concatenate([x[6] for x in items]); F=(1-KA*np.clip((A-.04)/.75,0,1)**.85)[:,None]; X=L*F+KB*B*(.35+.65*F); lum=lambda z:(z.mean(1)*W).sum()/(W.sum()+1e-9); e=lum(L)/(lum(X)+1e-9); X=X*np.clip(e,.6,1.35); X=np.where(X>205,205+50*(1-np.exp(-(X-205)/50)),X); q0=0; st[1]=len(L); st[2]=round(e,3)
    for p,i,g,l,o,nn,good,w,sol in items:
        m=Pm[g]; nv=len(l); x=np.where(good[:,None],X[q0:q0+nv],l[:,:3]); q0+=nv
        if sol<.5: continue           # glows, beams, leaves in the air keep their own light
        q=bytearray(ob[p]); y=np.column_stack([x.round().clip(0,255),l[:,3]]).astype('u1'); q[i+22:i+22+4*nv]=y.tobytes()
        if m['vb'] is not None:
            nd=len(m['vb']); z=None
            for t in range(i+22+4*nv,min(len(q)-16,i+22+4*nv+4000)):
                if U(q,t+4)==nd and U(q,t+8)==12 and U(q,t)==nd*12+8: z=t+12; break
            if z:
                T=np.concatenate(m['tri']).astype(int)[:,:3]; D=np.frombuffer(m['tail'],'<u2',offset=4).astype(int); V=np.zeros(nd,int); V[D]=T.ravel(); e_=np.frombuffer(bytes(q[z:z+12*nd]),'u1').reshape(nd,12).copy(); same=np.abs(e_[:,[2,1,0]].astype(int)-l[V,:3])
                if same.mean()<6: e_[:,[2,1,0]]=y[V,:3]
                else: e_[:,[2,1,0]]=np.clip(e_[:,[2,1,0]]*((x[V]+4)/(l[V,:3]+4)),0,255); bad.append('draw colour differs')
                q[z:z+12*nd]=e_.tobytes()
        ob[p]=bytes(q)
    for p,o,s,g,i,M in use: new[p]=(o,s,ob[p])
    for g,b in G.items(): p,o,s=at[g]; new[p]=(o,s,b)
    out=bytearray(); last=0
    for p in sorted(new): o,s,x=new[p]; out+=d[last:p]+struct.pack('<I',len(x))+d[p+4:o]+x; last=o+s
    out=bytes(out+d[last:]); assert [r[1] for r in records(out)]==[r[1] for r in R]; return out,st,bad
if __name__=='__main__':
    import mmap; f=open('../game/prince.bf','rb'); b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for e in read_index(b):
        if e.name.split('_wow')[0] in sys.argv[1:]: t=time.time(); d=bytes(load(b,e)); o,s,bad=level(d); print(e.name,'new points',s[0],'traced',s[1],'gain',s[2],'MB %.1f -> %.1f'%(len(d)/2**20,len(o or b'')/2**20),'notes',C.Counter(x[:40] for x in bad).most_common(5),'%.0fs'%(time.time()-t),flush=True)
