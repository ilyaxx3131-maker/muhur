from masks import *
files=sorted(dst.glob('*.mp4'));assert len(files)==5
for p,n in zip(files,[246,148,144,62,241]):
    v=cv.VideoCapture(str(p));assert (v.get(3),v.get(4),v.get(5),v.get(7))==(720,1280,30,n);v.release()
    sp.run([ff,'-v','error','-xerror','-i',str(p),'-map','0:v','-map','0:a','-f','null','-'],check=True)
with zipfile.ZipFile('Dr-Kord-Maskeli.zip','w') as z:
    for p in files:z.write(p,p.name)
with zipfile.ZipFile('Dr-Kord-Maskeli.zip') as z:assert z.testzip() is None
listing=wd/'preview-list.txt';listing.write_text(''.join("file '"+p.resolve().as_posix()+"'\n" for p in files))
sp.run([ff,'-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart','Dr-Kord-Maskeli-Onizleme.mp4'],check=True)
print('5 + preview OK')
