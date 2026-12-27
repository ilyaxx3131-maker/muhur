import sys,pathlib,os
from pathlib import Path
sys.path.insert(0,'.video-tools')
from fontTools.ttLib import TTFont
import cv2,numpy as np
root=Path.home()/'Desktop/telegram'
names=['video_2026-12-27_11-49-03.mp4','IMG_8242.mp4','VID_20261103_193253_666.mp4.mov','video_2026-12-27_11-44-26.mp4','video_2026-12-27_11-48-41.mp4']
def sheet(i,times,cols,size=112):
    v=cv2.VideoCapture(str(root/names[i])); fps=v.get(5);n=int(v.get(7));print(i,n,fps,flush=True)
    imgs=[]
    for t in times:
        v.set(1,min(n-2,round(fps*t)));ok,fr=v.read()
        if not ok:continue
        img=cv2.resize(fr,(size,round(size*16/9)),interpolation=cv2.INTER_AREA)
        cv2.rectangle(img,(0,0),(55,16),(0,0,0),-1)
        cv2.putText(img,f'{i} {t:.1f}',(1,12),0,.38,(255,255,255),1,cv2.LINE_AA)
        imgs.append(img)
    v.release()
    while len(imgs)%cols: imgs.append(imgs[-1]*0)
    return np.vstack([np.hstack(imgs[j:j+cols]) for j in range(0,len(imgs),cols)])
if __name__=='__main__':
    cv2.imwrite('work/story27/long.jpg',sheet(0,list(range(0,47,2))+[46.7], 9,120))
    cv2.imwrite('work/story27/short.jpg',np.vstack([sheet(i,np.linspace(0,t,8),8,128) for i,t in enumerate([5.64,2.38,4.12,14.24],1)]))
    fonts=[]
    dirs=[Path('C:/Windows/Fonts'),Path(os.environ['LOCALAPPDATA'])/'Microsoft/Windows/Fonts']
    for d in dirs:
        for f in d.glob('*'):
            if f.suffix.lower() not in ['.otf','.ttf','.ttc']: continue
            try:
                font=TTFont(f,lazy=True,fontNumber=0)
                if all(ord(c) in font.getBestCmap() for c in set('یک روز کاری در کلینیک دندانپزشکی دکتر کُرد')):
                    fonts.append([f.name,font['name'].getDebugName(4),str(f)])
                font.close()
            except Exception:pass
    import json
    Path('work/story27/fonts.json').write_text(json.dumps(fonts,ensure_ascii=False),encoding='utf-8')
    print(len(fonts),[f[0] for f in fonts][:170])
