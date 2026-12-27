from pathlib import Path
import sys,json,io
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'story27'))
from look import *
import build as old
from fontTools.varLib.instancer import instantiateVariableFont
out=ROOT/'Dr-Kord-Seri-02'
out.mkdir(exist_ok=True)
db=json.loads((here/'fonts.json').read_text('utf8'))
def font(name):
    if name.startswith('Estedad'):f=next(x for x in db if 'Estedad' in x[0])
    else:f=next(x for x in db if name==x[0])
    raw=Path(f[3]).read_bytes()
    ft=TTFont(io.BytesIO(raw))
    if 'fvar' in ft:
        ft=instantiateVariableFont(ft,{'wght':int(name.split('-')[-1])})
        buf=io.BytesIO();ft.save(buf);raw=buf.getvalue()
    c.font=ft;c.glyphs=ft.getGlyphSet();c.hf=hb.Font(hb.Face(raw))
def size(txt,w):
    return min(100,w*80/c.shaped(txt,80)[1])
def title():
    m=[]
    for i,t in enumerate(c.lines):
        px=size(t,[294,520][i])
        a,_=maskline(t,px,[110,189][i]);m.append(a)
    return cv2.max(*m)
if __name__=='__main__':
    items=['Graphik Arabic Medium.otf','Estedad-580','Cairo_MRT.ttf','BMitraBd.ttf','BRoyaBd.ttf','BLotusBd.ttf','BTraffic.ttf','IranNastaliq.ttf','DiodrumArabic.Bold.ttf','Kayrawan_MRT.ttf','mashintahrir.ttf','Moshfegh_MRT.ttf','Narrow Bold_MRT.ttf','Serif_MRT.ttf','Far_Cairo.ttf','BTrafcBd.ttf']
    tiles=[]
    for i,f in enumerate(items):
        try:
            font(f)
            a=cv2.resize(title(),(300,108),interpolation=cv2.INTER_AREA)
        except Exception as e:
            print(f,str(e)[:70]);a=np.zeros((108,300),np.uint8)
        cv2.putText(a,str(i),(6,20),0,.55,170,1,cv2.LINE_AA);tiles.append(a)
    cv2.imwrite(str(here/'sheet.png'),np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,16,4)]))
