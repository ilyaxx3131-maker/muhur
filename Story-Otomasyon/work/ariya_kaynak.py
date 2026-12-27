from pathlib import Path
import shutil,json,hashlib,gzip,re,zipfile,base64,os,sys,ast
r=Path.cwd()
p=r/'work/ariya-aktarim/Story-Otomasyon'
p.mkdir(parents=True,exist_ok=True)
def write(dest,b):
    f=p/dest;f.parent.mkdir(exist_ok=True,parents=True)
    if isinstance(b,str):b=b.encode('utf8')
    f.write_bytes(b)
def copy(file,dest=None):
    f=Path(file);write(dest or f.relative_to(r),f.read_bytes())
for name in ['ai/README.md','ai/setup.ps1','ai/run.ps1','ai/remotion/index.jsx','ai/remotion/package.json','ai/remotion/package-lock.json','work/medialist.json','work/cam58list.txt','work/smile_list.txt','work/smile_motion.txt','work/nov-grade.cube','Renk Studyosu.cmd']:
    copy(r/name)
for name in ['work/*.py','work/story27/*.py','work/skills/**/*.*']:
    for f in r.glob(name):
        if f.is_file() and f.suffix in ['.py','.yaml','.md']:copy(f)
for f in (r/'work/renk-yayin/Renk-Studyosu').rglob('*'):
    if f.is_file() and f.name!='.gitignore':
        copy(f,'renk-studyo/README.md' if f.name=='README.md' else f.relative_to(r/'work/renk-yayin/Renk-Studyosu'))
for skill in ['akilli-sahne-secimi','sinematik-renk','maskeleme','akilli-font-secimi','once-anlat-sonra-basla']:
    d=Path.home()/'.codex/skills'/skill
    for f in d.rglob('*'):
        if f.is_file() and f.suffix in ['.md','.yaml','.png','.json']:copy(f,Path('skills')/skill/f.relative_to(d))
copy(r/'Story-Otomasyon-Kaynak.zip','gecmis/Story-Otomasyon-Kaynak.zip')
copy(r/'work/renk-v1.bundle','gecmis/renk-v1.bundle')
with zipfile.ZipFile(p/'gecmis/Story-Otomasyon-Kaynak.zip') as z:
    assert not z.testzip() and len(z.namelist())==9
    check=[z.read(n) for n in z.namelist()]
data=gzip.decompress((r/'work/testprem.prproj').read_bytes()).decode('utf8')
data=data.replace(str(r)+'\\','..\\')
write('work/testprem.prproj',gzip.compress(data.encode(),mtime=0));check+=[data.encode()]
s=(r/'work/ppcheck.jsx').read_text('utf8')
write('work/ppcheck.jsx',re.sub("new File\\('[^']+'\\)","new File(File($.fileName).parent.fsName + '/pp-log.txt')",s))
write('.gitignore',(r/'.gitignore').read_text('utf8')+"""
*.mp4
*.mov
*.m4a
*.wav
*.mp3
*.prproj.bak
*.jpg
*.zip
*.log
.env*
/work/story27/*.png
/work/story27/fonts.json
/work/ariya-aktarim/
/Dr Kord Premiere/
/Dr-Kord-Story-27/
/work/renk-yayin/
""")
write('requirements.txt','numpy\nopencv-python\nPillow\nfonttools\nuharfbuzz\n')
for f in p.rglob('*'):
    if not f.is_file():continue
    if f.suffix=='.py':ast.parse(f.read_text('utf-8-sig'))
    if f.suffix in ['.py','.ps1','.jsx','.md','.html','.js','.json','.txt','.yaml','.cmd']:check.append(f.read_bytes())
for b in check:
    assert not re.search(rb'(?i)C:[/\\]Users[/\\]|github_pat_|ghp_[a-z0-9]{20,}|-----BEGIN .*PRIVATE KEY|AKIA[A-Z0-9]{16}|@gmail\.com|_authToken',b), 'review private field'
print('ok',sum(f.is_file() for f in p.rglob('*')))
