"""Read and write world objects (no bones): optional normals (flag 1) and point colours (h[6]), 20 or 32 byte vertex buffer."""
import struct,numpy as np
def parse(b):
    h=struct.unpack_from('<9I',b,0); nv,_,c,nu,ns=h[4:9]; assert h[1]==7 and h[3]==4 and ns<200,'head'
    m=dict(h=h,pad=b[36:44]); assert m['pad'][:4]!=b'\x02\x20\xde\xc0','skin'; p=44
    def take(t,n,k):
        nonlocal p
        a=np.frombuffer(b,t,n*k,p).reshape(-1,k).copy(); p+=a.nbytes; return a
    m['v']=take('<f4',nv,3); m['n']=take('<f4',nv,3) if h[2]&1 else None; m['c']=take('u1',nv,4) if c else None
    m['uv']=take('<f4',nu,2); m['sub']=[tuple(x) for x in take('<u4',ns,2).tolist()]; m['tri']=[take('<u2',t,8) for t,_ in m['sub']]
    m['pre']=b[p:p+8]; p+=8; g,=struct.unpack_from('<I',b,p); p+=4; assert g<500,'groups'; m['grp']=[tuple(x) for x in take('<u4',g,2).tolist()]
    m['vb']=None
    if p+16<=len(b):
        sz,k,n,st=struct.unpack_from('<4I',b,p)
        if st in(20,24,32,36) and sz==n*st+8: p+=16; m['k']=k; m['vb']=take('u1',n,st)
    m['tail']=b[p:]; return m
def build(m):
    o=struct.pack('<9I',*m['h'])+m['pad']+m['v'].tobytes()
    for x in(m['n'],m['c'],m['uv']): o+=b'' if x is None else x.tobytes()
    o+=b''.join(struct.pack('<2I',*x) for x in m['sub'])+b''.join(t.tobytes() for t in m['tri'])+m['pre']+struct.pack('<I',len(m['grp']))+b''.join(struct.pack('<2I',*x) for x in m['grp'])
    if m['vb'] is not None: o+=struct.pack('<4I',m['vb'].size+8,m['k'],*m['vb'].shape)+m['vb'].tobytes()
    return o+m['tail']
