from junction import *
import wave,zipfile
cv.setNumThreads(3)
dst=Path('Dr-Kord-Maskeli');dst.mkdir(exist_ok=True)
W,H=720,1280
y,x=np.mgrid[:H,:W].astype('f')*(252/W)
def s(z):
    z=np.clip(z,0.,1.);return z*z*(3-2*z)
def poly(pts):
    m=np.zeros((H,W),np.uint8)
    cv.fillPoly(m,[np.rint(np.array(pts)*(W/252)).astype('int32')],255,cv.LINE_AA)
    return cv.GaussianBlur(m,(0,0),2.6).astype('f')/255
def hand(k,t):
    # Pen, thumb and the underside of the hand on the form.
    q=s((k-4)/6.7)
    a=np.float32([[-4,318],[23,310],[56,297],[74,288],[89,283],[97,284],[98,293],[121,292],[121,296],[115,297],[120,300],[116,304],[117,309],[112,313],[114,317],[101,323],[80,331],[61,336],[40,339],[0,360]])
    b=np.float32([[-4,314],[24,300],[49,289],[66,280],[87,261],[97,262],[100,277],[120,282],[120,285],[106,283],[110,288],[107,295],[107,300],[105,304],[106,308],[98,314],[80,320],[55,324],[38,330],[0,351]])
    m=poly(a+(b-a)*q)
    paper=poly([[19,322],[108,195],[222,236],[194,351],[165,347],[108,332],[40,354]])
    d=np.sqrt(((x-89)*.99)**2+((y-303)*.83)**2)
    spread=s((319*s((t-.18)/.82)-d+3)/42)
    sheet=paper*s((t-.085)/.31)*s((185*t*2.7-d)/45)
    return np.maximum.reduce([m*s(t/.2),sheet,spread])
def lamp(k,t,a,b):
    # Follow the working light. Reveal the new shot first through white highlights.
    ca=np.array([86,273])+(np.array([107,297])-np.array([86,273]))*t
    l=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype('f')/255
    l=cv.GaussianBlur(l,(0,0),7)
    d=np.hypot((x-ca[0])*.94,(y-ca[1])*.82)
    return s((402*s(t)-d-74+85*l)/85)
def coat(k,t):
    # Edge of the woman's scarf and coat tracked against the bright wall.
    offset=np.interp(k,[0,4,8,12,16],[0,-3,-5,-9,-12])
    line=np.array([[0,15],[122,15],[136,24],[137,36],[141,45],[150,47],[163,46],[171,45],[180,52],[196,53],[207,62],[218,64],[222,68],[225,74],[234,77],[242,76],[248,69],[251,66],[264,70],[270,67],[275,65],[309,66],[342,68],[348,65],[362,33],[394,30],[400,46],[404,54],[410,51],[415,35],[418,10],[448,10]])
    contour=np.interp(y[:,0],line[:,0],line[:,1]).astype('f')[:,None]+offset
    # Hold the silhouette for a few frames, then let its edge open onto the room.
    contour=np.where((y<130)|(y>417),-6,contour)
    dist=x-contour
    person=poly([(-5,164),(8+offset,162),(9+offset,146),(21+offset,137)]+[(r+offset,h) for h,r in line[3:-1]]+[(-5,418)])
    behind=dist-340*s((t-.22)/.78)
    body=person*s(t/.215)
    reveal=s((-behind+1)/np.clip(2+95*s((t-.2)/.52),2,85))*s((t-.18)/.15)
    return np.maximum(body,reveal)
def mix(a,b,m):
    m=m[:,:,None]
    return np.rint(a*(1-m)+b*m).astype('uint8')
def make():
    # Normal-speed handles are shared at the joins, keeping the five edits separate.
    transitions={0:(14,9),2:(10,6),3:(16,10)}
    ns=[];aud=[];heads={};tails={};qa=[]
    for p in src:
        v=cv.VideoCapture(str(p));ns.append(int(v.get(7)));v.release()
        raw=sp.check_output([ff,'-v','error','-i',str(p),'-vn','-f','f32le','-ac','2','-ar','48000','-'])
        aud.append(np.frombuffer(raw,'<f4').reshape(-1,2)[:ns[-1]*1600].copy())
    for i,(n,cut) in transitions.items():
        a=get(src[i],range(ns[i]-n,ns[i]));b=get(src[i+1],range(n))
        frames=[]
        for k in range(n):
            t=k/(n-1)
            if i==0:alpha=hand(k,t)
            elif i==2:alpha=lamp(k,t,a[k],b[k])
            else:alpha=coat(k,t)
            if k==0:alpha[:]=0
            if k==n-1:alpha[:]=1
            r=mix(a[k],b[k],alpha)
            frames.append(r)
        tails[i]=frames[:cut];heads[i+1]=frames[cut:]
        qa.append(np.hstack([small(frames[k]) for k in [2,cut-2,cut,cut+1,n-2]]))
        blend=s(np.linspace(0,1,n*1600,dtype='f'))[:,None]
        joined=aud[i][-1600*n:]*(1-blend)+aud[i+1][:1600*n]*blend
        aud[i][-1600*n:]=joined;aud[i+1][:1600*n]=joined
    cv.imwrite(str(wd/'edits.jpg'),np.vstack(qa))
    for i,p in enumerate(src):
        start=transitions.get(i-1,(0,0))[1]
        duration,cut=transitions.get(i,(0,0))
        end=ns[i]-duration+cut
        wav=wd/f'join-{i}.wav'
        with wave.open(str(wav),'wb') as w:
            w.setparams((2,2,48000,0,'NONE','NONE'))
            w.writeframes((np.clip(aud[i][start*1600:end*1600],-1,1)*32767).astype('<i2').tobytes())
        video=sp.Popen([ff,'-v','error','-i',str(p),'-an','-vf','scale=in_color_matrix=bt709:out_range=full,format=bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
        enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-s','720x1280','-pix_fmt','bgr24','-r','30','-i','-','-i',str(wav),'-c:v','libx264','-preset','veryfast','-threads','5','-crf','13','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',str(dst/p.name)],stdin=sp.PIPE)
        for k in range(ns[i]):
            raw=video.stdout.read(H*W*3);assert len(raw)==H*W*3
            if k<start or k>=end:continue
            if k-start<len(heads.get(i,[])):raw=heads[i][k-start].tobytes()
            if k>=ns[i]-duration:raw=tails[i][k-(ns[i]-duration)].tobytes()
            enc.stdin.write(raw)
        enc.stdin.close();assert video.wait()==0 and enc.wait()==0
        print(p.name,end-start,flush=True)
if __name__=='__main__':make()
