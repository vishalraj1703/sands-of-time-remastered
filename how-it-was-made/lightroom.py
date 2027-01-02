"""baked light on the tower area only: new textures (photo.bf) -> pairs/lit.bf"""
import os,shutil,ray
from popbf import *; from lzo2 import pack
L=('2100_Fakes_wow','2101_Start_wow','2101_garden_wow','2102_Tower_wow','2103_Tower_bottom_wow','2104_couloir2_wow')
def work(a):
    pos,size,pk,name,src=a; f=open(src,'rb'); f.seek(pos+4); d=bytes(unpack(f.read(size)))
    o,st,bad=ray.level(d); print(name[:24],'new points',st[0],'problems',len(bad),sorted(set(bad))[:3],flush=True)
    if o is None: return None,0,(0,0),[]
    return pack(o),1,(0,0),[]
def put(src,dst):
    """changed levels go at the end of a copy of src, using src's own file table"""
    import struct,mmap
    shutil.copyfile(src,dst+'.tmp'); os.replace(dst+'.tmp',dst)
    with open(dst,'r+b') as f:
        h=f.read(0x44); n,=struct.unpack_from('<I',h,8); cap,=struct.unpack_from('<I',h,0x20); f.seek(0); H=f.read(0x44+cap*(8+0x54)); A=0x44+cap*8
        nm=lambda i:H[A+i*0x54+20:][:64].split(b'\0')[0].decode('latin1')
        gi=next(i for i in range(n) if nm(i)=='size.grs'); gp,=struct.unpack_from('<I',H,0x44+gi*8); f.seek(gp); gs,=struct.unpack('<I',f.read(4)); g=f.read(gs); at={struct.unpack_from('<I',g,u)[0]:u for u in range(0,len(g)-7,8)}
        for i in range(n):
            if not nm(i).startswith(L): continue
            p,key=struct.unpack_from('<2I',H,0x44+i*8); f.seek(p); size,=struct.unpack('<I',f.read(4)); r=work((p,size,True,nm(i),src)); pk=r[0]
            if not pk: continue
            pos=(f.seek(0,2)+2047)//2048*2048; S=len(pk); pk+=bytes(-(S+4)%2048); assert pos+4+len(pk)<2**32
            f.seek(pos); f.write(struct.pack('<I',len(pk))+pk); f.seek(0x44+i*8); f.write(struct.pack('<I',pos)); f.seek(A+i*0x54); f.write(struct.pack('<I',len(pk))); f.seek(gp+4+at[key]+4); f.write(struct.pack('<I',S))
if __name__=='__main__':
    T='../textures/work/pairs/lit.bf'; put('../textures/work/pairs/photo.bf',T)
    b=mmap_=__import__('mmap').mmap(open(T,'rb').fileno(),0,access=__import__('mmap').ACCESS_READ); ix=read_index(b); assert all(e.pos+4+e.size<=len(b) for e in ix); print('size MB',len(b)>>20,'files',len(ix))
