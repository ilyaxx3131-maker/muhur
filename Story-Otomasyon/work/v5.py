import v2
from v2 import np, cv2, root, work, home, sp, ff, source, make_lut, color, correction

# No pose before the move, no second angle of the crossing.
v2.edits=[
    (109,0,120,81,1.016,.498,.5),
    (12,110,184,44,1.058,.494,.49),
    (24,174,229,26,1.128,.51,.51),
    (208,254,420,26,1.145,.50,.50),
    (49,409,549,4,1.122,.523,.47),
    (58,538,644,6,1.055,.5,.5),
    (36,633,780,58,1.0,.5,.5)]
normal=v2.shot
def natural(k):
    if k not in (1,6):
        yield from normal(k)
        return
    i,start,end,first,z,cx,cy=v2.edits[k]
    last=first+end-start
    lut=make_lut(i)
    if k==1:
        offsets=correction(i,np.arange(first,last))*.46
    for j,im in enumerate(source(i,first,last)):
        if i==12:
            dx,dy=offsets[j]
            mat=np.array([[z,0,540-z*(1080*cx+dx)],[0,z,960-z*(1920*cy+dy)]])
            im=cv2.warpAffine(im,mat,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        yield color(im,i,lut),None
v2.shot=natural

def dry_mix():
    rate=48000
    def at(t): return round(rate*t)
    x=np.frombuffer(sp.check_output([ff,'-v','error','-i',str(home/'Downloads/Her Nerdeysen(MP3_160K).mp3'),'-t','33','-ac','2','-ar',str(rate),'-f','f32le','-']),np.float32).reshape(-1,2)
    def fade(n):return (.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
    start,end=at(23.6585625),at(27.592979166666666)
    m=at(.022)
    cross=fade(m)
    intro=np.concatenate((x[at(15):end-m],x[end-m:end]*(1-cross)+x[start-m:start]*cross,x[start:at(31.511)]))
    # Repeat the original two-beat sample at unity gain, no delay, filters or reverb.
    unit=at(120/122)
    tail=x[at(31.511):at(31.511)+unit].copy()
    m=at(.035)
    tail[-m:] = tail[-m:]*(1-fade(m))+x[at(31.511)-m:at(31.511)]*fade(m)
    out=np.concatenate([intro,np.tile(tail,(6,1))])[:at(26)]
    out[:at(.012)]*=fade(at(.012))
    out[-at(.075):]*=1-fade(at(.075))
    out*=.905/np.abs(out).max()
    sp.run([ff,'-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','pcm_f32le',str(track)],input=out.astype('<f4').tobytes(),check=True)

out=root/'Dr-Kord-Reels-V5.mp4'
track=work/'V5-dry.wav'
audio=('aresample=48000,aformat=sample_fmts=fltp,asplit=2[plain][low];'
       '[plain]atrim=end=8.70[a];'
       '[low]bass=f=108:t=q:w=0.7:g=2.7:precision=f32,atrim=start=8.47,asetpts=PTS-STARTPTS[b];'
       '[a][b]acrossfade=d=0.23:c1=tri:c2=tri,volume=-1.9dB,alimiter=limit=0.864:attack=5:release=90:level=0:latency=1,atrim=end=26')
cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
     '-i',str(track),'-map','0:v','-map','1:a','-af',audio,'-c:a','aac','-b:a','288k',
     '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.21:3:3:0',
     '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
     '-c:v','libx264','-preset','veryfast','-crf','15','-maxrate','28M','-bufsize','56M','-movflags','+faststart',str(out)]
if __name__=='__main__':
    dry_mix()
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for count,(j,im,_) in enumerate(v2.timeline()):
            assert j==count
            enc.stdin.write(im.tobytes())
            if j==779:
                break
        enc.stdin.close()
        assert enc.wait()==0 and count==779
