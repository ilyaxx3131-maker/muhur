from look import *
import subprocess as sp,wave,math,sys
# source, in, frame count (30p), caption, suffix
cuts=[(0,38.30,251,None,'Bir-Is-Gunu'),(1,.17,157,'ثبت جزئیات','Ayrintilar'),
      (4,1.67,148,'در اتاق درمان','Tedavi-Odasi'),(2,0,74,'از نزدیک','Yakindan'),
      (3,0,124,'و روز ادامه دارد...','Gun-Devam-Ediyor')]
mark=cv2.imread(str(c.logo),cv2.IMREAD_UNCHANGED)
shape=cv2.copyMakeBorder(mark[:,:,3],13,13,13,13,cv2.BORDER_CONSTANT,value=0)
outer=cv2.dilate(shape,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
alpha=cv2.resize(shape,(154,49),interpolation=cv2.INTER_AREA).astype('f')[:,:,None]/255
edge=cv2.resize(outer,(154,49),interpolation=cv2.INTER_AREA).astype('f')[:,:,None]/255
blue=np.array([166,148,97],dtype='f')
def logo(im):
    r=im[:49,:154]
    r[:]=np.rint(r*(1-edge)+255*(edge-alpha)+blue*alpha)
def smoothdata(im,t):
    # Feathered tracking masks around the phone screen and paper only.
    keys=np.array([[0,56,211,137,224],[1.3,53,211,136,224],[2.5,46,211,130,220],[3,40,208,129,219],[3.55,32,204,128,214],[4.3,26,202,124,212],[5.7,22,199,119,210]])
    px,py,fx,fy=[np.interp(t,keys[:,0],col) for col in keys.T[1:]]
    roi=im[510:1090]
    m=np.zeros(roi.shape[:2],np.uint8)
    for (x,y),size,ang in [((px,py),(264,116),-29),((fx,fy),(302,303),14)]:
        pts=cv2.boxPoints(((x*3.6,y*3.6-510),size,ang))
        cv2.fillConvexPoly(m,np.int32(pts),255)
    blurred=cv2.GaussianBlur(cv2.resize(roi,(180,145),interpolation=cv2.INTER_AREA),(7,7),1.85)
    mat=cv2.GaussianBlur(cv2.resize(m,(180,145)),(11,11),2.25)
    a=cv2.resize(mat,(720,580)).astype('f')/255
    # Keep pen hand, warm skin and the surrounding chair in focus.
    diff=roi[:,:,2].astype('f')-roi[:,:,0]
    keep=c.ease((diff-30)/31)
    a=(a*(1-keep))[:,:,None]
    roi[:]=np.rint(roi*(1-a)+cv2.resize(blurred,(720,580),interpolation=cv2.INTER_CUBIC)*a)
def typing(j,text,n):
    if j==0:return c.events,ROOT/'work/story-keys-v2.wav'
    u=c.units(text)
    rng=np.random.default_rng(550+j)
    gaps=np.array([rng.uniform(.88,1.13)+(.32 if a==' ' else 0) for a in u[1:]])
    times=np.cumsum([0,*gaps]);times=np.rint(times*(min(n*.55,len(u)*3.32)/times[-1])+7).astype(int)
    events=[(int(f),0,k+1,t) for k,(t,f) in enumerate(zip(u,times))]
    # Use the same key samples and downstrokes as the first Story.
    with wave.open(str(ROOT/'work/story-keys-v2.wav'),'rb') as wavein:
        src=np.frombuffer(wavein.readframes(wavein.getnframes()),dtype='<i2').reshape(-1,2).astype('f')
    audio=np.zeros((n*1600,2),'f')
    hits=[(i,a) for i,a in enumerate(c.events[:-1]) if a[3]!=' ' and c.events[i+1][0]-a[0]>=4 and a[0]!=62]
    spaces=[(i,a) for i,a in enumerate(c.events[:-1]) if a[3]==' ']
    for f,_,k,ch in events:
        idx,a=(spaces[k%len(spaces)] if ch==' ' else hits[(j*4+k*3)%len(hits)])
        start=a[0]*1600-870; end=min(start+6780,c.events[idx+1][0]*1600-850)
        sample=src[start:end].copy()
        sample[:220]*=np.linspace(0,1,220)[:,None]
        sample[-1100:]*=np.linspace(1,0,1100)[:,None]
        off=f*1600-870;audio[off:off+len(sample)]+=sample*rng.uniform(.78,.93)
    wav=base/f'keys{j}.wav'
    with wave.open(str(wav),'wb') as w:
        w.setparams((2,2,48000,0,'NONE','NONE'))
        w.writeframes(np.clip(audio,-30500,30500).astype('<i2').tobytes())
    return events,wav
def layers(j,txt,events,n):
    texts=[txt] if j else c.lines
    sizes=[55] if j else fontsizes()
    bases=[188] if j else [109,188]
    masks={}
    for i,(line,px,y) in enumerate(zip(texts,sizes,bases)):
        u=c.units(line)
        for k in range(len(u)+1):
            m,xc=maskline(''.join(u[:k]),px,y)
            if k:assert np.where(m)[1].min()>38
            masks[i,k]=m,xc
    d={e[0]:e[1:] for e in events}
    ns=[0]*len(texts);oldkey=None
    for f in range(n):
        if f in d:
            i,k,_=d[f];ns[i]=k
        active=0 if j else int(f>=71)
        caret=(4<=f<=events[-1][0]+2) if j else (6<=f<=64 or 71<=f<=185 or 198<=f<207)
        key=(*ns,active,caret)
        if key!=oldkey:
            oldkey=key
            mask=np.maximum.reduce([masks[i,k][0] for i,k in enumerate(ns)])
            if caret:
                cx=masks[active,ns[active]][1];py=bases[active];px=sizes[active]
                cv2.rectangle(mask,(cx-1,py-int(.74*px)),(cx+1,py+int(.11*px)),232,-1)
            glow=cv2.GaussianBlur(mask,(0,0),3.7).astype('f')[:,:,None]/255
            ink=mask.astype('f')[:,:,None]/255
            bg=(1-ink)*(1-.9*np.roll(glow,3,axis=0))
            fg=ink*np.array([248,252,255],dtype='f')
        yield bg,fg
def draw_markers(im,j,f):
    # One longer line moves left with reading direction across the five posts.
    x=698;y=1020
    for k in range(5):
        d=32 if j==k else 8
        color=(210,209,155) if j==k else (247,250,247)
        weight=1 if j==k else .59
        roi=im[y-2:y+2,x-d:x]
        roi[:]=roi*(1-weight)+np.array(color)*weight
        x-=d+8
def render(j):
    i,start,n,txt,suffix=cuts[j]
    events,audio=typing(j,txt,n)
    out=dest/f'{j+1:02}-Dr-Kord-{suffix}.mp4'
    print(out.name,'start',flush=True)
    table=lut(i)
    ff=c.ff
    decargs=[ff,'-v','error','-ss',str(start),'-i',str(root/names[i]),'-map','0:v:0','-an','-vf','fps=30,scale=in_color_matrix=bt709:out_range=full,format=bgr24','-frames:v',str(n),'-f','rawvideo','-']
    cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','30','-i','-','-i',str(audio),
         '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','192k','-c:v','libx264','-preset','veryfast','-crf','15','-maxrate','12M','-bufsize','24M','-threads','5',
         '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    y=np.arange(1280)[:,None,None].astype('f')
    shadeval=.47*c.ease((y-(625 if not j else 750))/(254 if not j else 176))*(1-.83*c.ease((y-1002)/219))
    with sp.Popen(decargs,stdout=sp.PIPE) as dec,sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for f,(bg,fg) in enumerate(layers(j,txt,events,n)):
            raw=dec.stdout.read(720*1280*3)
            assert len(raw)==720*1280*3,(f,n)
            im=np.frombuffer(raw,np.uint8).reshape(1280,720,3)
            im=cv2.LUT(im,table)
            if j==1:smoothdata(im,start+f/30)
            logo(im)
            strength=.45+.55*c.ease(f/12)
            im[625:]=im[625:]*(1-shadeval[625:]*strength)
            region=im[782:1042]
            region[:]=np.rint(region*bg+fg)
            draw_markers(im,j,f)
            enc.stdin.write(im.tobytes())
        enc.stdin.close()
        assert enc.wait()==0 and dec.wait()==0
    print(out.name,'done',out.stat().st_size,flush=True)
if __name__=='__main__':
    select(0)
    for j in (map(int,sys.argv[1:]) if sys.argv[1:] else range(5)):render(j)
