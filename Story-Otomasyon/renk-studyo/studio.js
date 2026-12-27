const $=id=>document.getElementById(id);
const video=$('source'), canvas=$('output'), stage=$('stage'), frame=$('frame'), art=$('ink');
let seriesState=null;
function syncArt(){
  if(art.hidden||art.readyState<1)return;
  if(Math.abs(art.currentTime-video.currentTime)>(video.paused?.016:.085))art.currentTime=video.currentTime;
  if(video.paused)art.pause();else if(art.paused)art.play().catch(()=>{});
}
art.onloadedmetadata=syncArt;
video.addEventListener('pause',syncArt);
const icons={
 plus:'M12 5v14M5 12h14',export:'M12 16V3m-5 5 5-5 5 5M4 13v7h16v-7',
 layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',bookmark:'M6 3h12v18l-6-4-6 4z',
 film:'M3 4h18v16H3zM7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4',
 split:'M3 5h18v14H3zM12 2v20M5 7v10M7 7v10M9 7v10',full:'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5',
 drag:'M8 7l-5 5 5 5M16 7l5 5-5 5',back:'M5 5v14M19 5 8 12l11 7z',forward:'M19 5v14M5 5l11 7-11 7z',
 play:'M7 4l13 8-13 8z',pause:'M7 5h3v14H7zM14 5h3v14h-3z',
 mute:'M3 9h4l5-4v14l-5-4H3zM16 10l5 5m0-5-5 5',sound:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q7 7 0 14',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3',sliders:'M3 6h4m4 0h10M3 18h10m4 0h4M3 12h8m4 0h6M7 4h4v4H7zM13 16h4v4h-4zM11 10h4v4h-4z',
 undo:'M9 5l-6 6 6 6M4 11h10q7 0 7 8',redo:'M15 5l6 6-6 6M20 11H10q-7 0-7 8',reset:'M4 4v6h6M4 10a8.2 8.2 0 1 1 0 5',
 del:'M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7'
};
function icon(name){return '<svg viewBox="0 0 24 24" fill="'+(['play','pause'].includes(name)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[name]+'"/></svg>'}
document.querySelectorAll('[data-i]').forEach(el=>el.innerHTML=icon(el.dataset.i));
$('mark').innerHTML=Array.from({length:6},(_,i)=>'<path transform="rotate('+60*i+' 21 21)" opacity="'+(1-i*.085)+'" d="M5 13Q12 1 26 3L17 17H3Z"/>').join('');
const draw=renderer(canvas), shot=document.createElement('canvas'), sample=document.createElement('canvas');
const ctx=sample.getContext('2d',{willReadFrequently:true});
sample.width=140;sample.height=96;shot.width=320;shot.height=204;
let profile,clip,settings={},looks=[],state={...defaults},lut,prev=[],next=[],split=.5,compare=false,ready=false,loading=false;
let messageTimer, lastHist=0,dirty=false,request=0, exportBusy=false;
// Keep unfinished work separate from named presets and the auto-apply preference.
const storageKey='muhur.draft.v1';
let draft={},savedAt=0,storageWarning=false;
try{draft=JSON.parse(localStorage.getItem(storageKey))||{}}catch{}
function remember(){
  if(!ready||!clip)return;
  const record={state,prev:prev.slice(-40),next:next.slice(-40),time:video.currentTime,compare,split,meta:clip};
  draft.current=record;
  if(clip.series)draft.series=record;
  try{
    localStorage.setItem(storageKey,JSON.stringify(draft));savedAt=Date.now();
  }catch{
    if(!storageWarning){storageWarning=true;toast('Tarayıcı otomatik kayda izin vermedi. Görünümü kaydet ile yedekle.')}
  }
}
window.addEventListener('pagehide',remember);
document.addEventListener('visibilitychange',()=>{if(document.hidden)remember()});
video.addEventListener('pause',remember);
video.addEventListener('seeked',remember);
video.addEventListener('timeupdate',()=>{if(Date.now()-savedAt>1500)remember()});
const same=(a,b)=>Object.keys(defaults).every(k=>a[k]===b[k]);
const el=(tag,style,text)=>{let o=document.createElement(tag);o.className=style||'';o.textContent=text||'';return o};
function toast(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(messageTimer);messageTimer=setTimeout(()=>$('toast').hidden=true,3500)}
async function api(url,data,extra={}){
  const res=await fetch('/'+url,data===undefined?{}:{method:'POST',headers:{'X-Studio':document.querySelector('meta[name=studio]').content,...extra},body:data});
  if(!res.ok)throw Error((await res.json().catch(()=>({}))).error||'İşlem tamamlanamadı.');
  return res.json();
}
async function persist(){
  try{await api('settings',JSON.stringify(settings));return true}
  catch(e){toast(e.message);return false}
}
function syncAuto(){
  $('auto').checked=!!settings.auto;
  $('autoText').textContent=settings.auto?'Yeni videolara seçtiğin ayarlar otomatik uygulanır.':'Yeni videolarda seçili ayarları kullan.';
}
$('auto').onchange=async()=>{
  settings.auto=$('auto').checked?{...state}:null;
  syncAuto();if(await persist())toast(settings.auto?'Sıradaki video için bu ayarlar kaydedildi.':'Otomatik uygulama kapandı.');
};
function historyStart(){
  if(!prev.length||!same(state,prev.at(-1)))prev.push({...state});
  if(prev.length>80)prev.shift();next=[];
}
function restore(from,to){
  if(!from.length)return;
  to.push({...state});state=from.pop();update();commit();
}
$('undo').onclick=()=>restore(prev,next);$('redo').onclick=()=>restore(next,prev);
$('reset').onclick=()=>choose(defaults);
function choose(s){if(same(state,s))return;historyStart();state={...s};update();commit()}
function commit(){if(settings.auto){settings.auto={...state};persist()}}
function showSaved(){
  const wrap=$('saved');wrap.replaceChildren();
  if(!settings.saved.length)wrap.textContent='Henüz kayıtlı görünüm yok.';
  for(const item of settings.saved){
    const row=el('div','savedrow'),button=el('button','lookname',item.name),del=el('button','icon');
    del.title='Görünümü sil';del.innerHTML=icon('del');button.title=item.name;
    del.onclick=async()=>{if(confirm('“'+item.name+'” silinsin mi?')){settings.saved=settings.saved.filter(x=>x!==item);await persist();showSaved()}};
    button.onclick=()=>choose(item.s);button.look=item.s;
    row.append(button,del);wrap.append(row);
  }
  active();
}
$('add').onclick=$('save').onclick=()=>{$('name').value='';$('saveDialog').showModal();$('name').focus()};
$('form').onsubmit=async e=>{
  e.preventDefault();const name=$('name').value.trim();if(!name)return;
  const old=settings.saved.find(x=>x.name===name);
  if(old&&!confirm('Bu isimde bir görünüm var. Güncellensin mi?'))return;
  if(old)old.s={...state};else settings.saved.push({name,s:{...state}});
  $('saveDialog').close();showSaved();if(await persist())toast('Görünüm kaydedildi.');
};
function active(){
  document.querySelectorAll('.look,.lookname').forEach(b=>b.classList.toggle('active',same(b.look,state)));
}
function presets(){
  const {input_lut,...base}=profile.basic_correction;
  looks=[['Orijinal',{}],['Ariya Sinematik',{...base,curve:'ariya'}],['Ferah Story',{curve:'story'}],
    ['Altın saat',{temperature:39,tint:6,highlights:-20,exposure:.15,contrast:13,blacks:-10,saturation:113}],
    ['Soğuk film',{temperature:-31,tint:-10,saturation:81,contrast:26,highlights:-40,blacks:29,shadows:-24}],
    ['Siyah beyaz',{saturation:0,contrast:45,blacks:-13,highlights:-22,shadows:12}]];
  for(const [name,settings] of looks){
    const b=el('button','look'),c=el('canvas');b.look={...defaults,...settings};c.width=shot.width;c.height=shot.height;
    b.append(c,el('span','',name));b.onclick=()=>choose(b.look);$('presets').append(b);
    if(name==='Ariya Sinematik')b.title='Premiere Pro Lumetri ayarlarının görsel yaklaşımı';
  }
}
function thumbs(){
  const w=shot.width,h=shot.height,ratio=Math.min(video.videoWidth/w,video.videoHeight/h);
  shot.getContext('2d').drawImage(video,(video.videoWidth-w*ratio)/2,(video.videoHeight-h*ratio)*.45,w*ratio,h*ratio,0,0,w,h);
  document.querySelectorAll('.look').forEach(b=>{
    const cc=b.querySelector('canvas').getContext('2d',{willReadFrequently:true});
    cc.drawImage(shot,0,0);cc.putImageData(paintPixels(cc.getImageData(0,0,w,h),tableFor(b.look,profile)),0,0);
  });
}
const controls=[];
function sliders(){
  const groups=[['',[['mix','Etki',0,100,1]]],['Işık',[
    ['exposure','Pozlama',-3,3,.05],['contrast','Kontrast'],['highlights','Parlak alan'],['shadows','Gölgeler'],['whites','Beyazlar'],['blacks','Siyahlar']]],
    ['Renk',[['temperature','Sıcaklık',-100,100,.1,'#659cff,#aaa,#ffc56e'],['tint','Ton',-100,100,.1,'#68d89f,#aaa,#ed85df'],['saturation','Doygunluk',0,200,.1,'#797979,#cba593,#ec8b64']]]];
  for(const [name,items] of groups){
    const g=el('div',name?'group':'');if(name)g.append(el('h3','',name));
    for(const [key,title,min=-100,max=100,step=.1,colors] of items){
      const row=el('div','slider'),label=el('label','',title),range=el('input'),value=el('input');
      range.type='range';value.type='number';range.id=key;label.htmlFor=key;
      for(const ctrl of [range,value]){Object.assign(ctrl,{min,max,step});ctrl.setAttribute('aria-label',title+(ctrl===value?' değeri':''))}
      let changing=false;
      range.oninput=()=>{if(!changing)historyStart();changing=true;state[key]=Number(range.value);update()};
      range.onchange=()=>{changing=false;commit()};
      value.onchange=()=>{historyStart();state[key]=value.value===''?defaults[key]:clamp(Number(value.value),min,max);update();commit()};
      value.onkeydown=e=>{if(e.key==='Enter')value.blur()};
      label.ondblclick=range.ondblclick=()=>choose({...state,[key]:defaults[key]});
      controls.push(()=>{
        const x=state[key];range.value=x;value.value=x;
        const pos=(x-min)/(max-min)*100,origin=key==='mix'?0:50,a=Math.min(origin,pos),b=Math.max(origin,pos);
        range.style.setProperty('--track',colors?'linear-gradient(90deg,'+colors+')':'linear-gradient(90deg,#42444e '+a+'%,var(--mint) '+a+'% '+b+'%,#42444e '+b+'%)');
        value.style.color=x!==defaults[key]?'var(--mint)':'';
      });
      row.append(label,range,value);g.append(row);
    }
    $('sliders').append(g);
  }
  $('curve').onchange=()=>choose({...state,curve:$('curve').value});
}
function update(){
  controls.forEach(f=>f());$('curve').value=state.curve;active();
  $('undo').disabled=!prev.length;$('redo').disabled=!next.length;
  $('note').textContent=state.curve==='ariya'?'Ariya eğrisi ve Lumetri ayarları görsel bir yaklaşımdır.':'Bir ayarı sıfırlamak için adına çift tıkla.';
  dirty=true;schedule();remember();
}
function histogram(){
  ctx.drawImage(video,0,0,sample.width,sample.height);
  const p=paintPixels(ctx.getImageData(0,0,sample.width,sample.height),lut).data;
  const hist=$('hist'),h=hist.getContext('2d'),bars=Array.from({length:3},()=>new Uint32Array(128));
  let max=1;
  for(let i=0;i<p.length;i+=4)for(let j=0;j<3;j++)max=Math.max(max,++bars[j][p[i+j]>>1]);
  h.clearRect(0,0,hist.width,hist.height);h.globalCompositeOperation='screen';
  bars.forEach((vals,j)=>{
    h.beginPath();h.moveTo(0,120);h.fillStyle=['#fa5755b0','#50e48da0','#478bffbb'][j];
    vals.forEach((v,i)=>h.lineTo(i*540/127,120-116*Math.sqrt(v/max)));
    h.lineTo(540,120);h.closePath();h.fill();
  });
}
function schedule(){if(!request)request=requestAnimationFrame(redraw)}
function redraw(t){
  request=0;
  if(dirty){lut=tableFor(state,profile);dirty=false}
  if(!ready||video.readyState<2)return;
  draw(video,lut,compare?split:0);timecode();syncArt();
  if(video.paused||t-lastHist>135){lastHist=t;histogram()}
  if(!video.paused)schedule();
}
function fit(){
  if(!ready)return;
  const scale=Math.min(stage.clientWidth/video.videoWidth,stage.clientHeight/video.videoHeight);
  frame.style.width=Math.floor(video.videoWidth*scale)+'px';frame.style.height=Math.floor(video.videoHeight*scale)+'px';
  schedule();
}
new ResizeObserver(fit).observe(stage);
function showComparison(enabled,position=split){
  compare=enabled;split=clamp(position,.02,.98);
  $('compare').setAttribute('aria-pressed',compare);
  $('split').style.left=split*100+'%';
  $('comparison').hidden=!compare;schedule();
}
$('compare').onclick=()=>{showComparison(!compare);remember()};
const overlay=$('comparison');
function divide(e){
  const rect=frame.getBoundingClientRect();split=clamp((e.clientX-rect.x)/rect.width,.02,.98);
  $('split').style.left=split*100+'%';schedule();
}
overlay.onpointerdown=e=>{overlay.setPointerCapture(e.pointerId);divide(e)};
overlay.onpointermove=e=>{if(overlay.hasPointerCapture(e.pointerId))divide(e)};
overlay.onlostpointercapture=remember;
// Browser Back consumes just the preview entry. Never navigate away on exit.
const fullFlag='muhurPreview';
const inPreview=()=>document.fullscreenElement===stage||stage.classList.contains('expanded');
const previewEntry=()=>history.state?.[fullFlag]===true;
function clearPreviewEntry(){
  if(!previewEntry())return;
  const clean={...history.state};delete clean[fullFlag];history.replaceState(clean,'',location.href);
}
clearPreviewEntry();
let hasPreviewEntry=false;
function previewChanged(){
  const open=inPreview();
  $('leaveFull').hidden=!open;
  if(open&&!hasPreviewEntry){
    remember();
    try{
      history.pushState({...history.state,[fullFlag]:true},'',location.href);
      hasPreviewEntry=true;
    }catch{}
    $('leaveFull').focus({preventScroll:true});
  }else if(!open){
    const goBack=hasPreviewEntry&&previewEntry();
    hasPreviewEntry=false;
    if(goBack)history.back();
    $('full').focus({preventScroll:true});
  }
  fit();
}
async function leavePreview(){
  remember();
  if(document.fullscreenElement===stage){
    try{await document.exitFullscreen()}catch{if(document.fullscreenElement===stage)return}
  }
  stage.classList.remove('expanded');previewChanged();
}
async function enterPreview(){
  if(inPreview())return;
  try{await stage.requestFullscreen({navigationUI:'hide'})}
  catch{stage.classList.add('expanded')}
  previewChanged();
}
document.addEventListener('fullscreenchange',previewChanged);
window.addEventListener('popstate',()=>{
  if(inPreview()){
    hasPreviewEntry=false;leavePreview();
  }else clearPreviewEntry();
});
window.addEventListener('keydown',e=>{
  if(inPreview()&&(e.key==='Escape'||e.key==='BrowserBack'||(e.altKey&&e.key==='ArrowLeft'))){
    e.preventDefault();e.stopPropagation();leavePreview();
  }
},true);
$('leaveFull').onclick=leavePreview;
$('full').onclick=()=>inPreview()?leavePreview():enterPreview();
frame.ondblclick=()=>{if(inPreview())leavePreview();else if(!compare)enterPreview()};
frame.onclick=()=>{if(!compare)$('play').click()};
function clock(sec){
  return [Math.floor(sec/60),Math.floor(sec%60)].map(n=>String(n).padStart(2,'0')).join(':')+'.'+String(Math.floor(sec*100)%100).padStart(2,'0');
}
function timecode(){
  $('now').textContent=clock(video.currentTime);
  $('seek').value=video.currentTime/video.duration||0;
  $('head').style.left=$('seek').value*100+'%';
}
$('play').onclick=()=>{if(ready)video.paused?video.play().catch(()=>{}):video.pause()};
$('mute').onclick=()=>{video.muted=!video.muted;$('mute').innerHTML=icon(video.muted?'mute':'sound')};
video.onplay=()=>{$('play').innerHTML=icon('pause');schedule()};
video.onpause=()=>{$('play').innerHTML=icon('play');schedule();if(ready&&!scrub)thumbs()};
video.onseeked=()=>{schedule();if(ready&&video.paused&&!scrub)thumbs()};
video.onloadeddata=schedule;video.oncanplay=schedule;
let scrub=false;
$('seek').oninput=e=>{if(ready){scrub=true;video.pause();video.currentTime=+e.target.value*video.duration;timecode()}};
$('seek').onchange=()=>{scrub=false;if(ready&&!video.seeking)thumbs()};
function step(dir){if(ready){video.pause();video.currentTime=clamp(video.currentTime+dir/clip.fps,0,video.duration)}}
$('back').onclick=()=>step(-1);$('forward').onclick=()=>step(1);
document.onkeydown=e=>{
  if(document.querySelector('dialog[open]')||e.target.matches('input,select,textarea'))return;
  const key=e.key.toLowerCase(),id=e.ctrlKey?({z:e.shiftKey?'redo':'undo',y:'redo',o:'open'})[key]:({' ':'play',arrowleft:'back',arrowright:'forward',k:'compare'})[key];
  if(id){e.preventDefault();$(id).click()}
};
async function job(type,bytes,cb){
  const {job}=await api(type+'/'+clip.id,bytes);
  for(;;){
    await new Promise(resolve=>setTimeout(resolve,350));
    const status=await api('job/'+job);
    if(status.error)throw Error(status.error);
    cb(status.pct);if(status.done)return status;
  }
}
function loadVideo(path){
  return new Promise((ok,fail)=>{
    video.onerror=()=>fail(Error('Video ön izlemesi açılamadı.'));
    video.onloadeddata=()=>{video.onerror=null;ok()};
    video.src=path;video.load();
  });
}
function busy(x){
  loading=!!x;$('loading').hidden=!x;$('loading').textContent=x||'';
  $('open').disabled=loading;$('export').disabled=loading||!ready;$('empty').hidden=loading||ready;
}
async function load(src,restore=null){
  if(loading||exportBusy)return;
  video.pause();remember();busy('Video açılıyor…');
  try{
    const meta=src instanceof File?await api('import',src,{'X-Name':encodeURIComponent(src.name)}):src;
    if(clip?.series)seriesState={...state};
    clip=meta;ready=false;frame.hidden=true;
    art.pause();art.hidden=!meta.series;
    if(meta.series)art.src='/graphics/'+meta.id;
    $('batch').hidden=!meta.series;
    document.querySelectorAll('#series button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i+1===meta.series)));
    let proxy=false;
    try{await loadVideo('/source/'+meta.id)}
    catch{
      proxy=true;
      await job('proxy','',p=>$('loading').textContent='Ön izleme hazırlanıyor · %'+p);
      await loadVideo('/proxy/'+meta.id);
    }
    // Wait for the decoder to deliver an actual frame before painting previews.
    await new Promise(resolve=>{
      video.addEventListener('seeked',resolve,{once:true});
      const start=restore?.time??Math.min(video.duration*.15,src instanceof File ? .001 : 1.15);
      video.currentTime=clamp(start,0,Math.max(0,video.duration-.001));
      setTimeout(resolve,1500);
    });
    const w=video.videoWidth,h=video.videoHeight,ratio=Math.min(1,1440/Math.max(w,h));
    if(!w||!h)throw Error('Görüntü okunamadı.');
    canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
    $('clip').textContent=meta.name;$('clip').title=meta.name;
    $('duration').textContent='/ '+clock(video.duration);
    $('meta').textContent=(proxy?'Ön izleme · ':'')+w+' × '+h+'  ·  '+Number(meta.fps.toFixed(2))+' fps';
    $('resolution').textContent='Kaynak boyutu ve kare hızı'+(meta.audio?' · Sesli':' · Sessiz');
    $('strip').style.backgroundImage='url(/strip/'+clip.id+')';
    $('mute').disabled=!meta.audio;
    const saved=restore||(meta.series?draft.series:null);
    ready=true;frame.hidden=false;prev=saved?.prev||[];next=saved?.next||[];
    state={...defaults,...(saved?.state||(meta.series?(seriesState||settings.auto||{}):(settings.auto||(src instanceof File?{}:{curve:'story'}))))};
    if(saved)showComparison(!!saved.compare,saved.split??.5);
    fit();thumbs();update();timecode();
  }catch(e){toast(e.message)}
  finally{busy('')}
}
$('empty').onclick=$('open').onclick=()=>$('file').click();
$('file').onchange=e=>{const f=e.target.files[0];if(f)load(f);e.target.value=''};
document.ondragover=e=>{e.preventDefault();document.body.classList.add('drop')};
document.ondragleave=e=>{if(!e.relatedTarget)document.body.classList.remove('drop')};
document.ondrop=e=>{e.preventDefault();document.body.classList.remove('drop');const f=e.dataTransfer.files[0];if(f&&!document.querySelector('dialog[open]'))load(f)};
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
$('export').onclick=()=>{
  video.pause();$('options').hidden=false;$('status').hidden=true;$('folder').hidden=true;
  $('exportDialog').showModal();
};
$('exportDialog').oncancel=e=>{if(exportBusy)e.preventDefault()};
$('folder').onclick=()=>api('folder','').catch(e=>toast(e.message));
async function exportFile(kind){
  if(exportBusy)return;
  exportBusy=true;$('close').disabled=true;$('status').hidden=false;$('options').hidden=true;
  const progress=document.querySelector('progress');progress.hidden=false;
  const show=p=>{progress.value=p;$('progressText').textContent='Dışa aktarılıyor · %'+p};
  show(0);
  try{
    const result=await job(kind,tableFor(state,profile),show);
    $('progressText').textContent='Kaydedildi · '+result.name;$('folder').hidden=false;
  }catch(e){$('progressText').textContent=e.message}
  finally{progress.hidden=true;exportBusy=false;$('close').disabled=false}
}
$('batch').onclick=()=>exportFile('batch');
$('mp4').onclick=()=>exportFile('mp4');$('cube').onclick=()=>exportFile('cube');
async function boot(){
  const init=await api('init');profile=await api('lumetri.json');
  settings={saved:[],auto:null,...init.settings};
  sliders();presets();syncAuto();showSaved();update();busy('');
  if(init.series?.length){
    $('series').hidden=false;
    for(const entry of init.series){
      const b=el('button','',String(entry.series).padStart(2,'0'));
      b.title=entry.name;b.onclick=()=>load(entry);$('series').append(b);
    }
  }
  const last=draft.current;
  const resumed=init.series?.find(item=>item.series===last?.meta?.series&&item.name===last?.meta?.name);
  if(resumed)await load(resumed,last);
  else if(last?.meta?.id&&!last.meta.series&&/^[a-f0-9]{20}$/.test(last.meta.id)){
    const check=await fetch('/source/'+last.meta.id,{headers:{Range:'bytes=0-0'}}).catch(()=>null);
    if(check?.ok)await load(last.meta,last);
    else if(init.demo)await load(init.demo,init.demo.name===last.meta.name?last:null);
  }else if(init.demo)await load(init.demo);
  setInterval(()=>api('ping').catch(()=>{}),60000);
}
boot().catch(e=>toast(e.message));
