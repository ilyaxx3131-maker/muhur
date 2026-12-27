from design import *
import subprocess as sp,zipfile
def verify(folder):
    items=sorted(folder.glob('*.mp4'));assert len(items)==5
    imgs=[]; samples=[]
    for i,p in enumerate(items):
        v=cv2.VideoCapture(str(p));n=int(v.get(7));assert n==[251,157,148,74,251][i]
        assert v.get(3)==720 and v.get(4)==1280 and v.get(5)==30
        for f in [int(n*.83)]:
            v.set(1,f);_,im=v.read();imgs.append(cv2.resize(im,(172,306),interpolation=cv2.INTER_AREA))
            if i==0 or i==4:
                cv2.imwrite(str(here/('title%d.jpg'%i)),im[790:1060])
        v.release()
        sp.run([c.ff,'-v','error','-xerror','-i',str(p),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    cv2.imwrite(str(here/'all.jpg'),np.hstack(imgs))
    print(len(items),'OK')
if __name__=='__main__':verify(out)
