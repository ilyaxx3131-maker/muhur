from reel import cv2,root,sys,sp,ff,np,Image,home,path,correction
from collections import deque
import os
cv2.setNumThreads(3)
W,H=1080,1920
F=30
work=root/'work'
# Timeline in frames. Keep one recorded frame per output frame.
# id, timeline in/out, source in, crop, optical centre
edits=[
 (109,0,117,84,1.016,.498,.50),
 (12,111,158,45,1.226,.414,.454),
 (24,152,229,20,1.128,.51,.51),
 (208,254,385,36,1.145,.50,.50),
 (49,374,503,9,1.122,.523,.47),
 (58,492,590,10,1.055,.5,.5),
 (36,580,645,62,1.107,.523,.483),
 (36,639,661,131,1.361,.539,.368)]
def ease(t):
    a=min(1.,max(0.,t))
    return a*a*(3-2*a)
def source(i,a,b):
    args=[ff,'-v','error','-i',path(i),'-an','-vf',f'trim=start_frame={a}:end_frame={b},scale=in_color_matrix=bt709:out_range=full,format=bgr24','-fps_mode','passthrough','-f','rawvideo','-']
    with sp.Popen(args,stdout=sp.PIPE) as p:
        for idx in range(a,b):
            buf=p.stdout.read(W*H*3)
            assert len(buf)==W*H*3
            yield np.frombuffer(buf,np.uint8).reshape((H,W,3))
        p.stdout.close()
        assert p.wait()==0
# Gentle toe, open shadow detail and a soft shoulder on the white walls.
def make_lut(i):
    x=np.arange(256)
    m=1.5 if i in (208,109,58) else 0
    l=np.interp(x,[0,9,22,44,75,124,165,204,230,245,255],[2,6,21,46+m,79+m,130+m,171+m,206,227,239,247])
    warm=np.interp(x,[0,32,115,180,255],[0,.2,1,.85,0])
    return np.round(np.stack((l-warm*3.1,l+warm*.3,l+warm*2.35),1)).astype('uint8').reshape(256,1,3)
def color(im,i,lut):
    img=cv2.LUT(im,lut)
    b,g,r=cv2.split(img)
    # Affect only already green pixels, leaving neutral tiles and skin alone.
    green=cv2.subtract(g,cv2.max(b,r))
    g=cv2.addWeighted(g,1,green,.085,0)
    if i==109:
        # Tame red monitor overlays without softening the photographed display.
        red=cv2.subtract(r,cv2.max(b,g))
        red=cv2.subtract(red,14)
        r=cv2.addWeighted(r,1,red,-.45,0)
        g=cv2.addWeighted(g,1,red,.105,0)
        b=cv2.addWeighted(b,1,red,.075,0)
    return cv2.merge((b,g,r))
def privacy(im,x,y,w,h):
    x,y=int(x),int(y)
    a,b=max(0,x-w),min(x+w,W)
    if b<=a: return
    region=im[y-h:y+h,a:b]
    yy,xx=np.mgrid[-h:h,a-x:b-x]
    m=np.clip((1-(xx/w)**2-(yy/h)**2)*2.9,0,1).astype('f')[:,:,None]
    soft=cv2.resize(cv2.GaussianBlur(cv2.resize(region,(20,20)),(9,9),2.3),(b-a,2*h),interpolation=cv2.INTER_CUBIC)
    region[:]=region*(1-m)+soft*m
def track():
    frames=list(source(36,131,153))
    gray=[cv2.cvtColor(a[380:800,300:850],cv2.COLOR_BGR2GRAY) for a in frames]
    pts=cv2.goodFeaturesToTrack(gray[17],200,.005,7)
    pts=pts[(abs(pts[:,0,0]-300)<100)&(abs(pts[:,0,1]-220)<100)]
    locations=[]
    for b in gray:
        n,ok,err=cv2.calcOpticalFlowPyrLK(gray[17],b,pts,None,winSize=(19,19),maxLevel=3)
        delta=(n-pts)[ok[:,0]==1].reshape(-1,2)
        locations.append(np.median(delta,axis=0)+[599,622])
    return locations
def shot(k):
    i,start,end,first,z,cx,cy=edits[k]
    last=first+end-start
    lut=make_lut(i)
    off=correction(i,np.arange(first,last))*(.21 if k==0 else .46)
    print('scene',k,i,start,end,'correction',np.max(abs(off),0).round(2),flush=True)
    for t,im in enumerate(source(i,first,last)):
        j=t+first
        dx,dy=off[t]
        left=np.clip(cx*W-W/(2*z)+dx,0,W-W/z)
        top=np.clip(cy*H-H/(2*z)+dy,0,H-H/z)
        if i==12 and 55<=j<=76:
            im=im.copy()
            privacy(im,np.interp(j,[54,64,70,75],[1170,1015,908,832]),1088,122,105)
        if k==7:
            im=im.copy()
            privacy(im,np.interp(j,[131,143,152],[766,770,817]),1455,136,127)
            eye=(mouth[t]-[left,top])*z
        else: eye=None
        M=np.array([[z,0,-left*z],[0,z,-top*z]])
        frame=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        yield color(frame,i,lut),eye
def timeline():
    tail=deque()
    for k,item in enumerate(edits):
        i,start,end,first,*_=item
        if k==3:
            for f in range(edits[2][2],edits[3][1]):
                yield f,np.zeros((H,W,3),dtype='uint8'),None
        overlap=len(tail)
        keep=edits[k+1][1] if k+1<len(edits) else end
        for j,(im,pos) in enumerate(shot(k)):
            if j<overlap:
                alpha=ease((j+1)/(overlap+1))
                im=cv2.addWeighted(tail.popleft(),1-alpha,im,alpha,0)
            if start+j<keep:
                yield start+j,im,pos
            else: tail.append(im)
    # End the live shot before the phone zooms back. Hold its final exposure under the mark.
    for j in range(661,780):
        z=1+.031*ease((j-660)/75)
        a=cv2.getRotationMatrix2D(tuple(pos),0,z)
        yield j,cv2.warpAffine(im,a,(W,H),flags=cv2.INTER_CUBIC) if j<735 else np.zeros_like(im),pos
def encode():
    outfile=root/'Dr-Kord-Reels-V2-Sessiz.mp4'
    args=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.21:3:3:0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','veryfast','-crf','15','-maxrate','28M','-bufsize','56M','-movflags','+faststart',str(outfile)]
    with sp.Popen(args,stdin=sp.PIPE) as enc:
        for count,(j,im,pos) in enumerate(timeline()):
            assert j==count
            if j>=642: im=finish(im,j/F,pos)
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        assert enc.wait()==0 and count==779
    sp.run([ff,'-y','-v','error','-i',str(outfile),'-i',str(work/'V2.m4a'),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(root/'Dr-Kord-Reels-V2.mp4')],check=True)

# Isolate the actual sweep in the supplied transparent wordmark.
art=np.asarray(Image.open(home/'Desktop/LOGO/-6324809056795943168_51608781844767.png'))[:,:,3].astype('f')/255
ay,ax=np.mgrid[:298,:985].astype('f')
stroke=np.interp(np.arange(985),
    [300,320,345,380,420,460,500,550,600,640,700,765,820,860,900,930,950,960,980],
    [186,199,212,231,249,262,273,282,286,286,281,267,246,224,195,166,141,147,155])
smile=((ax>318)&(abs(ay-stroke[None,:])<18)).astype('f')*art
gy,gx=np.mgrid[0:H:4,0:W:4].astype('f')
def fog(m,sigma):
    sm=cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(sm,(0,0),sigma*.25),(W,H),interpolation=cv2.INTER_LINEAR)
def finish(im,t,pos):
    # Mouth coordinates come directly from tracked motion in the recorded shot.
    x,y=pos
    dark=max(0,min(1,(t-22.72)/1.7))
    if dark:
        d=np.sqrt(((gx-x)/785)**2+((gy-y)/1150)**2)
        a=np.clip((1.45-d-2.33*dark)/.88+.93,0,1)
        a=a*a*(3-2*a)
        im=cv2.convertScaleAbs(im.astype('f')*cv2.resize(a,(W,H))[:,:,None])
    move=ease((t-21.99)/1.12)
    scale=.238+(.635-.238)*move
    left=(1-move)*(x-635*scale)+move*(W-985*scale)/2
    top=(1-move)*(y-257*scale)+move*(946-149*scale)
    M=np.array([[scale,0,left],[0,scale,top]])
    front=318+700*ease((t-21.42)/.48)
    sweep=smile*np.clip((front-ax)/44,0,1)
    full=ease((t-22.08)/.55)
    stamp=sweep*(1-full)+art*full
    def warp(layer):
        if scale<.5:
            layer=cv2.GaussianBlur(layer,(0,0),.43/scale)
        return cv2.warpAffine(layer,M,(W,H),flags=cv2.INTER_LINEAR)
    mark=warp(stamp)
    if t<24.45:
        pulse=np.exp(-((t-21.965)/.105)**2)+.55*np.exp(-((t-22.465)/.125)**2)
        trace=warp(sweep*(.23+pulse+np.exp(-((ax-front+33)/92)**2)*1.3))
        glow=fog(trace,13)*.94+fog(trace,40)*1.28
        shadow=fog(mark,10)*.75
        if t<22.09:
            # A small travelling glint, not a full-frame flash.
            sx=left+scale*(front-23)
            sy=top+scale*stroke[int(np.clip(front-23,0,984))]
            halo=np.exp(-((gx-sx)/41)**2-((gy-sy)/4.6)**2)
            halo+=np.exp(-((gx-sx)/10)**2-((gy-sy)/10)**2)
            glow+=cv2.resize(halo,(W,H))*.68*ease((t-21.42)/.12)*(1-ease((t-21.9)/.14))
        im=im.astype('f')*(1-shadow[:,:,None])
        im+=(255-im)*(np.clip(glow,0,1)*(1-ease((t-22.48)/.7)))[:,:,None]
    opacity=1-ease((t-25.48)/.52)
    out=im*(1-mark[:,:,None])+mark[:,:,None]*251
    return cv2.convertScaleAbs(out,alpha=opacity)

if __name__=='__main__':
    mouth=track()
    encode()
