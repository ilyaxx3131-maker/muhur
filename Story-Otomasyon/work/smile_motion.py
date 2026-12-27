import sys, subprocess as sp
from pathlib import Path
sys.path.insert(0,'.video-tools')
import cv2 as cv, numpy as np
cv.setNumThreads(4)
ff=str(next(Path('.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')))
src=Path.home()/'Desktop/Dr-Kord-Zoom-Duzeltilmis.mp4'
raw=cv.VideoCapture(str(Path.home()/'Downloads/20261217_134636.mp4'))
raw.set(1,132)
frames=[raw.read()[1] for _ in range(17)]
assert all(f is not None and f.shape==(1920,1080,3) for f in frames)
small=[cv.resize(cv.cvtColor(f,cv.COLOR_BGR2GRAY),(540,960),interpolation=cv.INTER_AREA) for f in frames]
y,x=np.mgrid[:1920,:1080].astype('f')
grid=np.dstack((x,y))
def motion(a,b):
 flow=cv.calcOpticalFlowFarneback(a,b,None,.5,4,23,4,7,1.5,0)
 return cv.resize(flow,(1080,1920))*2
def sample(t):
 k=int(t); f=t-k
 if f<.001: return frames[k]
 a,b=small[k:k+2]
 left=cv.remap(frames[k],grid-motion(a,b)*f,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
 right=cv.remap(frames[k+1],grid-motion(b,a)*(1-f),None,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
 return cv.addWeighted(left,1-f,right,f,0)
def ease(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)
v=cv.VideoCapture(str(src))
v.set(1,415)
logo=v.read()[1][700:1120]
def shot(t):
 u=t/24
 moment=.55*t+2.8*(1-(1-u)**4)
 im=sample(moment)
 z=(1+2.28*ease((moment+13)/17)+.105*ease((moment-4)/8))*.405
 z*=1+.04*ease((t-4)/24)
 dx=191-195*z-18*ease((moment-7)/10)
 dy=181-182*z-12*(1-ease(moment/6))-6*ease((moment-9)/8)
 im=cv.warpAffine(im,np.float32([[z,0,dx*3],[0,z,dy*3]]),(1080,1920),flags=cv.INTER_CUBIC)
 im=cv.convertScaleAbs(im,alpha=1.01,beta=2)
 sigma=[29,24,19,15,12,9,7,5,3.8,2.4,1.3,.7,.2][min(t,12)]
 alpha=cv.GaussianBlur(logo,(0,0),sigma).astype('f')/255
 im[700:1120]=np.clip(im[700:1120]*(1-alpha)+255*alpha,0,255).astype('uint8')
 return im
v.set(1,336)
enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','fast','-threads','5','-crf','12','-pix_fmt','yuv420p','-video_track_timescale','12288','work/smile_motion.mp4'],stdin=sp.PIPE)
for i in range(336,467):
 ok,im=v.read();assert ok
 if i==398:
  for t in range(25): enc.stdin.write(shot(t).tobytes())
 if not 398<=i<=410:enc.stdin.write(im.tobytes())
enc.stdin.close();assert enc.wait()==0
Path('work/smile_motion.txt').write_text("file 'smile_head.mp4'\nduration 14\nfile 'smile_motion.mp4'\n")
sp.run([ff,'-v','error','-y','-f','concat','-safe','0','-i','work/smile_motion.txt','-i',str(src),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','work/smile_ready.mp4'],check=True)
