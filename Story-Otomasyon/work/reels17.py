from v5 import v2, natural, root, np, cv2, sp, ff
from reel import shots,correction

# Edit on the source clock and finish at the first cut's 24 fps cadence.
v2.edits=[
    (109,0,105,101,1.055,.482,.515),
    (12,95,170,44,1.058,.494,.49),
    (24,160,229,28,1.128,.51,.51),
    (208,254,355,41,1.145,.50,.50),
    (49,345,426,12,1.122,.523,.47),
    (36,416,525,58,1.0,.5,.5)]

def display_pos(im):
    a=cv2.cvtColor(cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    m=cv2.morphologyEx((a>88).astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    stats=cv2.connectedComponentsWithStats(m)[2]
    return next(((x+w/2,y+h/2) for x,y,w,h,t in stats[1:] if 55<w<136 and 96<h<161 and 230<y<355 and t>2700),None)

def opening():
    frames=np.arange(105)
    xy=[display_pos(im) for im,_ in natural(0)]
    ok=[j for j,x in enumerate(xy) if x is not None]
    print('display detections',len(ok),flush=True)
    assert len(ok)>82
    track=np.array([np.interp(frames,ok,[xy[j][i] for j in ok]) for i in [0,1]])
    track=cv2.GaussianBlur(track.astype('f'),(7,1),1.25)*3
    print('display movement',track[:,0],track[:,-1],flush=True)
    yy,xx=np.mgrid[-315:315,-245:245].astype('f')
    d=np.maximum(abs(xx-yy*.06)/151,abs(yy)/214)
    a=np.clip((1.37-d)/.55,0,1)
    mask=a*a*(3-2*a)
    # Exposure rolloff follows the screen; no generated detail or edge filters.
    vals=np.arange(256)
    display=np.interp(vals,[0,20,45,95,145,185,215,240,255],[0,19,43,91,145,184,207,226,240])
    outside=vals
    lut=outside.astype('uint8')
    delta=(display-outside).astype('f')
    for t,(im,_) in enumerate(natural(0)):
        x,y=np.rint(track[:,t]).astype(int)
        sub=im[y-315:y+315,x-245:x+245]
        gray=cv2.cvtColor(sub,cv2.COLOR_BGR2GRAY)
        large=cv2.GaussianBlur(cv2.resize(gray,(98,126),interpolation=cv2.INTER_AREA),(0,0),4.8)
        broad=gray.astype('f')-cv2.resize(large,(490,630),interpolation=cv2.INTER_CUBIC)
        diff=mask*(delta[gray]+np.clip(.10*broad,-7,7))
        out=cv2.LUT(im,lut)
        region=out[y-315:y+315,x-245:x+245]
        region[:]=np.clip(region+diff[:,:,None],0,255).astype('uint8')
        yield out,None

def nurse():
    # Keep the first edit's frames and framing. Extend the lead-in to fill the
    # old end-card time, so that the last smile stays live until the last frame.
    lut=v2.make_lut(36)
    for i,seq,z0,z1,cx,cy,_ in shots[-2:]:
        first=int(seq[0])
        a=62 if first==92 else first
        offsets=correction(i,seq)
        for j,im in enumerate(v2.source(i,a,int(seq[-1])+1),a):
            u=max(0,(j-first)/(len(seq)-1))
            z=z0+(z1-z0)*u*u*(3-2*u)
            dx,dy=offsets[max(j-first,0)]
            left=np.clip(cx*1080-540/z+dx,0,1080-1080/z)
            top=np.clip(cy*1920-960/z+dy,0,1920-1920/z)
            mat=np.array([[z,0,-left*z],[0,z,-top*z]])
            frame=cv2.warpAffine(im,mat,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            yield v2.color(frame,i,lut)

def shot(k):
    if k==0:
        yield from opening()
    elif k==5:
        for im in nurse():
            yield im,None
    else:
        yield from natural(k)

v2.shot=shot
ref=root/'Dr-Kord-Reels-Muzikli.mp4'
target=root/'Dr-Kord-17.5-Final.mp4'
cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-',
     '-i',str(ref),'-map','0:v','-map','1:a','-c:a','copy',
     '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,hqdn3d=0.95:1.35:1.45:1.85,unsharp=5:5:0.13:3:3:0',
     '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
     '-c:v','libx264','-preset','fast','-crf','15','-maxrate','28M','-bufsize','56M','-movflags','+faststart',str(target)]
if __name__=='__main__':
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        count=0
        for j,im,_ in v2.timeline():
            if j<416 and j!=(count*5+2)//4:
                continue
            enc.stdin.write(im.tobytes())
            count+=1
            if count==420:
                break
        enc.stdin.close()
        assert enc.wait()==0 and count==420
