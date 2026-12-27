"""Ariya Renk Stüdyosu. Localhost only, with an isolated media directory."""
from pathlib import Path
import seri
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, mimetypes, os, re, secrets, shutil, subprocess as sp, sys, threading
import time, urllib.request, urllib.parse, webbrowser

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
FF = str(next((ROOT/'.video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'), 'ffmpeg'))
OUT = ROOT/'Renk-Ciktilari'
CACHE = BASE/'runtime'
SETTINGS = CACHE/'looks.json'
DEMO = Path.home()/'Desktop/VID_20261222_175312_966.mp4'
PORT = 8731
HOST = f'127.0.0.1:{PORT}'
URL = 'http://'+HOST
TOKEN = secrets.token_hex(24)
HIDE = getattr(sp,'CREATE_NO_WINDOW',0)
FILES, JOBS = {}, {}
SERIES=[]
LOCK = threading.Lock()
last_seen = time.monotonic()
FFBASE = [FF,'-nostdin','-hide_banner','-protocol_whitelist','file,pipe','-f','mov']

def register(path,name):
    log = sp.run(FFBASE+['-i',str(path)],capture_output=True,creationflags=HIDE,timeout=25).stderr.decode('utf8','replace')
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)',log)
    m = re.search(r'Video: (\w+).*? (\d{2,5})x(\d{2,5})',log)
    if not d or not m:
        raise ValueError('Video açılamadı. MP4 veya MOV seç.')
    fps = re.search(r'([\d.]+) fps',log)
    key = secrets.token_hex(10)
    data = dict(id=key,name=name,duration=int(d[1])*3600+int(d[2])*60+float(d[3]),
                fps=float(fps[1]) if fps else 30, codec=m[1], audio='Audio: ' in log)
    FILES[key] = (path,data)
    return data

def pump(src,dst,size):
    while size>0:
        part = src.read(min(size,1024*1024))
        if not part: raise ConnectionError
        dst.write(part)
        size -= len(part)

def make_cube(data,path):
    if len(data)!=33**3*3: raise ValueError('Renk tablosu eksik.')
    values = ['%.7f'%(i/255) for i in range(256)]
    with path.open('w',encoding='ascii') as f:
        f.write('TITLE "Ariya Renk Studyosu"\nLUT_3D_SIZE 33\n')
        f.writelines(f'{values[r]} {values[g]} {values[b]}\n' for r,g,b in zip(*[iter(data)]*3))

def render(job,key,table,mode):
    state = JOBS[job]
    source,meta = FILES[key]
    lut = CACHE/(job+'.cube')
    tmp = CACHE/(job+'.mp4')
    try:
        if mode=='batch' or (mode=='mp4' and meta.get('series')):
            make_cube(table,lut)
            items=seri.sources if mode=='batch' else [source]
            folder=OUT/('Muhur-'+time.strftime('%Y%m%d-%H%M%S')+'-'+job[:4])
            for idx,file in enumerate(items):
                seconds=next(s['duration'] for s in SERIES if s['name']==file.name)
                def step(frame):
                    state['pct']=min(99,round(100*(idx+min(1,frame/(30*seconds)))/len(items)))
                dest=seri.composite(file,folder,lut,step)
            state.update(pct=100,name=folder.name+(' · 5 MP4' if mode=='batch' else ' / '+dest.name),done=True)
            return
        args = FFBASE + ['-loglevel','error','-i',str(source)]
        if mode=='proxy':
            dest = CACHE/(key+'-preview.mp4')
            args += ['-vf','scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2','-preset','veryfast','-crf','18']
        else:
            OUT.mkdir(exist_ok=True)
            stem = re.sub(r'[^\w .()-]', '_', Path(meta['name']).stem)[:70].strip(' .') or 'Klip'
            dest = OUT/(stem+' - Renk '+time.strftime('%Y%m%d-%H%M%S')+'-'+job[:4]+'.'+mode)
            make_cube(table,lut)
            if mode=='cube':
                lut.rename(dest)
            else:
                vf = ('scale=in_color_matrix=auto:out_range=full,format=gbrp16le,'
                      f'lut3d=file={lut.name}:interp=trilinear,'
                      'pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p')
                args += ['-vf',vf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                         '-preset','veryfast','-crf','16']
        if mode!='cube':
            args += ['-map','0:v:0','-map','0:a:0?','-map_metadata','-1','-map_chapters','-1',
                     '-c:v','libx264','-threads','6','-pix_fmt','yuv420p','-fps_mode','passthrough',
                     '-c:a','aac','-b:a','192k','-movflags','+faststart','-progress','pipe:1',tmp.name]
            with sp.Popen(args,cwd=CACHE,stdout=sp.PIPE,stderr=sp.STDOUT,creationflags=HIDE) as proc:
                for line in proc.stdout:
                    if line.startswith(b'out_time_us=') and line[12:].strip().isdigit():
                        state['pct'] = min(99,round(int(line[12:])/10000/max(.01,meta['duration'])))
            if proc.returncode: raise ValueError('Dönüştürme tamamlanamadı. Dosyayı ve boş alanı kontrol et.')
            tmp.replace(dest)
        state.update(pct=100,name=dest.name,done=True)
    except Exception as e:
        state.update(error=str(e),done=True)
    finally:
        lut.unlink(missing_ok=True)
        tmp.unlink(missing_ok=True)

class API(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def reply(self,obj,code=200,mime='application/json'):
        if not isinstance(obj,bytes): obj=json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(obj)))
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(obj)
    def video(self,path):
        size=path.stat().st_size
        r=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        a,b = (int(r[1]),min(size-1,int(r[2] or size-1))) if r else (0,size-1)
        if a>b: return self.send_error(416)
        self.send_response(206 if r else 200)
        if r: self.send_header('Content-Range',f'bytes {a}-{b}/{size}')
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Type','video/webm' if path.suffix=='.webm' else 'video/mp4')
        self.send_header('Content-Length',str(b-a+1))
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.end_headers()
        with path.open('rb') as f:
            f.seek(a)
            pump(f,self.wfile,b-a+1)
    def do_GET(self):
        global last_seen
        if self.headers.get('Host')!=HOST: return self.send_error(403)
        last_seen=time.monotonic()
        path=self.path.split('?')[0].strip('/') or 'index.html'
        try:
            if path in ('index.html','studio.css','studio.js','color.js','lumetri.json'):
                data=(BASE/path).read_bytes().replace(b'__TOKEN__',TOKEN.encode())
                return self.reply(data,mime=mimetypes.guess_type(path)[0] if not path.endswith('.js') else 'text/javascript')
            if path=='ping': return self.reply({'app':'ariya-color-v1'})
            if path=='init':
                settings = json.loads(SETTINGS.read_text('utf8')) if SETTINGS.exists() else {}
                return self.reply(dict(settings=settings,demo=demo,series=SERIES))
            op,_,key=path.partition('/')
            if op=='job': return self.reply(JOBS[key])
            if op=='source': return self.video(FILES[key][0])
            if op=='graphics' and FILES[key][1].get('series'): return self.video(FILES[key][0].with_suffix('.webm'))
            if op=='proxy' and key in FILES: return self.video(CACHE/(key+'-preview.mp4'))
            if op=='strip':
                source,info=FILES[key]
                strip=CACHE/(key+'.jpg')
                if not strip.exists():
                    vf=f'fps={16/info["duration"]}:round=up,scale=80:72:force_original_aspect_ratio=increase,crop=80:72,tile=16x1'
                    sp.run(FFBASE+['-loglevel','error','-i',str(source),'-an','-vf',vf,'-frames:v','1','-q:v','3','-y',str(strip)],creationflags=HIDE,timeout=100)
                return self.reply(strip.read_bytes(),mime='image/jpeg')
            self.send_error(404)
        except (BrokenPipeError,ConnectionError): pass
        except Exception: self.send_error(404)
    def do_POST(self):
        global last_seen
        if self.headers.get('Host')!=HOST or self.headers.get('X-Studio')!=TOKEN or self.headers.get('Origin')!=URL:
            return self.send_error(403)
        last_seen=time.monotonic()
        try:
            op,_,key=self.path.strip('/').partition('/')
            n=int(self.headers.get('Content-Length',0))
            if op=='import':
                name=urllib.parse.unquote(self.headers['X-Name'])[:180]
                if Path(name).suffix.lower() not in ['.mov','.mp4','.m4v']: raise ValueError('MP4 veya MOV seç.')
                if n>shutil.disk_usage(CACHE).free-100*1024**2: raise ValueError('Yeterli boş alan yok.')
                dst=CACHE/(secrets.token_hex(10)+'.mov')
                try:
                    with dst.open('wb') as f: pump(self.rfile,f,n)
                    result=register(dst,name)
                except Exception:
                    dst.unlink(missing_ok=True)
                    raise
                return self.reply(result)
            if n>200000: return self.send_error(413)
            data=self.rfile.read(n)
            if op=='settings':
                obj=json.loads(data)
                with LOCK:
                    tmp=SETTINGS.with_suffix('.tmp')
                    tmp.write_text(json.dumps(obj),encoding='utf8')
                    tmp.replace(SETTINGS)
            elif op=='folder':
                OUT.mkdir(exist_ok=True)
                os.startfile(OUT)
            elif op in ['mp4','cube','proxy','batch'] and key in FILES and (op!='batch' or FILES[key][1].get('series')):
                job=secrets.token_hex(10)
                JOBS[job]={'pct':0,'done':False}
                threading.Thread(target=render,args=(job,key,data,op),daemon=True).start()
                return self.reply({'job':job})
            else: return self.send_error(404)
            self.reply({'ok':True})
        except (BrokenPipeError,ConnectionError): pass
        except Exception as e: self.reply({'error':str(e)},400)

if __name__=='__main__':
    launch='--no-browser' not in sys.argv
    try:
        server=ThreadingHTTPServer(('127.0.0.1',PORT),API)
    except OSError:
        with urllib.request.urlopen(URL+'/ping',timeout=3) as check:
            if json.load(check).get('app')=='ariya-color-v1' and launch: webbrowser.open(URL)
        sys.exit()
    CACHE.mkdir(exist_ok=True)
    def clean():
        for file in CACHE.iterdir():
            if re.fullmatch(r'[a-f0-9]{20}(-preview)?\.(mov|jpg|cube|mp4)',file.name):
                try: file.unlink()
                except OSError: pass
    clean()
    if seri.available():
        for i,path in enumerate(seri.sources):
            item=register(path,path.name)
            item['series']=i+1
            SERIES.append(item)
    demo=SERIES[0] if SERIES else (register(DEMO,DEMO.name) if DEMO.exists() else None)
    server.timeout=10
    if launch: webbrowser.open(URL)
    while time.monotonic()-last_seen<1800 or any(not j['done'] for j in JOBS.copy().values()):
        server.handle_request()
    server.server_close()
    clean()
