from pathlib import Path
import subprocess as sp
import time,os

root=Path(__file__).resolve().parents[1]
layers=root/'work/story-edit/layers'
names=['01-Bir-Is-Gunu','02-Ayrintilar','03-Tedavi-Odasi','04-Yakindan','05-Gun-Devam-Ediyor']
sources=[layers/(name+'.mp4') for name in names]
def available():
    return all(p.with_suffix(ext).is_file() for p in sources for ext in ('.mp4','.webm','.mov'))
def composite(source,folder,lut=None,tick=lambda f:None):
    ff=str(next((root/'.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'),'ffmpeg'))
    folder.mkdir(exist_ok=True,parents=True)
    work=lut.parent if lut else folder
    temp=folder/(source.stem+'.partial.mp4')
    dst=folder/source.name
    grade='format=gbrp16le,lut3d=file='+lut.name+':interp=trilinear,' if lut else ''
    vf=('[0:v]scale=in_color_matrix=bt709:out_range=full,'+grade+'format=rgb24[base];'
        '[1:v]format=rgba[ink];[base][ink]overlay=format=rgb:alpha=straight:shortest=1,'
        'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]')
    args=[ff,'-v','error','-y','-nostdin','-i',str(source),'-i',str(source.with_suffix('.mov')),
          '-filter_complex',vf,'-map','[v]','-map','0:a:0','-c:a','copy','-c:v','libx264','-preset','veryfast',
          '-crf','15','-threads','6','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-movflags','+faststart','-progress','pipe:1',str(temp)]
    try:
        with sp.Popen(args,cwd=work,stdout=sp.PIPE,creationflags=getattr(sp,'CREATE_NO_WINDOW',0)) as process:
            for line in process.stdout:
                if line.startswith(b'frame='): tick(int(line.split(b'=')[1]))
        if process.returncode:raise RuntimeError('Video aktarılamadı. '+source.name)
        temp.replace(dst)
    finally:temp.unlink(missing_ok=True)
    return dst
if __name__=='__main__':
    for src in sources:print(composite(src,root/'Dr-Kord-Seri-02').name,flush=True)
