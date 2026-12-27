import v2
from v2 import np, cv2, root, work, sp, ff, color, make_lut, privacy, source, correction

# Preserve original capture order through the entire last take.
v2.edits=[
    (109,0,90,109,1.016,.498,.5),
    (12,80,188,16,1.058,.494,.49),
    (24,178,229,29,1.128,.51,.51),
    (208,254,407,31,1.145,.50,.50),
    (49,396,532,6,1.122,.523,.47),
    (58,521,586,14,1.055,.5,.5),
    (36,575,780,0,1.0,.5,.5)]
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
    for j,im in enumerate(source(i,first,last),first):
        if i==12:
            if 55<=j<=81 or j>=91:
                im=im.copy()
                x=np.interp(j,[54,64,70,75,80,91,96,110,123],[1170,1015,908,832,775,575,510,307,111])
                y=np.interp(j,[54,80,91,123],[1090,1076,1068,1064])
                privacy(im,x,y,116,95)
            dx,dy=offsets[j-first]
            mat=np.array([[z,0,540-z*(1080*cx+dx)],[0,z,960-z*(1920*cy+dy)]])
            im=cv2.warpAffine(im,mat,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        elif 127<=j<=156:
            im=im.copy()
            keys=[127,128,130,132,142,152,154,155,156]
            x=np.interp(j,keys,[665,707,748,760,766,815,783,713,673])
            y=np.interp(j,keys,[1204,1300,1402,1441,1452,1452,1380,1255,1170])
            privacy(im,x,y,124,111)
        yield color(im,i,lut),None
v2.shot=natural
out=root/'Dr-Kord-Reels-V4.mp4'
track=work/'V2.m4a'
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
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for count,(j,im,_) in enumerate(v2.timeline()):
            assert j==count
            enc.stdin.write(im.tobytes())
            if j==779:
                break
        enc.stdin.close()
        assert enc.wait()==0 and count==779
