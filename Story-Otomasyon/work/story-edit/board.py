from design import *
names3=['Estedad-580','Graphik Arabic Medium.otf','BLotusBd.ttf']
if __name__=='__main__':
    v=cv2.VideoCapture(str(root/names[0]));v.set(1,2700);ok,im=v.read();v.release()
    shade(im)
    card=Image.new('RGB',(720,3*288),'#121818')
    draw=ImageDraw.Draw(card)
    for j,f in enumerate(names3):
        font(f)
        section=im[782:1042].copy()
        ink(section,title())
        card.paste(Image.fromarray(section[24:260,:,::-1]),(0,288*j+52))
        draw.text((22,288*j+8),'ABC'[j],font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23),fill='#A7DADC')
        draw.text((63,288*j+8),['Estedad  ·  580','Graphik Arabic  ·  Medium','B Lotus  ·  Bold'][j],font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',22),fill='#F5F8F9')
    card.save(out/'Fontlar.png')
