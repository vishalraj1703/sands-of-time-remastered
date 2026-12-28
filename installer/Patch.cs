// Rebuilds the modded prince.bf from the player's own original file plus our patch. Plain C#, compiled by Windows itself.
using System; using System.Collections.Generic; using System.IO; using System.IO.Compression; using System.IO.MemoryMappedFiles; using System.Security.Cryptography;
public static class RebornPatch {
  // several patch parts read as one long file
  class Parts : Stream {
    string[] f; int n=-1; Stream s;
    public Parts(string[] files){ f=files; Next(); }
    bool Next(){ if(s!=null) s.Dispose(); s=null; if(++n>=f.Length) return false; s=new FileStream(f[n],FileMode.Open,FileAccess.Read,FileShare.Read,1<<20); return true; }
    public override int Read(byte[] b,int o,int c){ while(s!=null){ int r=s.Read(b,o,c); if(r>0) return r; if(!Next()) break; } return 0; }
    protected override void Dispose(bool d){ if(s!=null) s.Dispose(); base.Dispose(d); }
    public override bool CanRead{get{return true;}} public override bool CanSeek{get{return false;}} public override bool CanWrite{get{return false;}}
    public override long Length{get{throw new NotSupportedException();}} public override long Position{get{throw new NotSupportedException();} set{throw new NotSupportedException();}}
    public override void Flush(){} public override long Seek(long a,SeekOrigin b){throw new NotSupportedException();} public override void SetLength(long a){throw new NotSupportedException();} public override void Write(byte[] a,int b,int c){throw new NotSupportedException();}
  }
  static void Full(Stream s,byte[] b,int n){ int p=0; while(p<n){ int r=s.Read(b,p,n-p); if(r<=0) throw new InvalidDataException("The patch files end too early. Please download them again."); p+=r; } }
  static byte[] Chunk(Stream s){ byte[] h=new byte[8]; Full(s,h,8); int raw=BitConverter.ToInt32(h,0),c=BitConverter.ToInt32(h,4); if(raw<0||c<0||raw>1<<26||c>1<<26) throw new InvalidDataException("Damaged patch file."); byte[] z=new byte[c],o=new byte[raw]; Full(s,z,c); using(DeflateStream d=new DeflateStream(new MemoryStream(z),CompressionMode.Decompress)) Full(d,o,raw); return o; }
  static long Num(byte[] o,ref int p){ long x=0; int k=0; while(true){ byte b=o[p++]; x|=(long)(b&127)<<k; if(b<128) return x; k+=7; } }
  // the game's own packing (LZO1X)
  static int UnLzo(byte[] s,int ip,byte[] o,int op){
    int t=s[ip],st=0,ln,of; if(t>17){ ip++; ln=t-17; Buffer.BlockCopy(s,ip,o,op,ln); ip+=ln; op+=ln; st=ln>=4?4:ln; }
    while(true){ t=s[ip++];
      if(t<16&&st==0){ if(t==0){ ln=15; while(s[ip]==0){ ln+=255; ip++; } ln+=s[ip++]; } else ln=t; ln+=3; Buffer.BlockCopy(s,ip,o,op,ln); ip+=ln; op+=ln; st=4; continue; }
      if(t<16){ int q=s[ip++]; if(st==4){ of=(q<<2)+(t>>2)+2049; ln=3; } else { of=(q<<2)+(t>>2)+1; ln=2; } st=t&3; }
      else if(t>=64){ int q=s[ip++]; of=(q<<3)+((t>>2)&7)+1; ln=(t>>5)+1; st=t&3; }
      else { int m=t>=32?31:7; ln=t&m; if(ln==0){ ln=m; while(s[ip]==0){ ln+=255; ip++; } ln+=s[ip++]; } ln+=2; int d=s[ip]|s[ip+1]<<8; ip+=2; of=(t>=32?1:16384+((t&8)<<11))+(d>>2); if(t<32&&of==16384) return op; st=d&3; }
      for(int j=0;j<ln;j++,op++) o[op]=o[op-of]; for(int j=0;j<st;j++) o[op++]=s[ip++]; } }
  static byte[] Unpack(byte[] r){
    int p=0,tot=0; while(p+8<=r.Length){ int d=BitConverter.ToInt32(r,p),c=BitConverter.ToInt32(r,p+4); if(d==0||c==0) break; tot+=d; p+=8+c; if(d<0x20000) break; }
    byte[] o=new byte[tot]; int q=0; p=0; while(q<tot){ int d=BitConverter.ToInt32(r,p),c=BitConverter.ToInt32(r,p+4); p+=8; if(d==c) Buffer.BlockCopy(r,p,o,q,d); else if(UnLzo(r,p,o,q)!=q+d) throw new InvalidDataException("Could not read the original game file."); p+=c; q+=d; } return o; }
  public static string Sha(string file,Action<int> tick){ using(SHA256 h=SHA256.Create()) using(FileStream f=new FileStream(file,FileMode.Open,FileAccess.Read,FileShare.Read,1<<20)){ byte[] b=new byte[1<<22]; int r,last=-1; long n=0; while((r=f.Read(b,0,b.Length))>0){ h.TransformBlock(b,0,r,null,0); n+=r; int pc=(int)(n*100/Math.Max(1,f.Length)); if(pc!=last&&tick!=null) tick(last=pc); } h.TransformFinalBlock(b,0,0); return BitConverter.ToString(h.Hash).Replace("-","").ToLower(); } }
  // total = length of everything written, bf = length of prince.bf; the rest are the 5 outfit files
  public static unsafe void Build(string orig,string[] parts,string target,long total,long bf,string[] outfits,Action<int> tick){
    byte[] ops; int p=0;
    using(Parts s=new Parts(parts)){
      byte[] h=new byte[16]; Full(s,h,16); if(System.Text.Encoding.ASCII.GetString(h,0,8)!="REBORN01") throw new InvalidDataException("These are not the right patch files.");
      long on=BitConverter.ToInt64(h,8); ops=new byte[on]; long a=0; while(a<on){ byte[] c=Chunk(s); Buffer.BlockCopy(c,0,ops,(int)a,c.Length); a+=c.Length; }
      Full(s,h,8); long left=BitConverter.ToInt64(h,0); byte[] dat=new byte[0]; int dp=0;
      using(FileStream of=new FileStream(orig,FileMode.Open,FileAccess.Read,FileShare.Read,1<<20))
      using(FileStream tf=new FileStream(target,FileMode.Create,FileAccess.ReadWrite,FileShare.None)){
        tf.SetLength(total);
        using(MemoryMappedFile mm=MemoryMappedFile.CreateFromFile(tf,null,total,MemoryMappedFileAccess.ReadWrite,null,HandleInheritability.None,true))
        using(MemoryMappedViewAccessor va=mm.CreateViewAccessor(0,total)){
          byte* v=null; va.SafeMemoryMappedViewHandle.AcquirePointer(ref v);
          try { long w=0; int last=-1;
            while(p<ops.Length){
              int kind=ops[p]; long src=BitConverter.ToInt64(ops,p+1),len=BitConverter.ToInt64(ops,p+9); int rs=BitConverter.ToInt32(ops,p+17),on2=BitConverter.ToInt32(ops,p+21); p+=25;
              if(len<0||w+len>total) throw new InvalidDataException("Damaged patch file.");
              if(kind==0){ w+=len; }
              else if(kind==1){ byte[] b=new byte[len]; of.Position=src; Full(of,b,(int)len); System.Runtime.InteropServices.Marshal.Copy(b,0,(IntPtr)(v+w),(int)len); w+=len; }
              else { byte[] r=new byte[rs]; if(rs>0){ of.Position=src; Full(of,r,rs); if(kind==2) r=Unpack(r); }
                long s0=w,end=w+len,dist=0;
                while(true){
                  long n=Num(ops,ref p); if(w+n>end) throw new InvalidDataException("Damaged patch file.");
                  while(n>0){ if(dp==dat.Length){ dat=Chunk(s); dp=0; } int k=(int)Math.Min(n,dat.Length-dp); System.Runtime.InteropServices.Marshal.Copy(dat,dp,(IntPtr)(v+w),k); dp+=k; w+=k; n-=k; }
                  long m=Num(ops,ref p); if(m==0) break; long l=m>>1; if(w+l>end) throw new InvalidDataException("Damaged patch file.");
                  if((m&1)==0){ long z=Num(ops,ref p); long x=(z&1)==0?z>>1:-((z+1)>>1); long at=dist+(w-s0)+x; if(at<0||at+l>r.Length) throw new InvalidDataException("Damaged patch file."); System.Runtime.InteropServices.Marshal.Copy(r,(int)at,(IntPtr)(v+w),(int)l); dist=at-(w-s0); w+=l; }
                  else { long d=Num(ops,ref p); if(d<=0||d>w) throw new InvalidDataException("Damaged patch file."); byte* a1=v+w,b1=v+w-d; if(d>=8) while(l>=8){ *(long*)a1=*(long*)b1; a1+=8; b1+=8; l-=8; w+=8; } while(l-->0){ *a1++=*b1++; w++; } } }
                if(w!=end) throw new InvalidDataException("Damaged patch file."); }
              int pc=(int)(w*100/total); if(pc!=last&&tick!=null) tick(last=pc); }
            if(w!=total) throw new InvalidDataException("Damaged patch file.");
          } finally { va.SafeMemoryMappedViewHandle.ReleasePointer(); } va.Flush(); }
        // the outfit files sit behind prince.bf: move them to their own files
        long each=(total-bf)/outfits.Length; byte[] buf=new byte[each]; tf.Position=bf; foreach(string q in outfits){ Full(tf,buf,(int)each); File.WriteAllBytes(q,buf); }
        tf.SetLength(bf); } } }
}
