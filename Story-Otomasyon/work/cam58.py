from pathlib import Path
import subprocess as sp
from reel import cv2 as cv, np, ff, home, correction, path
from v2 import make_lut,color,ease
src=home/'Desktop/Dr-Kord-Gulumseme-Final.mp4'
def run(*a):
 sp.run([ff,'-v','error','-y',*map(str,a)],check=True)
run('-i',src,'-map','0:v','-c','copy','-frames:v',80,'work/cam58head.mp4')
run('-ss','7.833333','-i',src,'-map','0:v','-c','copy','work/cam58end.mp4')
start=123
length=183-start
off=correction(58,np.arange(length))
raw=cv.VideoCapture(path(58))
video=cv.VideoCapture(str(src))
video.set(1,80)
lut=make_lut(58)
levels=np.arange(256)
# Use the stable first second as a reference for the phone exposure change.
def quantiles(img):
 gray=cv.cvtColor(cv.resize(img,(180,320),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
 return np.percentile(gray,[3,15,35,55,80,95,99])
def camera(j,im):
 global ref
 q=quantiles(im)
 if j==0:ref=q
 if j>=51:
  adj=np.interp(levels,[0,*q,255],[0,*ref,255])
  im=cv.LUT(im,np.clip(adj,0,255).round().astype('uint8'))
 t=j/(length-1)
 u=.45*t+.55*ease(t)
 z=1.105+.135*u
 x=(.534+.027*u)*1080+off[j,0]*.62
 y=(.493-.016*u)*1920+off[j,1]*.62
 mat=np.array([[z,0,540-z*x],[0,z,960-z*y]])
 im=cv.warpAffine(im,mat,(1080,1920),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
 im=color(im,58,lut)
 tone=np.interp(levels,[0,20,40,65,112,150,180,210,255],[0,4,13,44,106,153,187,218,254])
 warmth=np.interp(levels,[0,48,165,220,255],[0,.3,1,.65,0])
 table=np.clip(np.stack([tone-6*warmth,tone+warmth,tone+2*warmth],1),0,255).round().astype('uint8').reshape(256,1,3)
 im=cv.LUT(im,table)
 return cv.addWeighted(im,1.14,cv.GaussianBlur(im,(5,5),1),-.14,0)
cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','fast','-threads','5','-crf','12','-pix_fmt','yuv420p','-video_track_timescale','12288','work/cam58middle.mp4']
with sp.Popen(cmd,stdin=sp.PIPE) as e:
 for i in range(80,188):
  ok,frame=video.read();assert ok
  if start<=i<183:
   ok,b=raw.read();assert ok
   img=camera(i-start,b)
   mix=ease((i-start+1)/6)
   frame=cv.addWeighted(frame,1-mix,img,mix,0) if mix<1 else img
  e.stdin.write(frame.tobytes())
 e.stdin.close()
 assert e.wait()==0
Path('work/cam58list.txt').write_text("file 'cam58head.mp4'\nduration 3.333333\nfile 'cam58middle.mp4'\nduration 4.500000\nfile 'cam58end.mp4'\n")
run('-f','concat','-safe','0','-i','work/cam58list.txt','-i',src,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','work/cam58preview.mp4')
