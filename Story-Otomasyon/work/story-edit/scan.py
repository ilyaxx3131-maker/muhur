from pathlib import Path
import sys,os,logging,json
sys.path.insert(0,'work/story27')
from look import *
logging.disable(logging.WARNING)
target=set(ord(ch) for ch in ''.join(c.lines))
fonts=[]
for d in [Path('C:/Windows/Fonts'),Path(os.environ['LOCALAPPDATA'])/'Microsoft/Windows/Fonts']:
    for f in d.glob('*'):
        if f.suffix.lower() not in ['.ttf','.otf','.ttc']:continue
        try:
            t=TTFont(f,lazy=True,fontNumber=0)
            m=t.getBestCmap() or {}
            if target - {1615} <= m.keys():
                fonts.append([f.name,t['name'].getDebugName(4),1615 in m,str(f)])
            t.close()
        except Exception: pass
print(len(fonts),[t[0] for t in fonts if not t[2]][:24])
Path('work/story-edit/fonts.json').write_text(json.dumps(fonts,ensure_ascii=False),encoding='utf8')
