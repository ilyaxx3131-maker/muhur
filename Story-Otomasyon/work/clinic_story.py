from pathlib import Path
import subprocess as sp
import sys, unicodedata, wave
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.video-tools'))
import cv2
cv2.setNumThreads(3)
ff=str(next((root/'.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')))
desktop=Path.home()/'Desktop'
src=desktop/'VID_20261222_175312_966.mp4'
logo=desktop/'LOGO/-6324809056795943168_51608781844767.png'
out=root/'Dr-Kord-Story-FA-V5.mp4'
work=root/'work'
wav=work/'story-keys-v2.wav'
lines=['یک روز کاری','در کلینیک دندانپزشکی دکتر کُرد']
fontpath=Path('C:/Windows/Fonts/BYekan.ttf')
font=TTFont(fontpath)
glyphs=font.getGlyphSet()
hf=hb.Font(hb.Face(fontpath.read_bytes()))
scale=5
W,H,N=720,1280,251
fps=30
S=48000

def ease(t):
    a=np.clip(t,0.,1.)
    return a*a*(3-2*a)

class Outline(BasePen):
    def __init__(self):
        super().__init__(glyphs)
        self.shapes=[]
    def _moveTo(self,p):
        self.path=[np.array(p,dtype=float)]
    def _lineTo(self,p):
        self.path.append(np.array(p,dtype=float))
    def _qCurveToOne(self,p,q):
        a=self.path[-1]
        t=np.linspace(.125,1.,8)[:,None]
        self.path.extend((1-t)**2*a+2*t*(1-t)*p+t*t*q)
    def _curveToOne(self,p,q,r):
        a=self.path[-1]
        t=np.linspace(.1,1.,10)[:,None]
        self.path.extend((1-t)**3*a+3*t*(1-t)**2*p+3*t*t*(1-t)*q+t**3*r)
    def _closePath(self):
        if len(self.path)>2:self.shapes.append(np.array(self.path))
    _endPath=_closePath

def shaped(txt,px):
    if not txt:return [],0
    buf=hb.Buffer()
    buf.add_str(txt)
    buf.direction='rtl'
    buf.language='fa'
    buf.script='arab'
    hb.shape(hf,buf)
    g=px/hf.face.upem
    seq=[]
    x=0
    for obj,pos in zip(buf.glyph_infos,buf.glyph_positions):
        assert obj.codepoint,txt
        name=font.getGlyphName(obj.codepoint)
        pen=Outline()
        glyphs[name].draw(pen)
        seq.append([(pts+[x+pos.x_offset,pos.y_offset])*[g,-g] for pts in pen.shapes])
        x+=pos.x_advance
    return seq,x*g

def units(txt):
    result=[]
    for ch in txt:
        if unicodedata.combining(ch):result[-1]+=ch
        else:result.append(ch)
    return result

def type_schedule():
    rng=np.random.default_rng(814)
    events=[]
    for line,(start,stop) in enumerate([(12,62),(77,184)]):
        seq=units(lines[line])
        intervals=np.array([rng.uniform(.83,1.18)+(.42 if ch==' ' else 0) for ch in seq[1:]])
        ticks=np.rint(np.r_[0,np.cumsum(intervals)]*(stop-start)/intervals.sum()).astype(int)+start
        for i,(frame,char) in enumerate(zip(ticks,seq)):
            events.append((int(frame),line,i+1,char))
    return events
events=type_schedule()

def text_layer(idx,n):
    # Each new grapheme reshapes the whole word for medial and final forms.
    txt=lines[idx]
    px=[64,40][idx]
    baseline=[92,164][idx]
    right=W-12
    shape,run=shaped(''.join(units(txt)[:n]),px)
    edge=max((c[:,0].max() for glyph in shape for c in glyph),default=run)
    x0=right-edge
    mask=np.zeros((220*scale,W*scale),np.uint8)
    for contours in shape:
        if not contours:continue
        paths=[np.rint((c+[x0,baseline])*scale).astype('int32') for c in contours]
        cv2.fillPoly(mask,paths,255)
    a=cv2.resize(mask,(W,220),interpolation=cv2.INTER_AREA)
    if n==len(units(txt)):
        y,x=np.nonzero(a)
        print('line',idx,'bounds',x.min(),x.max(),y.min(),y.max(),flush=True)
        assert x.min()>44 and W-14<=x.max()<=W-12
        assert y.min()>(0 if idx==0 else 109) and y.max()<(116 if idx==0 else 210)
    return a,int(x0-8),baseline,px

def sound():
    # A sequence of key-down, hammer, and softer return impacts.
    rng=np.random.default_rng(2219)
    out=np.zeros((N*S//fps,2))
    def impact(when,amp,wood,air,mode,decay,pan):
        count=int(.155*S)
        t=np.arange(count)/S
        hit=np.zeros(count)
        for f,level,damp in mode:
            hit+=level*np.sin(2*np.pi*f*wood*t+rng.uniform(-.25,.25))*np.exp(-t/(damp*decay))
        hiss=rng.standard_normal(count)
        hiss=np.convolve(hiss,[.1,.24,.3,.24,.1],mode='same')
        hiss-=np.convolve(hiss,np.ones(42)/42,mode='same')
        hit+=air*hiss*(1.55*np.exp(-t/.0027)+.30*np.exp(-t/.013))
        hit*=np.minimum(1,t/.00023)
        pos=int(when*S)
        out[pos:pos+count]+=amp*hit[:,None]*np.array([1-pan,1+pan])
    body=[(154,.49,.024),(258,.41,.014),(425,.26,.012),(826,.14,.012),(1470,.11,.008)]
    strike=[(234,.39,.011),(493,.33,.013),(915,.27,.006),(1330,.20,.009),(1671,.105,.017),(2638,.11,.014),(3523,.075,.011),(5130,.044,.014)]
    release=[(342,.23,.012),(630,.14,.009),(1223,.28,.009),(1975,.16,.008),(2926,.085,.014)]
    for j,(f,l,n,ch) in enumerate(events):
        t=f/fps
        w=rng.uniform(.936,1.064)
        a=rng.uniform(.81,1.06)
        pan=.05-.095*n/len(units(lines[l]))
        if ch==' ':
            impact(t,.71,.88,.62,body,1,pan)
            impact(t+.028,.24,.82,.59,release,1,pan)
        else:
            impact(t-.013,.35*a,w,.84,body,.8,pan)
            impact(t,1.03*a,w,1.5,strike,1,pan)
            impact(t+rng.uniform(.007,.012),.36*a,1.05*w,.75,body,.88,pan)
            impact(t+rng.uniform(.041,.064),.48*a,.96*w,1.2,release,.95,pan)
    # Subdued lever return between lines and a short mechanical finish.
    for ix,when in enumerate([2.24,2.273,2.301,2.326,2.348,2.368,2.389]):
        impact(when,.135,.84+.033*ix,.96,release,.5,0)
    impact(2.412,.69,.88,1.05,body,1,0)
    impact(2.438,.39,.92,.72,release,1,0)
    impact(6.243,.42,.90,.64,body,1.2,0)
    # Small room reflections give the strikes depth without a long echo.
    dry=out.copy()
    for dt,a in [(.008,.11),(.017,.075),(.027,.051),(.039,.039),(.051,.022)]:
        delay=int(dt*S)
        out[delay:]+=a*dry[:-delay,::-1]
    out=np.tanh(out*.68)
    out*=.59*10**(3.6/20)/np.max(np.abs(out))
    # Round off only the tips of the loudest strikes for AAC headroom.
    peak=np.abs(out)
    out=np.sign(out)*np.where(peak<.71,peak,.71+.085*np.tanh((peak-.71)/.085))
    with wave.open(str(wav),'wb') as w:
        w.setparams((2,2,S,0,'NONE','NONE'))
        w.writeframes((out*32767).astype('<i2').tobytes())

def render():
    mark=cv2.imread(str(logo),cv2.IMREAD_UNCHANGED)
    shape=cv2.copyMakeBorder(mark[:,:,3],13,13,13,13,cv2.BORDER_CONSTANT,value=0)
    outer=cv2.dilate(shape,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    alpha=cv2.resize(shape,(154,49),interpolation=cv2.INTER_AREA).astype('f')[:,:,None]/255
    edge=cv2.resize(outer,(154,49),interpolation=cv2.INTER_AREA).astype('f')[:,:,None]/255
    assert 0<alpha.mean()<.5
    cache={(i,n):text_layer(i,n) for i in [0,1] for n in range(len(units(lines[i]))+1)}
    x=np.arange(256)
    y=np.interp(x,[0,9,24,52,98,145,185,217,240,255],[2,9,25,57,108,154,184,205,219,229])
    lut=np.rint(np.stack([y+np.interp(x,[0,60,182,255],[0,2,4,0]),y+np.interp(x,[0,145,255],[0,1,0]),y],1)).astype(np.uint8).reshape(-1,1,3)
    # Restrict the soft readability gradient to the title area.
    rows=np.arange(650,1280)[:,None,None].astype('f')
    shading=(.47*ease((rows-650)/248)*(1-.68*ease((rows-1000)/265)))
    args=[ff,'-v','error','-i',str(src),'-an','-vf','scale=in_color_matrix=bt709:out_range=full,format=bgr24','-fps_mode','passthrough','-f','rawvideo','-']
    cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(root/'Dr-Kord-Story-FA-V2.mp4'),
         '-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-preset','fast','-crf','15','-maxrate','14M','-bufsize','24M',
         '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    with sp.Popen(args,stdout=sp.PIPE) as dec,sp.Popen(cmd,stdin=sp.PIPE) as enc:
        state=[0,0]
        table={e[0]:e[1:] for e in events}
        title=None
        for f in range(N):
            im=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
            im=cv2.LUT(im,lut)
            r=im[:49,:154]
            r[:]=np.rint(r*(1-edge)+255*(edge-alpha)+np.array([166,148,97])*alpha)
            strength=ease((f-1)/14)
            im[650:]=im[650:]*(1-shading*strength)
            if f in table:
                l,n,ch=table[f]
                state[l]=n
            active=int(f>=71)
            caret=(6<=f<=64 or 71<=f<=185 or 198<=f<207)
            key=(*state,active,caret)
            if key!=title:
                title=key
                a,b=(cache[(i,state[i])] for i in (0,1))
                mask=cv2.max(a[0],b[0])
                if caret:
                    _,cx,base,px=[a,b][active]
                    cv2.rectangle(mask,(cx-1,base-int(.71*px)),(cx+1,base+int(.11*px)),225,-1)
                shadow=cv2.GaussianBlur(mask,(0,0),3.7).astype('f')[:,:,None]/255
                shadow=np.roll(shadow,3,axis=0)
                ink=mask.astype('f')[:,:,None]/255
                bg=(1-ink)*(1-shadow*.89)
                fg=ink*np.array([244,251,255],dtype='f')
            region=im[805:1025]
            region[:]=np.rint(region*bg+fg)
            enc.stdin.write(im.tobytes())
        assert not dec.stdout.read(1)
        enc.stdin.close()
        assert enc.wait()==0 and dec.wait()==0
    print(out,out.stat().st_size)
if __name__=='__main__':
    render()
