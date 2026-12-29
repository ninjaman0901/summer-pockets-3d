'use strict';
(() => {
const $ = id => document.getElementById(id);
const canvas = $('canvas'), manifest = JSON.parse($('manifest').textContent);
const width = () => $('game').clientWidth, height = () => $('game').clientHeight;
const clamp = (n,a,b) => Math.max(a,Math.min(n,b));
const wait = t => new Promise(r => setTimeout(r,t));
const storage = {
  get(k,fallback) {try{return localStorage.getItem('kamome.'+k) ?? fallback;}catch{return fallback;}},
  set(k,v) {try{localStorage.setItem('kamome.'+k,String(v));}catch{}}
};
const stops = window.KAMOME_ATLAS.stops;
const startParam = new URLSearchParams(location.search).get('start');
const alias = startParam==='shop' ? 'oshop' : startParam;
const start = (stops.some(s=>s[0]===alias) || ['marinaview','campusview','seawallview'].includes(alias)) ? alias : 'arrival';
const labels = [
 ...stops, ['','港口村落',-17,21],['','镇公所',-40,81],['','加藤家',-105,-22],
 ['','西村',-372,44],['','水库',-540,-292],['','南滩',-79,-215],['','海边岩台',-246,-319],
 ['','田间',-154,23],['','果园岬',-388,176],['','校舍',-297,-146],['','山腰岔路',-194,127]
];
const capNames=['','灯塔外侧','灯塔回廊','水面回望','海坡俯视','低路','海堤','学校全景','西湾海堤','小艇泊位'];
const probe = document.createElement('canvas');
const gl = probe.getContext('webgl2');
const gpu = gl && gl.getExtension('WEBGL_debug_renderer_info');
const soft = !!(gpu && /swiftshader|llvmpipe|software|lavapipe/i.test(gl.getParameter(gpu.UNMASKED_RENDERER_WEBGL)));
if(gl)gl.getExtension('WEBGL_lose_context')?.loseContext();
let touch = matchMedia('(pointer: coarse)').matches || (navigator.maxTouchPoints > 0 && !matchMedia('(any-hover: hover)').matches);
let quality = clamp(Number(storage.get('quality',soft || navigator.deviceMemory <= 4 ? 0 : 1))||0,0,2);
let sensitivity = clamp(Number(storage.get('look',100))||100,50,180);
let playing=false,failed=false,cb=null,shot=false,busy=false,lens=0,flying=false,guide=false,travelPending=false,mode='',hudState=null;
let position=null,noticeTimer,coachTimer,resizeId,gameReadyTimer,downloadFinished=false,wasmBytes,engine;

const command=(...a)=>{if(cb && !failed)cb(...a);};
const toast=(txt,life=2000)=>{clearTimeout(noticeTimer);$('toast').textContent=txt;$('toast').hidden=false;noticeTimer=setTimeout(()=>$('toast').hidden=true,life);};
const pressed=(el,v)=>el.setAttribute('aria-pressed',String(v));
function setProgress(n,txt,sub) {
  if(failed)return;
  n=clamp(Math.round(n),0,100);
  $('stage').textContent=txt;
  $('weight').textContent=sub;
  $('percent').textContent=n+'%';
  $('bar').value=n;
}
function fail(msg,detail,err){
  if(failed)return;failed=true;clearTimeout(gameReadyTimer);
  if(err)console.error('Kamome',err);
  $('stage').textContent=msg;$('weight').textContent=detail;
  $('hud').hidden=true;$('surface').hidden=true;$('dialog').hidden=true;
  $('loading').classList.add('failed');$('loading').hidden=false;$('again').hidden=false;
}
$('again').onclick=()=>location.reload();
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('3D 画面已中断','请关闭其他占用显存的页面，再重新载入。');});
window.addEventListener('unhandledrejection',e=>{
  if(e.reason?.name==='NotAllowedError' && /pointer lock/i.test(String(e.reason))){e.preventDefault();if(playing)toast('轻点画面启用鼠标');return;}
  if(!playing)fail('启动未完成','请重新载入。若仍失败，请换用新版浏览器。',e.reason);
});
const bytesMiB = n=>(n/1048576).toFixed(1);
const hex = buf=>Array.from(new Uint8Array(buf),v=>v.toString(16).padStart(2,'0')).join('');
const digest = async b=>hex(await crypto.subtle.digest('SHA-256',b));
const fetched = new Map();
// Browsers may decline to retain large responses in the HTTP cache. Store the
// already compressed, content-addressed pieces in our own origin cache, only
// after validation. Private mode or insufficient storage falls back to HTTP.
const assetCache=(async()=>{
  try{return window.caches ? await caches.open('kamome-island-chunks-v1') : null;}catch{return null;}
})();
async function retireOldChunks(){
  try{
    const store=await assetCache;
    if(!store)return;
    const keep=new Set([...manifest.pck[1],...manifest.wasm[1]].map(p=>new URL('./'+p[0],location.href).href));
    for(const req of await store.keys()){
      const u=new URL(req.url);
      if(u.origin===location.origin && /\/pkg\/(wasm|pck)-[a-f0-9]{20}\.bin$/.test(u.pathname) && !keep.has(u.href))await store.delete(req);
    }
  }catch{}
}
function displayDownload(){
  const n=[...fetched.values()].reduce((a,b)=>a+b,0);
  setProgress(2+84*n/manifest.bytes,'载入岛屿',bytesMiB(n)+' / '+bytesMiB(manifest.bytes)+' MiB  ·  首次载入后可复用缓存');
}
async function chunk(piece){
  const [name,size,plainSize,hash,rawHash]=piece;
  let err;
  const store=await assetCache;
  const path='./'+name;
  for(let retry=0;retry<3;retry++){
    const ac=new AbortController(),timeout=setTimeout(()=>ac.abort(),60000);
    try{
      const cached=store && !retry ? await store.match(path).catch(()=>null) : null;
      const res=cached || await fetch(path,{signal:ac.signal,credentials:'omit',cache:store?'no-store':retry?'reload':'force-cache'});
      if(!res.ok || (res.headers.get('Content-Type')||'').startsWith('text/html'))throw Error(name+' HTTP '+res.status);
      let packed;
      if(res.body?.getReader){
        const reader=res.body.getReader(),buf=new Uint8Array(size);
        let at=0,last=0;
        while(true){
          const {done,value}=await reader.read();
          if(done)break;
          if(at+value.length>size){await reader.cancel();throw Error('Unexpected chunk length');}
          buf.set(value,at);at+=value.length;
          if(performance.now()-last>90){last=performance.now();fetched.set(name,at);displayDownload();}
        }
        if(at!==size)throw Error('Partial chunk');
        packed=buf;
      }else packed=new Uint8Array(await res.arrayBuffer());
      if(packed.length!==size || await digest(packed)!==hash)throw Error('Chunk checksum mismatch '+name);
      const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'));
      const raw=new Uint8Array(await new Response(stream).arrayBuffer());
      if(raw.length!==plainSize || await digest(raw)!==rawHash)throw Error('Invalid expanded chunk '+name);
      if(store && !cached){
        try{await store.put(path,new Response(packed,{headers:{'Content-Type':'application/octet-stream'}}));}catch{}
      }
      fetched.set(name,size);displayDownload();
      return raw;
    }catch(e){err=e;if(retry!==2)await wait(500*(retry+1));}
    finally{clearTimeout(timeout);}
  }
  throw err;
}
async function getFile(spec){
  const dst = new Uint8Array(spec[0]),pieces=spec[1];
  let i=0,offset=0;
  async function one(){
    while(i<pieces.length && !failed){
      const part=pieces[i++],here=offset;offset+=part[2];
      dst.set(await chunk(part),here);
    }
  }
  await Promise.all([one(),one()]);
  if(offset!==dst.length)throw Error('Mismatched file manifest');
  return dst;
}
function loadScript(src){
  return new Promise((ok,no)=>{
    const el=document.createElement('script');el.src='./'+src;
    el.onload=ok;el.onerror=()=>no(Error('Engine loader unavailable'));document.head.append(el);
  });
}
function resizeGame(){
  const w=width(),h=height();
  const budget = (touch?[350000,610000,1080000]:[580000,1110000,2030000])[quality];
  const scale = Math.min(devicePixelRatio||1,Math.sqrt(budget/Math.max(1,w*h)),touch?[1.08,1.48,2.1][quality]:[1,1.2,1.6][quality]);
  const x=Math.max(2,Math.round(w*scale)),y=Math.max(2,Math.round(h*scale));
  if(canvas.width!==x || canvas.height!==y){canvas.width=x;canvas.height=y;}
  if(mode==='map')fitMap();
}
function scheduleResize(){clearMotion();cancelAnimationFrame(resizeId);resizeId=requestAnimationFrame(resizeGame);}
window.addEventListener('resize',scheduleResize);
window.visualViewport?.addEventListener('resize',scheduleResize);
document.addEventListener('fullscreenchange',()=>{$('full').querySelector('span').textContent=document.fullscreenElement?'退出全屏':'全屏';scheduleResize();});
function changeQuality(level){
  quality=level;
  document.querySelectorAll('[data-quality]').forEach(e=>pressed(e,+e.dataset.quality===level));
  if(playing){storage.set('quality',level);command('quality',level);resizeGame();}
}
function updatePlace(){
  if(!position)return;
  const [x,y,z]=position;
  let name='鸟白岛',best=76;
  for(const [,label,u,v] of labels){
    const d=Math.hypot(x-u,z-v);
    if(d<best){best=d;name=label;}
  }
  if(y>33.9 && x < -300.9 && x > -310 && z>-144 && z< -130)name=Math.abs(z+140.33)<1.8?'阁楼海景':'校舍阁楼';
  if(flying)name=y>130?'全岛鸟瞰':'自由飞行';
  if(lens)name=capNames[lens];
  if($('where').textContent!==name)$('where').textContent=name;
}
function syncHUD(s){
  hudState=s;
  const [air,photo,view,climb,guidance,action,note,day]=s,origin=s[11];
  if(view!==lens || climb!==busy || shot!==photo || flying!==air)clearMotion();
  flying=air;lens=view;busy=climb;guide=guidance;shot=photo;
  document.body.classList.toggle('lens',!!lens);document.body.classList.toggle('busy',busy);
  $('hud').hidden=shot||!playing;
  $('lift').hidden=!flying;
  $('fly').textContent=flying?'恢复步行':'自由飞行';
  $('guide').textContent=guide?'关闭引路':'北岸引路';
  pressed($('fly').parentElement,flying);pressed($('guide').parentElement,guide);
  $('time').textContent=['白昼','黄昏','星夜'][day]+' · 切换';
  $('lens').hidden=!lens;$('nextView').hidden=!lens||lens>5;
  $('nextView').textContent=lens===1?'塔上回廊':lens===2?'塔外远眺':lens===5?'回到海面':'下一处';
  $('interact').hidden=!action||busy||!!lens||shot;
  $('interact').querySelector('span').textContent=(touch?'':'E  ·  ')+action;
  const tip=(busy?'正在攀越…':note).replace('M 查看北岸路线    ·    G 收起','打开地图查看北岸校路').replace('校门按 E 打开','靠近校门即可开门').replace(/\s*·\s*G 收起/,'');
  $('hint').textContent=tip;$('hint').hidden=!tip||!!lens||shot;
  if(action || tip || busy || shot || lens)$('coach').hidden=true;
  document.querySelectorAll('#stops button').forEach(e=>e.setAttribute('aria-current',String(e.dataset.start===origin)));
  updatePlace();deskHelp();
}
window.Kamome = {
  startTouch:touch,quality,software:soft,
  bindGame(f){cb=f;},
  moduleResponse(){
    const res=new Response(wasmBytes,{headers:{'Content-Type':'application/wasm'}});
    wasmBytes=null;return Promise.resolve(res);
  },
  progress(key){
    if(key==='world')setProgress(95,'布置海岸与村落','正在核对地形和落脚点');
    if(key==='finish')setProgress(98,'等待第一帧','马上就能出发');
  },
  position(...args){
    const changed=!position||Math.abs(args[0]-position[0])+Math.abs(args[2]-position[2])+Math.abs(args[3]-position[3])>.001;
    position=args;
    if(changed){updatePlace();if(mode==='map')drawMap();}
  },
  hud(json){syncHUD(JSON.parse(json));},
  travelled(id,ok){
    travelPending=false;
    if(!ok){toast('这里暂时无法落脚，已保留原位');return;}
    const label=stops.find(p=>p[0]===id)?.[1];
    if(label)toast('已到达 · '+label,1350);
  },
  playable(){
    if(failed || playing)return;
    playing=true;clearTimeout(gameReadyTimer);setProgress(100,'抵达鸟白岛','欢迎来到鸟白岛');
    resizeGame();setTouch(touch);clearMotion();
    $('loading').hidden=true;$('hud').hidden=shot;canvas.focus({preventScroll:true});
    if(touch&&!shot&&!lens&&!busy&&$('interact').hidden&&$('hint').hidden){
      $('coach').innerHTML='<svg><use href="#i-swipe"/></svg> 左侧移动 · 右侧滑动转向';
      $('coach').hidden=false;coachTimer=setTimeout(hideCoach,5600);
    }
    deskHelp();
    document.body.dataset.ready='true';
  }
};
async function startGame(){
  if(!gl){fail('需要 WebGL 2','请在支持硬件加速的新版 Chrome 或 Safari 中打开。');return;}
  if(!window.isSecureContext || !window.crypto?.subtle){fail('需要安全连接','请使用 HTTPS 访问本页。');return;}
  if(!window.DecompressionStream || !window.WebAssembly || !window.PointerEvent){fail('浏览器版本过旧','请更新浏览器后再试。');return;}
  setProgress(1,'准备登岛','首次下载约 '+Math.ceil(manifest.bytes/1048576)+' MiB');
  resizeGame();
  try{
    const script=loadScript(manifest.engine);
    const pack=getFile(manifest.pck);
    const downloaded=Promise.all([script,getFile(manifest.wasm),pack]);
    let pck;
    [,wasmBytes,pck]=await downloaded;
    downloadFinished=true;retireOldChunks();
    setProgress(88,'启动 3D 场景','正在载入地形与建筑');
    const features=Engine.getMissingFeatures({threads:false});
    if(features.length)throw Error(features.join(', '));
    const cfg={executable:'game',canvas,focusCanvas:false,canvasResizePolicy:0,persistentPaths:[],gdextensionLibs:[],
      args:['--main-pack','game.pck','--audio-driver','Dummy','--','--harbor='+start],
      onExit:()=>fail('漫游已结束','可以重新登岛。'),
      onPrintError:(...a)=>{console.error(...a);if(/Out of memory|memory access out of bounds|Aborted\(|Failed loading resource/i.test(a.join(' ')))fail('场景载入中断','请关闭其他应用后重新载入。');}};
    engine=new Engine(cfg);
    gameReadyTimer=setTimeout(()=>{if(!playing)fail('启动时间过长','请关闭其他应用后再试。');},120000);
    await engine.init('game');
    setProgress(92,'准备出发','正在载入建筑与步道');
    engine.copyToFS('game.pck',pck);pck=null;
    await wait(22);
    await engine.start();
  }catch(e){
    fail(downloadFinished?'未能启动 3D 场景':'下载中断',downloadFinished?'请重试，或使用新版 Chrome、Safari。':'请检查网络后重试，已缓存的分片会自动复用。',e);
  }
}
// The joystick, a looking finger, flight lift, and action buttons have distinct
// pointer owners. No virtual keyboard events and no frame-count-based turning.
let joystick=null,pan=null,moveX=0,moveY=0,run=false;
const lifts=new Map(),mapPointers=new Map();
function sendAxes(){
  const lift=[...lifts.values()].reduce((a,b)=>a+b,0);
  command('axes',moveX,moveY,lift,run);
}
function hideCoach(){clearTimeout(coachTimer);$('coach').hidden=true;}
function resetJoystick(){
  if(joystick?.dynamic){$('joy').style.left='';$('joy').style.top='';$('joy').style.bottom='';}
  joystick=null;moveX=moveY=0;$('joy').classList.remove('active');$('nub').style.transform='';
}
function clearMotion(){
  resetJoystick();pan=null;lifts.clear();command('clear');
}
function setTouch(value){
  touch=value;document.body.classList.toggle('touch',touch);
  $('surface').hidden=!playing||!touch;
  if(!touch){run=false;pressed($('run'),false);$('run').querySelector('small').textContent='奔跑';}
  clearMotion();command('touch',value);
  if(hudState)syncHUD(hudState);
  deskHelp();resizeGame();
}
function deskHelp(){
  if(touch)return;
  const locked=document.pointerLockElement===canvas;
  $('keys').hidden=!!lens||busy;
  $('keys').textContent=locked?(flying?'WASD 飞行　空格 / Ctrl 升降　F 步行　M 地图　Esc 释放鼠标':'WASD 移动　Shift 奔跑　E 互动　M 地图　H 隐藏　Esc 释放鼠标'):'点击画面开始漫游  ·  Esc 释放鼠标  ·  M 地图';
}
document.addEventListener('pointerlockchange',()=>{clearMotion();deskHelp();});
document.addEventListener('pointerdown',e=>{
  if(!playing||mode||failed)return;
  if(e.pointerType==='touch'&&!touch)setTouch(true);
  else if(e.pointerType==='mouse'&&touch)setTouch(false);
},true);
document.addEventListener('visibilitychange',()=>{clearMotion();if(playing)command('block',document.hidden || !!mode);});
window.addEventListener('blur',clearMotion);
window.addEventListener('pagehide',clearMotion);
window.addEventListener('pageshow',clearMotion);
$('game').addEventListener('contextmenu',e=>e.preventDefault());
function useJoystick(x,y){
  if(!joystick)return;
  const dx=x-joystick.x,dy=y-joystick.y;
  const dist=Math.hypot(dx,dy),d=Math.min(joystick.r,dist),mag=clamp((d/joystick.r-.12)/.88,0,1);
  moveX=dist>0?dx*mag/dist:0;moveY=dist>0?dy*mag/dist:0;
  $('nub').style.transform='translate('+(dist>0?dx*d/dist:0)+'px,'+(dist>0?dy*d/dist:0)+'px)';
  sendAxes();
}
function startFinger(e){
  if(!playing||mode||busy||!touch||e.pointerType==='mouse')return;
  e.preventDefault();hideCoach();
  const hit=e.currentTarget,x=e.clientX,y=e.clientY;
  hit.setPointerCapture(e.pointerId);
  if(shot){
    if(!pan)pan={id:e.pointerId,x,y,travel:0,shot:true};
    return;
  }
  if(lens)return;
  if(!joystick&&(hit===$('joy')||(x<width()*.42&&y>height()*.48))){
    const el=$('joy'),r=el.getBoundingClientRect(),dynamic=hit!==el;
    let cx=r.left+r.width/2,cy=r.top+r.height/2;
    if(dynamic){
      cx=clamp(x,Math.min(r.left,12)+r.width/2,width()*.46);
      cy=clamp(y,height()*.42+r.height/2,height()-r.height/2-8);
      el.style.left=(cx-r.width/2)+'px';el.style.top=(cy-r.height/2)+'px';el.style.bottom='auto';
    }
    joystick={id:e.pointerId,x:cx,y:cy,r:r.width*.31,dynamic};
    el.classList.add('active');useJoystick(x,y);
  }else if(!pan)pan={id:e.pointerId,x,y,travel:0};
}
function moveFinger(e){
  if(!touch||mode)return;
  if(joystick?.id===e.pointerId)useJoystick(e.clientX,e.clientY);
  else if(pan?.id===e.pointerId){
    const dx=e.clientX-pan.x,dy=e.clientY-pan.y;
    pan.x=e.clientX;pan.y=e.clientY;pan.travel+=Math.hypot(dx,dy);
    const speed=1.85/Math.max(280,Math.min(width(),height()))*sensitivity*.01;
    if(!lens&&!busy)command('pan',dx*speed,dy*speed*.86);
  }
}
function endFinger(e){
  if(joystick?.id===e.pointerId){resetJoystick();sendAxes();}
  if(pan?.id===e.pointerId){
    if(e.type==='pointerup'&&pan.shot&&pan.travel<8&&shot)command('photo');
    pan=null;
  }
  if(lifts.delete(e.pointerId))sendAxes();
}
for(const el of [$('surface'),$('joy')]){
  el.addEventListener('pointerdown',startFinger);
  el.addEventListener('pointermove',moveFinger);
  el.addEventListener('lostpointercapture',endFinger);
}
window.addEventListener('pointerup',endFinger,true);
window.addEventListener('pointercancel',endFinger,true);
for(const [id,dir] of [['ascend',1],['descend',-1]]){
  const el=$(id);
  el.onpointerdown=e=>{e.preventDefault();el.setPointerCapture(e.pointerId);lifts.set(e.pointerId,dir);sendAxes();};
  el.onlostpointercapture=endFinger;
}
$('run').onclick=()=>{
  hideCoach();run=!run;pressed($('run'),run);$('run').querySelector('small').textContent=run?'跑动中':'奔跑';sendAxes();
};
$('interact').onclick=()=>command('action');
$('exitView').onclick=()=>command('back');
$('nextView').onclick=()=>command(lens<=2?'tower':'bay');
function togglePanel(next=''){
  if(!playing||failed||(busy&&next))return;
  if(next&&next===mode)next='';
  clearMotion();hideCoach();command('block',!!next);
  mode=next;$('dialog').hidden=!mode;$('map').hidden=mode!=='map';$('menu').hidden=mode!=='menu';
  if(mode){
    if(document.pointerLockElement)document.exitPointerLock();
    if(mode==='map'){fitMap();requestAnimationFrame(fitMap);}
    if(mode==='menu')$('menu').querySelector('.scroll').scrollTop=0;
    if(!touch)$(mode).querySelector('.close').focus({preventScroll:true});
  }else{
    mapPointers.clear();canvas.focus({preventScroll:true});
  }
}
$('more').onclick=()=>togglePanel('menu');
$('atlas').onclick=()=>togglePanel('map');
$('dialog').addEventListener('click',e=>{if(e.target===$('dialog') || e.target.closest('.close'))togglePanel();});
document.querySelectorAll('[data-action]').forEach(el=>el.onclick=()=>{
  const key=el.dataset.action;togglePanel();command(key);
  if(key==='photo')toast(touch?'轻点画面恢复界面':'按 H 恢复界面',1800);
  else if(key==='guide')toast(guide?'已关闭北岸引路':'已开启北岸引路',1250);
  else if(key==='time')toast(['已切换到黄昏','已切换到星夜','已切换到白昼'][hudState?.[7]||0],1100);
});
document.querySelectorAll('[data-quality]').forEach(el=>el.onclick=()=>changeQuality(+el.dataset.quality));
$('sensitivity').value=sensitivity;$('sens').textContent=sensitivity+'%';
$('sensitivity').oninput=e=>{sensitivity=+e.target.value;$('sens').textContent=sensitivity+'%';storage.set('look',sensitivity);};
if(!document.fullscreenEnabled || !document.documentElement.requestFullscreen)$('full').hidden=true;
$('full').onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
  catch{toast('当前浏览器不支持全屏');}
};
window.addEventListener('keydown',e=>{
  if(!playing||failed||e.metaKey||e.altKey||e.ctrlKey)return;
  const key=e.code;
  if(key==='KeyM'&&!busy&&!shot){
    e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)togglePanel('map');return;
  }
  if(mode){
    if(key==='Escape'){e.preventDefault();togglePanel();}
    if(key==='Tab'){
      const options=[...$(mode).querySelectorAll('button,input,summary,a')].filter(el=>el.getClientRects().length);
      if(e.shiftKey&&document.activeElement===options[0]){e.preventDefault();options[options.length-1].focus();}
      else if(!e.shiftKey&&document.activeElement===options[options.length-1]){e.preventDefault();options[0].focus();}
    }
    e.stopImmediatePropagation();return;
  }
  if(touch&&['KeyW','KeyS','KeyA','KeyD','KeyF','KeyV'].includes(key))setTouch(false);
  if(key==='KeyH'&&shot&&!document.pointerLockElement){
    e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)command('photo');
  }
},true);
for(const [i,[id,label]] of stops.entries()){
  const btn=document.createElement('button');btn.type='button';btn.dataset.start=id;
  const n=document.createElement('span');n.textContent=String(i+1).padStart(2,'0');
  btn.append(n,document.createTextNode(label));
  btn.onclick=()=>{
    if(travelPending)return;
    travelPending=true;togglePanel();command('travel',id);
    setTimeout(()=>travelPending=false,4000);
  };
  $('stops').append(btn);
}
// The atlas uses the same -X / -Z orientation, route polyline records,
// school grade and coastal footpath as the native island atlas.
const map=$('mapCanvas'),ctx=map.getContext('2d'),data=window.KAMOME_ATLAS;
let mw=0,mh=0,mx=0,my=0,scale=1,fit=1,ratio=1;
const atlasLabels=[
  ['渡船码头',40,5,13,-14],['港后坡村',-93,-41,-8,16],['小卖铺',24,248,-46,15],
  ['山腰学校',-290,-149,28,-20],['蓄水池',-540,-292,-64,-19],['海贼船',-492,325,-30,13],
  ['神木草地',-110,111,-44,-16],['西村',-372,44,18,-16],['灯塔',-65,317,18,16],
  ['神社',-103,210,-24,16],['加藤家',-105,-22,8,10],['推箱长巷',80,137,-54,-24],
  ['南滩',-79,-215,-54,-7],['北岸校路',-389,-246,-32,-17],['果园岬',-388,176,-32,14],
  ['诊所',-400,44,25,25],['坡下民居',-252,-189,-41,19],['营地',-533,277,7,20],
  ['少年团小屋',-116,136,21,-2],['小艇泊位',76,-7,12,12],['海边岩台',-246,-319,-50,-24]
];
function fitMap(){
  if(mode!=='map')return;
  const r=map.getBoundingClientRect();
  mw=r.width;mh=r.height;
  if(!mw||!mh)return;
  ratio=Math.min(2,devicePixelRatio||1);
  map.width=Math.round(mw*ratio);map.height=Math.round(mh*ratio);
  fit=Math.min((mw-44)/960,(mh-48)/740);scale=Math.max(.08,fit);mx=mw*.5-6;my=mh*.5-10;drawMap();
}
function line(rows,color,sw,fill=false){
  if(!rows.length)return;
  ctx.beginPath();ctx.moveTo(rows[0][0],rows[0][1]);
  for(let i=1;i<rows.length;i++)ctx.lineTo(rows[i][0],rows[i][1]);
  if(fill){ctx.closePath();ctx.fillStyle=color;ctx.fill();}
  if(sw){ctx.strokeStyle=color;ctx.lineWidth=sw;ctx.stroke();}
}
function drawMap(){
  if(!data || mode!=='map' || !mw || !mh)return;
  ctx.setTransform(ratio,0,0,ratio,0,0);
  ctx.fillStyle='#246574';ctx.fillRect(0,0,mw,mh);
  ctx.save();ctx.translate(mx,my);ctx.scale(scale,scale);ctx.translate(-485,-365);
  ctx.lineCap='round';ctx.lineJoin='round';
  line(data.shore,'#438592',27);line(data.shore,'#86c5ba',11);line(data.shore,'#afcb95',1,true);
  line(data.reservoir,'#287487',1,true);
  ctx.fillStyle='#588a6b75';
  for(const [x,z,r] of data.trees){ctx.beginPath();ctx.arc(x,z,Math.max(.3,r*.63),0,Math.PI*2);ctx.fill();}
  ctx.fillStyle='#287487';
  for(const [x,z,w,h,a] of data.pools){ctx.beginPath();ctx.ellipse(x,z,w,h,a,0,Math.PI*2);ctx.fill();}
  ctx.fillStyle='#557071';
  for(const roof of data.blocks)line(roof,'#735f55',0,true);
  for(const [x,z] of data.houses)ctx.fillRect(x-2.4,z-2.4,4.8,4.8);
  for(const [rows,kind] of data.paths){
    const w=Math.max(1,.36/scale);
    if(kind===5)ctx.setLineDash([5,6]);
    if(kind>=3&&kind<=5)line(rows,'#26585a',6*w);
    line(rows,['','#f7f1ce','#fff8dc','#66f4dd','#ffcc77','#ffd694','#dfc396'][kind],[0,1.8,3.8,3.5,3.4,2.8,1.3][kind]*w);
    ctx.setLineDash([]);
  }
  ctx.restore();
  const at=(x,z)=>[mx+(-315-x)*scale,my-z*scale];
  const busyRects=[[mw-57,1,57,147],[0,mh-45,249,45]];
  ctx.font='600 12px sans-serif';ctx.textBaseline='middle';ctx.textAlign='left';
  for(const [name,x,z,dx,dy] of atlasLabels){
    const [a,b]=at(x,z);
    if(a<3||a>mw-3||b<3||b>mh-3)continue;
    const w=ctx.measureText(name).width+14,h=23;
    let done=false;
    for(const [u,v] of [[dx,dy],[dx,-dy],[-w-8,dy],[10,-8],[-w/2,-32],[-w/2,18]]){
      const ox=clamp(a+u,3,mw-w-3),oy=clamp(b+v,2,mh-h-2);
      if(busyRects.some(r=>r[0]-3<ox+w&&r[0]+r[2]+3>ox&&r[1]-2<oy+h&&r[1]+r[3]+2>oy))continue;
      busyRects.push([ox,oy,w,h]);ctx.strokeStyle='#163f4b';ctx.lineWidth=1.25;
      ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(ox+w/2,oy+11);ctx.stroke();
      ctx.beginPath();ctx.arc(a,b,2.6,0,Math.PI*2);ctx.fillStyle='#153e49';ctx.fill();
      ctx.beginPath();ctx.roundRect(ox,oy,w,h,7);ctx.fillStyle='#143e49ed';ctx.fill();
      ctx.fillStyle='#fffbe9';ctx.fillText(name,ox+7,oy+11.5);done=true;break;
    }
    if(!done){ctx.fillStyle='#1e4d57';ctx.beginPath();ctx.arc(a,b,2.4,0,Math.PI*2);ctx.fill();}
  }
  if(position){
    const [x,,z,yaw]=position;const [a,b]=at(x,z);
    if(a>=0&&b>=0&&a<mw&&b<mh){
      ctx.save();ctx.translate(a,b);ctx.rotate(Math.PI-yaw);ctx.beginPath();
      ctx.moveTo(0,-12);ctx.lineTo(-8.5,9);ctx.lineTo(0,5.5);ctx.lineTo(8.5,9);ctx.closePath();
      ctx.shadowColor='#10363896';ctx.shadowBlur=5;ctx.fillStyle='#ff7658';ctx.fill();
      ctx.lineWidth=2;ctx.strokeStyle='#fffdf5';ctx.stroke();ctx.restore();
    }
  }
}
function boundMap(){
  const sw=485*scale,sh=365*scale;
  mx=clamp(mx,40-sw,mw-40+sw);my=clamp(my,40-sh,mh-40+sh);
}
function zoom(factor,x=mw/2,y=mh/2){
  const s=clamp(scale*factor,fit,8*fit);
  mx=x+(mx-x)*s/scale;my=y+(my-y)*s/scale;scale=s;
  if(scale<=fit+.00001){mx=mw*.5-6;my=mh*.5-10;}
  boundMap();drawMap();
}
$('plus').onclick=()=>zoom(1.45);$('minus').onclick=()=>zoom(1/1.45);
$('locate').onclick=()=>{
  if(!position)return;
  const [x,,z]=position;
  if(x>170||x< -800||Math.abs(z)>365){toast('当前视角在图外，落地后可定位');fitMap();return;}
  scale=Math.max(scale,fit*2.3);mx=mw/2+(315+x)*scale;my=mh/2+z*scale;drawMap();
};
function local(e){const r=map.getBoundingClientRect();return [e.clientX-r.x,e.clientY-r.y];}
map.onpointerdown=e=>{map.setPointerCapture(e.pointerId);mapPointers.set(e.pointerId,local(e));};
map.onpointermove=e=>{
  if(!mapPointers.has(e.pointerId))return;
  const old=mapPointers.get(e.pointerId),p=local(e);
  if(mapPointers.size>=2){
    const b=[...mapPointers].find(v=>v[0]!==e.pointerId)[1];
    const f=Math.hypot(p[0]-b[0],p[1]-b[1])/Math.max(1,Math.hypot(old[0]-b[0],old[1]-b[1]));
    zoom(f,(p[0]+b[0])/2,(p[1]+b[1])/2);
  }else{mx+=p[0]-old[0];my+=p[1]-old[1];boundMap();drawMap();}
  mapPointers.set(e.pointerId,p);
};
map.onpointerup=map.onpointercancel=map.onlostpointercapture=e=>mapPointers.delete(e.pointerId);
map.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY>0?.83:1.2,...local(e));},{passive:false});
changeQuality(quality);setTouch(touch);startGame();
})();
