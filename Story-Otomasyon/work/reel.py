import subprocess as sp
import numpy as np
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops,ImageEnhance
root=Path(__file__).resolve().parents[1]
ff=str(next((root/'.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')))
home=Path.home()
size=(1080,1920)
import sys
sys.path.insert(0,str(root/'.video-tools'))
import cv2
cv2.setNumThreads(3)
target=root/'Dr-Kord-Reels-Final.mp4'
def path(i):
    return str(home/'Downloads'/f'20261217_13{4600+i}.mp4')
def ramp(n,start,extra=0,center=.5,span=.18):
    t=np.linspace(0,1,n)
    m=np.cumsum(np.exp(-.5*((t-center)/span)**2))
    return start+np.arange(n)+np.rint(extra*(m-m[0])/(m[-1]-m[0])).astype(int)
# Original frame numbers, zoom and optical centre in source coordinates
shots=[
 (109,ramp(89,104,11,.73,.11),1.11,1.19,.483,.505,1.04),
 (12,ramp(47,45),1.255,1.265,.412,.455,1.0),
 (24,ramp(74,29,12,.25,.13),1.155,1.12,.50,.506,1.035),
 (208,ramp(71,55,31,.37,.16),1.23,1.28,.504,.505,1.065),
 (49,ramp(59,12,39,.63,.18),1.18,1.27,.52,.463,1.04),
 (36,ramp(35,92),1.17,1.25,.515,.451,1.015),
 (36,ramp(22,131),1.39,1.425,.54,.355,1.0)]
def decode(i,first,last,small):
    w,h=(270,480) if small else size
    vf=f'trim=start_frame={first}:end_frame={last+1},'
    vf+='scale=270:480:flags=area,format=gray' if small else 'hqdn3d=1.15:1.6:1.8:2.4,scale=in_color_matrix=bt709:out_range=full,format=rgb24'
    args=[ff,'-loglevel','error','-i',path(i),'-an','-vf',vf,'-fps_mode','passthrough','-pix_fmt','gray' if small else 'rgb24','-f','rawvideo','-']
    with sp.Popen(args,stdout=sp.PIPE) as p:
        for _ in range(first,last+1):
            b=p.stdout.read(w*h*(1 if small else 3))
            if not b: raise ValueError((i,first,last,_))
            yield np.frombuffer(b,dtype=np.uint8).reshape(h,w) if small else Image.frombytes('RGB',size,b)
        p.stdout.close()
        assert p.wait()==0
def correction(i,frames):
    traj=[np.zeros(2)]
    prev=None
    for frame in decode(i,frames[0],frames[-1],True):
        if prev is not None:
            pts=cv2.goodFeaturesToTrack(prev,240,.006,8,blockSize=5)
            new,ok,err=cv2.calcOpticalFlowPyrLK(prev,frame,pts,None,winSize=(23,23),maxLevel=3)
            mask=(ok.ravel()==1)&(err.ravel()<24)
            flow=(new-pts).reshape(-1,2)[mask]
            if i==36 and frames[0]==131:
                xy=pts.reshape(-1,2)[mask]
                face=flow[(xy[:,1]<205)&(abs(xy[:,0]-145)<60)]
                if len(face)>5: flow=face
            traj.append(traj[-1]+4*np.median(flow,axis=0) if len(flow) else traj[-1])
        prev=frame
    pathxy=np.array(traj)
    kern=np.exp(-.5*(np.arange(-12,13)/4.3)**2)
    pad=np.pad(pathxy,((12,12),(0,0)),mode='reflect',reflect_type='odd')
    smooth=np.stack([np.convolve(a,kern/kern.sum(),'valid') for a in pad.T],1)
    out=pathxy-smooth
    if i==36 and frames[0]==131:
        out=pathxy-pathxy.mean(0)
    return np.tanh(out/[42,46])*[42,46]*.91
def grade_lut(gain):
    vals=np.arange(256)
    base=np.interp(vals,[0,15,32,55,90,128,165,200,227,245,255],[5,11,22,39,73,112,151,183,209,231,245])*gain
    channels=[]
    for tone in ([-2,-4,-1,2,2,1],[0,2,2,1,0,0],[3,6,6,3,-1,-1]):
        channels.extend(np.clip(np.rint(base+np.interp(vals,[0,40,90,155,215,255],tone)),0,255).astype(int).tolist())
    return channels
def light(cx,cy):
    y,x=np.mgrid[0:480,0:270]
    d=((x/270-cx)*1.44)**2+((y/480-cy)*1.9)**2
    amount=.995-.22*d-.19*np.clip((.285-y/480)/.285,0,1)**1.4
    return Image.fromarray((np.clip(amount,.53,1)*255).astype('uint8')).resize(size).convert('RGB')
def soften(im,x,y,w,h):
    box=(int(x-w),int(y-h),int(x+w),int(y+h))
    yy,xx=np.mgrid[-h:h,-w:w]
    alpha=Image.fromarray((np.clip((1-(xx/w)**2-(yy/h)**2)*2.65,0,1)*255).astype('uint8'))
    im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(24)),box,alpha)
def render():
    total=0
    for k,(i,frames,z0,z1,cx,cy,gain) in enumerate(shots):
        offsets=correction(i,frames)
        lut=grade_lut(gain)
        grad=light(.5,.4 if i in (36,12) else .49)
        print(i,frames[0],frames[-1],total,'offset',np.abs(offsets).max(0).round(1),flush=True)
        selected=set(frames)
        j=0
        for idx,im in enumerate(decode(i,frames[0],frames[-1],False),frames[0]):
            if idx not in selected: continue
            t=j/(len(frames)-1)
            z=z0+(z1-z0)*t*t*(3-2*t)
            dx,dy=offsets[idx-frames[0]]
            if i==12 and 55<=idx<=75:
                xx=np.interp(idx,[54,64,70,75],[1170,1015,908,832])
                soften(im,xx,1088,116,100)
            if i==36 and k==6:
                soften(im, np.interp(idx,[131,143,152],[766,770,817]),1455,135,119)
            w,h=1080/z,1920/z
            left=np.clip(cx*1080-w/2+dx,0,1080-w)
            top=np.clip(cy*1920-h/2+dy,0,1920-h)
            im=im.resize(size,Image.Resampling.BICUBIC,box=(left,top,min(1080,left+w),min(1920,top+h)))
            im=ImageEnhance.Color(im).enhance(.865)
            im=ImageChops.multiply(im.point(lut),grad)
            if total<7: im=ImageEnhance.Brightness(im).enhance(.34+.66*np.sin(total*np.pi/14))
            if total>=391: im=ImageEnhance.Brightness(im).enhance(np.cos((total-390)*np.pi/14))
            yield im
            total+=1
            j+=1
    assert total==397
    logo=Image.open(home/'Desktop/LOGO/-1493263382537363711_320577381309181.jpg').convert('L')
    logo=logo.point(lambda x: max(0,min(243,(x-8)*1.03)))
    logo=logo.crop((42,388,1038,696)).resize((522,161),Image.Resampling.LANCZOS)
    panel=Image.new('L',size)
    panel.paste(logo,(279,869))
    for j in range(23):
        yield panel.point(lambda p:p*min(1,(j+2)/4,(23-j)/4)).convert('RGB')
args=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.29:3:3:0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','fast','-crf','15','-maxrate','22M','-bufsize','40M','-movflags','+faststart',str(target)]
if __name__=='__main__':
    with sp.Popen(args,stdin=sp.PIPE) as enc:
        for frame in render():
            enc.stdin.write(frame.tobytes())
        enc.stdin.close()
        assert enc.wait()==0
