import sys,subprocess as sp
from pathlib import Path
sys.path.insert(0,'.video-tools')
import cv2 as c,numpy as np
c.setNumThreads(4)
ff=str(next(Path('.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')))
src=Path.home()/'Desktop/Dr-Kord-17.5-Final.mp4'
out=src.with_name('Dr-Kord-Zoom-Duzeltilmis.mp4')
v=c.VideoCapture(str(src));orig=c.VideoCapture(src.name)
def frame(v,i):
 v.set(1,i);return v.read()[1]
logo=frame(v,415)[700:1120]
v.set(1,0);orig=c.VideoCapture(str(Path.home()/'Downloads/20261217_134636.mp4'));orig.set(1,132)
def warp(im,z,x,y):
 return c.warpAffine(im,np.float32([[z,0,x*3],[0,z,y*3]]),(1080,1920),flags=c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-i',str(src),'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-threads','5','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=sp.PIPE)
buf=[]
for i in range(467):
 ok,im=v.read();assert ok
 if 320<=i<=332:buf.append(im)
 if 320<=i<=335:
  t=(i-320)*.8;j=int(t)
  im=c.addWeighted(buf[j],1-t+j,buf[min(j+1,len(buf)-1)],t-j,0)
 if 385<=i<=410:
  z=1+2.28*ease((i-385)/17)+.105*ease((i-402)/8)
  if i<=397:
   old={394:1.387,395:1.792,396:2.303,397:2.44}.get(i,1)
   scale=z/old
   im=warp(im,scale,(1-scale)*180-5*(scale-1),max((1-scale)*320-4*(z-1),-640*(scale-1)) if i<394 else (1-scale)*320+5*(scale-1))
  else:
   clean=orig.read()[1]
   scale=z*.405
   im=warp(clean,scale,191-195*scale,181-182*scale-12*(1-ease((i-398)/6)))
   im=c.convertScaleAbs(im,alpha=1.01,beta=2)
   sigma=[34,29,24,19,15,12,9,7,5,3.8,2.4,1.3,.7,.2][i-397]
   alpha=c.GaussianBlur(logo,(0,0),sigma).astype('f')/255
   alpha*=min(1,(i-395)/3)
   im[700:1120]=np.clip(im[700:1120]*(1-alpha)+255*alpha,0,255).astype('uint8')
 enc.stdin.write(im.tobytes())
enc.stdin.close();assert enc.wait()==0

