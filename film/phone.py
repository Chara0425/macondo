"""phone.py <in.mp4> <out.mp4> [MB]: a small copy (1080p, HEVC) of a given size"""
import av,sys,fractions
a,b,*r=sys.argv[1:]; MB=float(r[0]) if r else 28; i=av.open(a); v,s=i.streams.video[0],i.streams.audio[0]; v.thread_type='AUTO'; sec=float(i.duration/1e6); rate=int(MB*8e6/sec)-170000; rate=min(rate,9000000)
o=av.open(b,'w',options={'movflags':'faststart'}); x=o.add_stream('libx265',rate=60); x.width,x.height,x.pix_fmt=1920,1080,'yuv420p'; x.codec_tag='hvc1'; x.bit_rate=rate; x.options={'preset':'medium','x265-params':f'vbv-maxrate={rate*2//1000}:vbv-bufsize={rate*4//1000}:log-level=error:colorprim=bt709:transfer=bt709:colormatrix=bt709'}; y=o.add_stream('aac',rate=48000); y.layout='stereo'; y.bit_rate=160000
n=0
for p in i.demux(v,s):
    for f in p.decode():
        if p.stream is v: g=f.reformat(1920,1080,'yuv420p',interpolation='AREA'); g.pts=n; g.time_base=fractions.Fraction(1,60); n+=1; [o.mux(q) for q in x.encode(g)]
        else: f.pts=None; [o.mux(q) for q in y.encode(f)]
[o.mux(q) for q in x.encode(None)]; [o.mux(q) for q in y.encode(None)]; o.close(); import os; print(b,n,round(os.path.getsize(b)/1e6,1),'MB',rate)
