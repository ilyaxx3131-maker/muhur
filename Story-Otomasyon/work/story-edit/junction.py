from pathlib import Path
import sys, subprocess as sp
sys.path.insert(0,'.video-tools')
import cv2 as cv,numpy as np
wd=Path('work/story-edit')
original=Path('Renk-Ciktilari/Muhur-20261227-123601-d125')
src=sorted(original.glob('*.mp4'))
ff=str(next(Path('.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')))
def get(p,frames):
    v=cv.VideoCapture(str(p));r=[]
    for f in frames:
        v.set(1, f if f>=0 else v.get(7)+f)
        ok,im=v.read();assert ok;r.append(im)
    v.release();return r
def small(im):return cv.resize(im,(144,256),interpolation=cv.INTER_AREA)
if __name__=='__main__':
    cv.imwrite(str(wd/'junction.jpg'),np.vstack([np.hstack(list(map(small,get(src[i],[-12,-1])+get(src[i+1],[0,11])))) for i in range(4)]))
