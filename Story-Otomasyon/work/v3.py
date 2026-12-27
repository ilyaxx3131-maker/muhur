import v2
from v2 import root, home, ff, cv2, sp, ease

silent = root / 'Dr-Kord-Reels-V3-Sessiz.mp4'
music = root / 'Dr-Kord-Reels-V3-Bass.mp4'
song = home / 'Downloads/Her Nerdeysen(MP3_160K).mp3'

def frames():
    v2.mouth = v2.track()
    for j, im, pos in v2.timeline():
        yield im
        if j == 660:
            break
    for j in range(661,780):
        scale = 1 + .031 * ease((j-660)/119)
        mat = cv2.getRotationMatrix2D(tuple(pos),0,scale)
        yield cv2.warpAffine(im, mat, (1080,1920),flags=cv2.INTER_CUBIC)

args=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-an',
      '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.21:3:3:0',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','veryfast',
      '-crf','15','-maxrate','28M','-bufsize','56M','-movflags','+faststart',str(silent)]
if not silent.exists():
    with sp.Popen(args,stdin=sp.PIPE) as enc:
        for count,frame in enumerate(frames(),1):
            enc.stdin.write(frame.tobytes())
        enc.stdin.close()
        assert enc.wait()==0 and count==780
audio=('atrim=start=15:end=41,asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp,asplit=2[plain][low];'
       '[plain]atrim=end=8.70[a];'
       '[low]bass=f=108:t=q:w=0.7:g=2.7:precision=f32,atrim=start=8.47,asetpts=PTS-STARTPTS[b];'
       '[a][b]acrossfade=d=0.23:c1=tri:c2=tri,volume=-2.5dB,alimiter=limit=0.859:attack=5:release=90:level=0:latency=1')
sp.run([ff,'-y','-v','error','-i',str(silent),'-i',str(song),'-map','0:v:0','-map','1:a:0',
        '-map_metadata','-1','-c:v','copy','-af',audio,
        '-c:a','aac','-b:a','288k','-ar','48000','-movflags','+faststart',str(music)],check=True)
