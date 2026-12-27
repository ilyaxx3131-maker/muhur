from design import *
import subprocess as sp,wave,math
from board import names3
font(names3[2])
names.append('IMG_8241.mp4')
project=here/'layers';project.mkdir(exist_ok=True)
cuts=[(0,38.30,251,'Bir-Is-Gunu'),(1,.17,157,'Ayrintilar'),(4,1.67,148,'Tedavi-Odasi'),(2,0,74,'Yakindan'),(5,0,251,'Gun-Devam-Ediyor')]
ff=c.ff
def wavread(p):
    with wave.open(str(p),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==48000
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).astype('f')/32768
fx=wavread(next(here.glob('music*.wav')))
def soundtrack(j,n):
    length=n*1600; a=np.zeros((length,2),np.float32)
    def mix(s,t,gain,fade=.02):
        k=round(t*48000);s=s[:length-k].copy();w=min(len(s)//2,round(48000*fade))
        s[:w]*=np.linspace(0,1,w)[:,None];s[-w:]*=np.linspace(1,0,w)[:,None]
        a[k:k+len(s)]+=s*10**(gain/20)
    def cue(l,r,t,g,fade=.025):mix(fx[round(l*48000):round(r*48000)],t,g,fade)
    # Continuous low room air. Voice-free stems only.
    bed=fx[round(8.55*48000):round(11.9*48000)]
    for t in (0,3.05,6.1):
        if t<n/30:mix(bed,t,17,.30)
    if j==0:
        mix(wavread(here.parent/'story-keys-v2.wav'),0,-1.7)
        cue(1.02,2.38,4.90,30)
    if j==1:
        cue(8.00,9.3,.03,25,.07)
        cue(3.12,7.88,.75,25)
    if j==2:
        cue(8.3,11.1,.07,26,.07);cue(11.0,12.6,3.1,24,.12)
    if j==3:
        cue(9.2,11.9,.05,25,.15)
    if j==4:
        cue(8.1,11.4,.15,26,.09);cue(10.3,12.7,4.8,24,.14)
    a*=min(1,.88/max(.001,np.max(np.abs(a))))
    path=project/f'{j}.wav'
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,48000,0,'NONE','NONE'));w.writeframes(np.rint(a*32767).astype('<i2').tobytes())
    return path
def ramp(t):
    x=min(1.,max(0.,t));return x*x*(3-2*x)
logo=old.mark[:,:,3]
def wordmark(j,f):
    # Isolate the original smile contour from the lettering.
    a=logo.copy()
    if j in (0,4):
        t=ramp((f-(12 if j==0 else 145))/(39 if j==0 else 47))
        if t<1:
            y,x=np.ogrid[:298,:985]
            curve=((y>177)&(x>324)&(x<422))|((y>221)&(x>=422))|((x>837)&(y>70))
            a[curve]=(a[curve]*np.clip((306+695*t-np.broadcast_to(x,a.shape)[curve])/11,0,1)).astype('uint8')
    return cv2.resize(a,(161,49),interpolation=cv2.INTER_AREA)
first={}
for i,line in enumerate(c.lines):
    px=size(line,[294,520][i])
    for n in range(len(c.units(line))+1):
        first[i,n]=maskline(''.join(c.units(line)[:n]),px,[110,189][i])
last=maskline('و روز ادامه دارد...',size('و روز ادامه دارد...',284),177)[0]
assert np.nonzero(last)[1].min()>371
def smile():
    a=logo[74:,350:].copy()
    a[:116,:72]=0
    a[:147,72:487]=0
    return cv2.resize(a,(108,35),interpolation=cv2.INTER_AREA)
sig=smile()
def graphic(j,f):
    layer=np.zeros((1280,720,4),np.uint8)
    layer[3:52,3:164,3]=wordmark(j,f)
    if j not in (0,4):return layer
    if j==0:
        ns=[0,0]
        for fr,i,k,ch in c.events:
            if f>=fr:ns[i]=k
        aa,bb=[first[i,ns[i]] for i in [0,1]]
        m=cv2.max(aa[0],bb[0])
        if 6<=f<=64 or 71<=f<=185 or 198<=f<207:
            k=int(f>=71);x=[aa,bb][k][1];y=[110,189][k]
            cv2.rectangle(m,(x-1,y-[48,34][k]),(x+1,y+6),230,-1)
        op=ramp(f/14)
    else:
        # The near hose is in front of the copy. Track its edge and tilt.
        track=[649,628,606,584,550,519,484,451,414,382,359,338,310]
        xx=np.interp(f,np.arange(13)*10,track)
        yy,X=np.ogrid[:260,:720]
        edge=xx-(yy-146)*.142+10
        m=(last*np.clip((X-edge)/8,0,1)*ramp((f-1)/18)).astype('uint8')
        op=ramp(f/44)
    if j==0:t=ramp((f-187)/29)
    else:t=ramp((f-97)/39)
    width=int(t*108)
    if width:
        r=202 if j==0 else 190
        m[r:r+35,590:590+width]=sig[:,:width]
    a=m.astype('f')/255
    shadow=cv2.GaussianBlur(m,(0,0),3.7).astype('f')/255
    yy=np.arange(1280,dtype='f')[:,None]
    shade=.405*op*c.ease((yy-(626 if j==0 else 677))/231)*(1-c.ease((yy-1020)/244))
    layer[600:,:,3]=np.rint(shade[600:]*255)
    sub=layer[782:1042]
    black=1-(1-shade[782:1042])*(1-.86*np.roll(shadow,3,axis=0))
    coverage=a+(1-a)*black
    sub[:,:,3]=np.rint(coverage*255)
    sub[:,:,:3]=np.rint((a/np.maximum(coverage,1e-5))[:,:,None]*np.array([247,252,255],dtype='f'))
    return layer
def motion(im,j,f,n):
    if j==4:return im
    t=ramp(f/n)
    z=[1+.026*t,1.017-.017*t,1+.014*t,1.02-.02*t][j]
    anchor=[(403,635),(356,738),(330,740),(283,688)][j]
    return cv2.warpAffine(im,cv2.getRotationMatrix2D(anchor,0,z),(720,1280),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def render(j):
    i,start,n,slug=cuts[j]
    wav=soundtrack(j,n)
    path=project/f'{j+1:02}-{slug}.mp4'
    print(path.name,flush=True)
    raw=[ff,'-v','error','-ss',str(start),'-i',str(root/names[i]),'-map','0:v:0','-an','-vf','fps=30,scale=in_color_matrix=bt709:out_range=full,format=bgr24','-frames:v',str(n),'-f','rawvideo','-']
    pipe=[ff,'-v','error','-y','-f','rawvideo','-s','720x1280','-r','30','-pix_fmt']
    cmd=pipe+['bgr24','-i','-','-i',str(wav),'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-preset','veryfast','-threads','5','-crf','13','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(path)]
    gfx=pipe+['bgra','-i','-','-an','-c:v','qtrle','-pix_fmt','argb',str(path.with_suffix('.mov'))]
    with sp.Popen(raw,stdout=sp.PIPE) as dec,sp.Popen(cmd,stdin=sp.PIPE) as enc,sp.Popen(gfx,stdin=sp.PIPE) as over:
        fixed=graphic(j,0).tobytes() if j not in (0,4) else None
        for f in range(n):
            data=dec.stdout.read(720*1280*3)
            assert len(data)==720*1280*3,(f,n)
            im=np.frombuffer(data,np.uint8).reshape(1280,720,3)
            if j==1:im=im.copy();old.smoothdata(im,start+f/30)
            enc.stdin.write(motion(im,j,f,n).tobytes())
            over.stdin.write(fixed or graphic(j,f).tobytes())
        over.stdin.close();enc.stdin.close()
        assert over.wait()==0 and enc.wait()==0 and dec.wait()==0
if __name__=='__main__':
    for j in (map(int,sys.argv[1:]) if sys.argv[1:] else range(5)):render(j)
