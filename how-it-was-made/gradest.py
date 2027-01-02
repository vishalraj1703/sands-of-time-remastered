"""New light method from the Warrior Within work (grade.py) for Sands of Time: depth in corners, brighter lit places, less yellow shadow.
Only the stored colours of fixed objects change: same points, same sizes.
python gradest.py <out pairs name> [red]      reads pairs/photo.bf (never written)"""
import os,sys,time,struct,mmap,numpy as np
from numba import njit
from popbf import *; import wmesh,ray,lightroom
U=ray.U
RED=len(sys.argv)>2 and sys.argv[2]=='red'
MODE=''
DIRS=112; i=np.arange(DIRS)+.5; z=1-2*i/DIRS; a=np.pi*(1+5**.5)*i; r=np.sqrt(1-z*z); D=np.stack([r*np.cos(a),r*np.sin(a),z],1)

@njit(cache=True)
def closed(O,N,D,P,E1,E2,st,it,lo,cs,n,reach):
    out=np.ones(len(O))
    for i in range(len(O)):
        s=0.; w=0.
        for j in range(len(D)):
            co=N[i,0]*D[j,0]+N[i,1]*D[j,1]+N[i,2]*D[j,2]
            if co<=.03: continue
            w+=co; t,h,sg=ray.shoot(O[i],D[j],P,E1,E2,st,it,lo,cs,n,reach)
            s+=co*(1. if h<0 else (t/reach)**.8)
        if w>0: out[i]=s/w
    return out

TORCH=[(-64,-33.6,2.3),(-65.9,-62.8,-19.5),(-65.9,-59.2,-19.5),(-58.3,-47.4,-27.2),(-58.3,-42.6,-27.2)]  # the level's own torch flames

@njit(cache=True)
def seen(O,t,P,E1,E2,st,it,lo,cs,n):
    out=np.ones(len(O))
    for i in range(len(O)):
        v=t-O[i]; d=np.sqrt((v**2).sum())
        if d<.8: continue
        best,h,sg=ray.shoot(O[i],v/d,P,E1,E2,st,it,lo,cs,n,d-.7)
        if h>=0: out[i]=.15
    return out

def find_copy(q,after,nd):
    for t in range(after,min(len(q)-16,after+4000)):
        if U(q,t+4)==nd and U(q,t+8)==12 and U(q,t)==nd*12+8: return t+12

def level(d):
    R=list(records(d)); at={k:(p,o,s) for p,k,o,s in R}; use,info=ray.scene(d,R,at)
    if not use: return None,(0,0,0),0
    meshes,items,TP={},[],[]
    for p,o,s,g,i,M in use:
        if g not in meshes:
            try: meshes[g]=wmesh.parse(d[at[g][1]:at[g][1]+at[g][2]])
            except Exception: meshes[g]=None
        m=meshes[g]
        if m is None: continue
        q=d[o:o+s]; nv=len(m['v'])
        if U(q,i+18)!=nv: continue
        T=np.concatenate(m['tri']).astype(int)[:,:3]
        if not len(T): continue
        v=m['v'].astype(float)@M[:3,:3]+M[3,:3]
        if not np.isfinite(v).all() or abs(v).max()>5000: continue
        name=q[20:20+U(q,16)].lower(); sky=any(x in name for x in (b'ciel',b'nuage',b'sky'))
        fl=np.sign(np.linalg.det(M[:3,:3])) or 1; P=v[T]; Nf=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*fl
        cover=np.array([(info[g][mi] if mi<len(info[g]) else info[g][0])[3] for _,mi in m['sub']])
        keep=np.zeros(nv,bool); leafy=np.zeros(nv,bool); solid=[]
        for t,c in zip(m['tri'],cover):
            ix=np.asarray(t,int)[:,:3].ravel()
            if c<.5: keep[ix]=True
            if c<.93: leafy[ix]=True
            solid+=[c>.93]*len(t)
        if not sky and abs(np.ptp(v,0)).max()<400: TP.append(P[np.array(solid,bool)])
        if sky: continue
        ar=np.linalg.norm(Nf,axis=1); N=np.zeros((nv,3)); wsum=np.zeros(nv); psum=np.zeros((nv,3))
        for c in range(3):
            np.add.at(N,T[:,c],Nf)
            v0,v1,v2=v[T[:,c]],v[T[:,(c+1)%3]],v[T[:,(c+2)%3]]
            far=np.maximum(np.linalg.norm(v1-v0,axis=1),np.linalg.norm(v2-v0,axis=1)); k=np.clip(.45/np.maximum(far,1e-6),.04,.32)[:,None]
            np.add.at(wsum,T[:,c],ar+1e-9); np.add.at(psum,T[:,c],(v0*(1-2*k)+(v1+v2)*k)*(ar+1e-9)[:,None])
        l=np.linalg.norm(N,axis=1); used=(l>1e-12)&(wsum>0); N=N/np.maximum(l,1e-12)[:,None]
        B=np.where((wsum>0)[:,None],psum/np.maximum(wsum,1e-30)[:,None],v)
        items.append(dict(p=p,o=o,s=s,g=g,i=i,v=v,B=B,N=np.where(used[:,None],N,0),keep=keep|~used,leafy=leafy,
                          col=np.frombuffer(q,'u1',nv*4,i+22).reshape(nv,4).copy()))
    if not items: return None,(0,0,0),0
    if RED:
        for x in items: x['new']=np.tile(np.array([255,0,0],'u1'),(len(x['v']),1))
        stat=(0,0,0); n=sum(len(x['v']) for x in items)
    else:
        P=np.concatenate(TP); P=P[np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-7]
        lo=P.min((0,1))-.5; hi=P.max((0,1))+.5; cs=max(.6,(np.prod(hi-lo)/3e6)**(1/3)); gn=np.ceil((hi-lo)/cs).astype(np.int64); gs,it=ray.grid(P,lo,cs,gn)
        cat=lambda k:np.concatenate([x[k] for x in items])
        pos,N,B,keep,leafy=cat('v'),cat('N'),cat('B'),cat('keep'),cat('leafy'); col=cat('col')[:,:3].astype(float)
        ao=closed(B+N*.02,N,D,P,P[:,1]-P[:,0],P[:,2]-P[:,0],gs,it,lo,cs,gn,3.2)
        _,inv=np.unique(np.round(np.c_[pos*50,N*3]).astype('i8'),axis=0,return_inverse=True); inv=inv.ravel(); ao=(np.bincount(inv,ao)/np.bincount(inv))[inv]
        W=np.array([.3,.59,.11]); lum=col@W; ok=~keep&(lum>0)
        if ok.sum()<10: return None,(0,0,0),0
        mid=float(np.clip(np.median(lum[ok]),14,90))
        y=mid*(lum/mid)**1.22*1.32
        f=.52+(1.12-.52)*np.clip((ao-.25)/.6,0,1); f=np.where(leafy,.5+.5*f,f); y=y*f
        y=np.where(y>150,150+75*(1-np.exp(-(y-150)/75)),y)
        c=col*(y/np.maximum(lum,1))[:,None]
        k=.42*np.clip(1-y/(2.2*mid+20),0,1)*np.clip(1.3-np.ptp(col,axis=1)/(lum+1),0,1)
        c[:,2]+=np.maximum(c[:,:2].min(1)-c[:,2],0)*k
        c*=(y/np.maximum(c@W,.5)).clip(.5,1.5)[:,None]
        if len(sys.argv)>2 and sys.argv[2]=='lamps':  # only the light already there is shaped: lamps warmer and stronger, night stays night
            sm=ao.copy(); tri=[]; q=0
            for x in items:
                tri.append(np.concatenate(meshes[x['g']]['tri']).astype(int)[:,:3]+q); q+=len(x['v'])
            tri=np.concatenate(tri)
            for _ in range(4):  # soften blotches: a point takes over its neighbours
                tot=np.zeros(len(sm)); cnt=np.zeros(len(sm))
                for j in range(3): np.add.at(tot,tri[:,j],sm[tri].mean(1)); np.add.at(cnt,tri[:,j],1)
                sm=np.where(cnt>0,tot/np.maximum(cnt,1),sm); sm=(np.bincount(inv,sm)/np.bincount(inv))[inv]
            warm=np.clip((col[:,0]-col[:,2])/(lum+8)/.5,0,1); lamp=warm*np.clip(lum/(1.1*mid),0,1)
            dim=np.clip(1-lum/(2*mid),0,1)*(1-lamp)
            y=lum*(1+.5*lamp)*(1-.14*dim)*(.8+.23*np.clip((sm-.25)/.6,0,1))
            y=np.where(y>150,150+75*(1-np.exp(-(y-150)/75)),y)
            c=col*(y/np.maximum(lum,1))[:,None]
            c[:,0]*=1+.10*lamp; c[:,2]*=1-.14*lamp+.07*dim
            c*=lum[ok].mean()/(c[ok]@W).mean()  # the whole place is as bright as before
        if len(sys.argv)>2 and sys.argv[2]=='torch':  # warm light from the torches the level already has, with shadow; the rest stays night
            add=np.zeros(len(pos)); O=B+N*.04
            for t in TORCH:
                v=np.array(t)-pos; dist=np.linalg.norm(v,axis=1); v=v/np.maximum(dist,1e-6)[:,None]; face=np.clip((N*v).sum(1)*.75+.25,0,1)
                fall=np.clip(1-dist/11,0,1)**2*face; near=np.nonzero(fall>.005)[0]
                if len(near): fall[near]*=seen(O[near],np.array(t),P,P[:,1]-P[:,0],P[:,2]-P[:,0],gs,it,lo,cs,gn)
                add+=fall
            add=np.bincount(inv,add)[inv]/np.bincount(inv)[inv]
            night=(.86+.14*np.clip((ao-.25)/.6,0,1))[:,None]
            c=col*night*np.array([.96,.98,1.04])+np.array([175,100,42])*np.minimum(add,1.1)[:,None]
            c=np.where(c>170,170+75*(1-np.exp(-(c-170)/75)),c)
        if MODE=='all':  # every level: its own flames and lamps give warm light, the old colours stay the base
            add=np.zeros(len(pos)); top1=np.zeros(len(pos)); O=B+N*.04; lo3=pos.min(0)-11; hi3=pos.max(0)+11
            for t in TORCH:
                if (np.array(t)<lo3).any() or (np.array(t)>hi3).any(): continue
                v=np.array(t)-pos; dist=np.linalg.norm(v,axis=1); sel=np.nonzero(dist<11)[0]
                if not len(sel): continue
                face=np.clip((N[sel]*v[sel]).sum(1)/np.maximum(dist[sel],1e-6)*.75+.25,0,1); fall=(1-dist[sel]/11)**2*face; m_=fall>.005; sel,fall=sel[m_],fall[m_]
                if len(sel): got=fall*seen(O[sel],np.array(t,float),P,P[:,1]-P[:,0],P[:,2]-P[:,0],gs,it,lo,cs,gn); add[sel]+=got; top1[sel]=np.maximum(top1[sel],got)
            add=top1+.3*(add-top1)  # many lamps close together must not pile up
            add=np.bincount(inv,add)[inv]/np.bincount(inv)[inv]
            dark=np.clip((90-mid)/50,0,1); strength=np.clip((100-mid)/60,.15,1)
            night=(.86+.14*np.clip((ao-.25)/.6,0,1))[:,None]
            base=col*night*(1+dark*np.array([-.03,-.01,.03])); extra=np.array([175,100,42])*strength*(np.minimum(add,1.1)*np.clip(1-lum/210,0,1))[:,None]
            room=max(0,1.08*(col@W).sum()-(base@W).sum()); c=base+extra*min(1,room/max((extra@W).sum(),1))  # a level never gets much brighter than it was
            top=np.maximum(col,170); c=np.where(c>top,top+(255-top)*(1-np.exp(-(c-top)/75)),c)
        c[lum<=0]=0; c=np.where(keep[:,None],col,c).round().clip(0,255).astype('u1')
        if MODE=='all': c=np.where(np.abs(c.astype(int)-col)<=4,col,(c//4)*4+2).clip(0,255).astype('u1')  # packs far smaller, looks the same
        stat=(mid,float(lum[ok].mean()),float((c[ok]@W).mean())); n=int(ok.sum()); q0=0
        for x in items: x['new']=c[q0:q0+len(x['v'])]; q0+=len(x['v'])
    out=bytearray(d)
    for x in items:
        o,s,i,m=x['o'],x['s'],x['i'],meshes[x['g']]; nv=len(x['v']); q=d[o:o+s]; old=x['col'][:,:3].astype(float); new=x['new']
        a0=o+i+22
        out[a0:a0+4*nv]=np.column_stack([new,x['col'][:,3]]).astype('u1').tobytes()
        if m['vb'] is None: continue
        nd=len(m['vb']); z=find_copy(q,i+22+4*nv,nd)
        if z is None: continue
        T=np.concatenate(m['tri']).astype(int)[:,:3]; Di=np.frombuffer(m['tail'],'<u2',offset=4).astype(int); V=np.zeros(nd,int); V[Di]=T.ravel()
        e=np.frombuffer(q[z:z+12*nd],'u1').reshape(nd,12).copy()
        if np.abs(e[:,[2,1,0]].astype(int)-old[V]).mean()<6 or RED: e[:,[2,1,0]]=new[V]
        else: e[:,[2,1,0]]=np.clip(e[:,[2,1,0]]*((new[V].astype(float)+4)/(old[V]+4)),0,255)
        out[o+z:o+z+12*nd]=e.tobytes()
    out=bytes(out); assert len(out)==len(d)
    return out,stat,n

def work(a):
    pos,size,pk,name,src=a; t=time.time(); f=open(src,'rb'); f.seek(pos+4); d=bytes(unpack(f.read(size)))
    o,stat,n=level(d)
    if o is None: print(name[:24],'nothing',flush=True); return None,0,(0,0),[]
    changed=int((np.frombuffer(d,'u1')!=np.frombuffer(o,'u1')).sum())
    print(name[:24],'points',n,'mid/old/new brightness %.0f %.0f %.0f'%stat,'bytes changed',changed,'%.0fs'%(time.time()-t),flush=True)
    return lightroom.pack(o),1,(0,0),[]

if __name__=='__main__':
    T=f'../textures/work/pairs/{sys.argv[1]}.bf'
    lightroom.work=work
    lightroom.put('../textures/work/pairs/photo.bf',T)
    fh=open(T,'rb'); b=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ); ix=read_index(b); assert all(e.pos+4+e.size<=len(b) for e in ix); print('size MB',len(b)>>20,'files',len(ix))
