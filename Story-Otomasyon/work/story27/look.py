from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'work'),str(ROOT/'.video-tools')]
import clinic_story as c
from check import names,root
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import uharfbuzz as hb
base=Path(__file__).resolve().parent
dest=ROOT/'Dr-Kord-Story-27'
dest.mkdir(exist_ok=True)
styles=[('A','B Yekan','BYekan.ttf'),('B','B Nazanin Bold','BNaznnBd.ttf'),('C','B Koodak Bold','BKoodkBd.ttf')]
def select(index):
    path=Path('C:/Windows/Fonts')/styles[index][2]
    c.font=TTFont(path)
    c.glyphs=c.font.getGlyphSet()
    c.hf=hb.Font(hb.Face(path.read_bytes()))
    assert all(ord(l) in c.font.getBestCmap() for l in ''.join(c.lines))
def maskline(txt,px,y):
    seq,run=c.shaped(txt,px)
    right=max((p[:,0].max() for g in seq for p in g),default=0)
    x=698-right
    mask=np.zeros((260*4,720*4),np.uint8)
    for contours in seq:
        if contours:cv2.fillPoly(mask,[np.rint((p+[x,y])*4).astype('int32') for p in contours],255)
    return cv2.resize(mask,(720,260),interpolation=cv2.INTER_AREA),int(x-8)
def fontsizes():
    return [min(85,26600/c.shaped(c.lines[0],100)[1]),min(55,52500/c.shaped(c.lines[1],100)[1])]
def ink(region,mask):
    a=mask.astype('f')[:,:,None]/255
    shadow=cv2.GaussianBlur(mask,(0,0),3.7).astype('f')[:,:,None]/255
    region[:]=np.rint(region*(1-a)*(1-.9*np.roll(shadow,3,axis=0))+a*np.array([248,252,255]))
def shade(im,opacity=1):
    y=np.arange(1280)[:,None,None].astype('f')
    v=.49*c.ease((y-625)/254)*(1-.79*c.ease((y-997)/242))
    im[625:]=im[625:]*(1-v[625:]*opacity)
def lut(i):
    x=np.arange(256)
    y=np.interp(x,[0,9,24,52,98,145,185,217,240,255],[
        [2,9,26,60,114,162,195,217,231,241],
        [2,9,24,56,107,153,184,207,222,232],
        [2,9,25,58,108,155,185,209,224,234],
        [2,10,26,60,113,160,193,216,230,241],
        [2,10,28,63,117,166,200,220,232,241]][i])
    return np.rint(np.stack([y+np.interp(x,[0,60,182,255],[0,2,4,0]),y+np.interp(x,[0,145,255],[0,1,0]),y],1)).astype(np.uint8).reshape(-1,1,3)
def board():
    src=cv2.VideoCapture(str(root/names[0]));src.set(1,2700);ok,im=src.read();src.release()
    im=cv2.LUT(im,lut(0));shade(im)
    card=Image.new('RGB',(720,3*308),'#11242C')
    draw=ImageDraw.Draw(card)
    for j,(letter,name,_) in enumerate(styles):
        select(j);px=fontsizes();print(letter,px)
        a,b=[maskline(t,p,y)[0] for t,p,y in zip(c.lines,px,[109,188])]
        mask=cv2.max(a,b)
        assert np.where(mask)[1].min()>35
        section=im[782:1042].copy()
        ink(section,mask)
        card.paste(Image.fromarray(section[:,:,::-1]),(0,308*j+48))
        draw.text((23,308*j+7),letter,font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23),fill='#A7DADC')
        draw.text((65,308*j+7),name,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22),fill='#F5F8F9')
    card.save(dest/'Font-Secimi.png')
if __name__=='__main__':board()
