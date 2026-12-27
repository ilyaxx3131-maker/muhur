from build import *
import re
allframes=[]
for j,p in enumerate(sorted(dest.glob('*.mp4'))):
    v=cv2.VideoCapture(str(p));n=int(v.get(7));fps=v.get(5)
    assert (n,fps)==(cuts[j][2],30),(n,fps)
    frames=[]
    for f in [0,round(n*.36),round(n*.85),n-2]:
        v.set(1,f);ok,im=v.read();assert ok
        frames.append(cv2.resize(im,(144,256),interpolation=cv2.INTER_AREA))
        if f==round(n*.85):
            cv2.imwrite(str(base/f'caption{j}.png'),im[795:1046])
        if j==1 and f==round(n*.36):
            cv2.imwrite(str(base/'phone.jpg'),im[550:1030])
    allframes.append(frames);v.release()
    result=sp.run([c.ff,'-hide_banner','-i',str(p),'-af','volumedetect','-vn','-f','null','-'],capture_output=True,encoding='utf-8',errors='ignore').stderr
    print(p.name,n, re.search('Duration: (.*?),',result)[1],re.findall(r'(?:mean|max)_volume: ([^\r\n]+)',result))
cv2.imwrite(str(base/'inspect.jpg'),np.vstack([np.hstack(k) for k in zip(*allframes)]))
