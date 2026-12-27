import shutil, json
import reels17 as R
from reels17 import v2, root, np, cv2, ff, sp

folder=root/'Dr Kord Premiere'
clips=folder/'Planlar'
raw=folder/'Ham cekimler'
for d in (clips,raw,folder/'Ses',folder/'Referans'):
    d.mkdir(exist_ok=True,parents=True)
names=['01 Kamera','02 Kameraman','03 Hazirlik','04 Operasyon','05 Ekip','06 Hemsire','07 Gulumseme']
ranges=[(0,84),(76,136),(128,183),(203,284),(276,341),(333,398),(398,420)]
layers=[0,1,0,0,1,0,0]
def master(k):
    return clips/(names[k]+'.mov')
def footage(k):
    return raw/('20261217_13'+str(4600+v2.edits[min(k,5)][0])+'.mp4')
def alpha(k):
    if k not in (1,4):return []
    start,end=ranges[k]
    vals=[]
    for pos in list(range(9))+list(range(end-start-9,end-start)):
        t=((start+pos)*5+2)//4
        val=v2.ease((t-v2.edits[k][1]+1)/11)*v2.ease((v2.edits[k][2]-t)/11)
        if t>=v2.edits[k+1][1]:
            val=1-v2.ease((t-v2.edits[k+1][1]+1)/11)
        vals.append([pos,round(100*val,5)])
    return vals
def info():
    return [dict(name=names[k],file=master(k).name,start=a,end=b,layer=layers[k],keys=alpha(k),orig=footage(k).name) for k,(a,b) in enumerate(ranges)]
def pipe(k):
    return sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-an',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv422p,hqdn3d=0.95:1.35:1.45:1.85,unsharp=5:5:0.13:3:3:0,format=yuv422p10le',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','prores_ks','-profile:v','2','-threads','5',str(master(k))],stdin=sp.PIPE)
def render():
    for k in range(6):
        i,start,_,_,*_=v2.edits[k]
        shutil.copyfile(v2.path(i),footage(k))
        pick={((p*5+2)//4)-start for p in range(*ranges[k])} if k<5 else set(range(87))
        enc=pipe(k)
        count=0
        for j,(im,_) in enumerate(R.shot(k)):
            if j not in pick:continue
            if k==5 and j==65:
                enc.stdin.close()
                assert enc.wait()==0
                enc=pipe(6)
            enc.stdin.write(im.tobytes())
            count+=1
        enc.stdin.close()
        assert enc.wait()==0 and count==len(pick)
        print(names[k],count,flush=True)
if __name__=='__main__':
    shutil.copyfile(R.target,folder/'Referans'/'Final 17.5.mp4')
    sp.run([ff,'-v','error','-y','-i',str(R.target),'-vn','-af','atrim=end=17.5','-ar','48000','-c:a','pcm_s24le',str(folder/'Ses'/'Her Nerdeysen - 17.5.wav')],check=True)
    (root/'work/medialist.json').write_text(json.dumps(info(),indent=2))
    render()
