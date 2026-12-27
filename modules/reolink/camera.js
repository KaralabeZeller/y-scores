(()=>{
document.querySelector('[data-page="reolink"]').innerHTML=`        <div class="section reolinkSettings">
<style>
.reolinkSettings [hidden]{display:none!important}
.reolinkSettings :is(p:empty,#motionLog:empty){display:none}
.reolinkSettings button{border-radius:9px;min-height:42px}
#cameraSignal:not(:empty){display:inline-block;padding:5px 12px;background:var(--selected);color:var(--accent);border-radius:22px;font-weight:600;font-size:13px}
#motionStage{aspect-ratio:8/3;overflow:hidden;border-radius:12px;box-shadow:0 0 0 1px var(--border)}
.motionToolbar{display:flex;align-items:center;flex-wrap:wrap;gap:8px;position:relative;min-height:48px}
.motionToolbar #cameraSignal{margin:0 0 0 auto;min-width:8em;text-align:center}
#previewState{position:absolute;inset:0;display:grid;place-items:center;z-index:3;background:#10182066;color:white;font-weight:600;text-align:center}
#previewState.loading:before{content:'';position:absolute;width:32px;height:32px;border:4px solid #fff6;border-top-color:white;border-radius:50%;animation:cameraSpin .9s linear infinite}
@keyframes cameraSpin{to{transform:rotate(360deg)}}
#previewStill{position:absolute;inset:0;width:100%;height:100%}
.motionToolbar #motionBanner{position:absolute;left:50%;transform:translateX(-50%);z-index:2;width:max-content;max-width:94%;min-height:36px;padding:8px 14px;border:0;border-radius:20px;background:#ffda79;color:#241b06;box-shadow:0 2px 10px #0004;font-size:14px;font-weight:600;white-space:normal}
@media(max-width:1100px){.motionToolbar #motionBanner{position:static;order:5;transform:none;margin:auto}.motionToolbar:has(#motionBanner:not([hidden])):after{content:"";order:4;flex-basis:100%}}
#motionStage .stitchGuide{position:absolute;pointer-events:none;background:#39ffdf;box-shadow:0 0 0 1px #000a}
#motionStage .horizontal{top:50%;left:0;width:100%;height:1px}
#motionStage .vertical{left:50%;top:0;height:100%;width:1px}
#cameraControls .guideOptions{display:flex;flex-wrap:wrap;gap:16px;padding:12px;background:var(--subtle);border-radius:10px}
#cameraControls .guideOptions label{display:flex;align-items:center;gap:8px}
#cameraControls .guideOptions input{width:20px;height:20px;margin:0}
#cameraControls>.actions{display:flex;gap:4px;background:var(--subtle);padding:5px;border-radius:12px;margin:16px 0}
#cameraControls>.actions button{flex:1 1 auto;padding:8px 12px;border:0;background:transparent;color:var(--muted);box-shadow:none}
#cameraControls>.actions button:is(:hover,[aria-pressed=true]){background:var(--surface);color:var(--accent);box-shadow:0 1px 4px #0002}
#cameraControls form,#cameraLogin,#cameraMotion>div:first-of-type{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));align-items:end;padding:16px;border:1px solid var(--border);border-radius:12px;margin:12px 0}
#cameraControls form> :is(h3,p,progress),#cameraLogin p,#motionWarning,#motionArea{grid-column:1/-1;margin:0}
#cameraControls form>div,.reolinkSettings label{font-size:14px;font-weight:550;margin:0}
#cameraControls form>div>div,.reolinkSettings label :is(select,input:not([type=checkbox])){margin-top:7px}
#cameraMotion>label{display:flex;align-items:center;gap:10px;font-size:16px;cursor:pointer}
#motionToggle,#motionSound{height:21px;min-width:21px;margin:0;accent-color:var(--focus)}
#motionStatus,#motionNotice,#motionArea{display:block;font-size:13px;color:var(--muted);margin:8px 0;font-variant-numeric:tabular-nums}
#cameraMotion>div:first-of-type{gap:10px;background:var(--subtle);grid-template-columns:repeat(auto-fit,minmax(min(100%,165px),1fr))}
#motionArea{order:1;margin:4px 0 0;font-weight:650}
#motionWarning{order:2;color:var(--text);font-size:14px}
#motionDraw{border-left:4px solid #10b6a1}
#motionMax{border-left:4px solid #e9a521}
#cameraMotion button[aria-pressed=true]{background:var(--selected);color:var(--accent);outline:1px solid var(--accent);outline-offset:-1px}
#motionTitle{border-top:1px solid var(--border);padding-top:20px;margin:24px 0 12px}
#motionLog{padding:0;list-style:none;display:grid;gap:6px;overflow:auto;max-height:65vh;scroll-margin-top:40vh}
#motionLog button{display:flex;align-items:center;justify-content:space-between;gap:10px;text-align:left;font-variant-numeric:tabular-nums}
#motionLog span{font-size:13px;color:var(--muted)}
#motionGallery{grid-column:1/-1}
#motionLog button[data-event-id]{flex-wrap:wrap}
#motionGallery>div{border-radius:10px;background:var(--subtle);overflow:hidden;margin:8px 0}
#motionGallery p{font-size:13px;font-weight:600;margin:10px 12px}
#motionGallery img{display:block}
@media(max-width:600px){.section.reolinkSettings{padding:10px}#cameraControls>.actions button{font-size:13px;padding:8px}#cameraMotion>div:first-of-type{padding:10px;grid-template-columns:repeat(2,minmax(0,1fr))}#cameraMotion button{padding:8px;font-size:13px;white-space:normal;overflow-wrap:anywhere}#motionClearAll{margin-top:5px}}
</style>
          <form id="cameraLogin" hidden>
            <label><span id="cameraHostLabel"></span><input id="cameraHost" required autocomplete="off"></label>
            <label><span id="cameraPinLabel"></span><input id="cameraPin" required autocomplete="off" spellcheck="false"></label>
            <label><span id="cameraUserLabel"></span><input id="cameraUser" required autocomplete="username"></label>
            <label><span id="cameraPasswordLabel"></span><input id="cameraPassword" type="password" required autocomplete="current-password"></label>
            <button type="button" class="secondary" id="cameraReveal" aria-controls="cameraPassword"></button>
            <p id="cameraPrivacy" class="hint"></p>
            <button type="submit" id="cameraSave"></button>
            <button type="button" class="secondary" id="cameraCancel"></button>
          </form>
          <div class="motionToolbar">
          <button type="button" id="cameraEdit" class="secondary" hidden></button>
          <button type="button" hidden id="cameraReload"  class="secondary" data-i18n="cameraReload">Reload settings</button>
          <p id="cameraStatus" role="status"></p>
          <p id="cameraSignal" role="status"></p>
          <button type="button" hidden id="motionBanner" aria-live="polite"></button>
          </div>
          <div id="motionStage" style="position:relative;background:#111;margin:auto;width:100%;max-width:101.33vh">
            <img id="cameraFrame" alt="Reolink" hidden style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain">
            <canvas id="previewStill" hidden></canvas>
            <div id="previewState" role="status"></div>
            <canvas id="motionLive" width="960" height="360" hidden style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none"></canvas>
            <canvas id="motionSample" hidden style="position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:crosshair"></canvas>
            <span class="stitchGuide horizontal" hidden></span>
            <span class="stitchGuide vertical" hidden></span>

          </div>
          <div id="cameraMotion" hidden style="margin:12px 0">
<label><input id="motionToggle" type="checkbox" style="width:auto"> <span id="motionLabel"></span></label>
<label><input id="motionSound" type="checkbox" autocomplete="off" style="width:auto"> <span id="motionSoundLabel"></span></label>
            <span id="motionStatus" role="status"></span>
            <div><button type="button" class="secondary" id="motionDraw"></button>
            <button type="button" class="secondary" id="motionMax"></button>
            <button type="button" class="secondary" id="motionClear"></button>
            <span id="motionArea"></span>
            <button type="button" class="secondary" id="motionShow"></button>
            <p id="motionWarning" class="warning" role="status"></p>
            <dl id="motionClocks" aria-live="polite" style="grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,175px),1fr));gap:12px;margin:0;padding-top:12px;border-top:1px solid var(--border);font-variant-numeric:tabular-nums"></dl>
            </div>
            <h3 id="motionTitle"></h3>
            <button type="button" class="secondary" id="motionRefresh"></button>
            <button type="button" class="danger" id="motionClearAll"></button>
            <p id="motionNotice" role="status"></p>
            <ol id="motionLog"></ol><div id="motionGallery"></div>
          </div>
          <div id="cameraControls"></div>
        </div>
`;
$('cameraReload').textContent=setupCopy[language].cameraReload;
let cameraRun=null,activeGroup='Motion';
function watchMotion(frame,signal,t,select){
  const panel=$('cameraMotion'),toggle=$('motionToggle'),status=$('motionStatus');
  const alert=$('motionBanner'),history=$('motionLog');
  $('motionLabel').textContent=t('Enable motion detection and alerts','Activar detección de movimiento y avisos');
  $('motionTitle').textContent=t('Event gallery','Galería de eventos');
  let enabled=false,clearing=false,saving=false,version=-1;
  const gallery=$('motionGallery'),notice=$('motionNotice'),wipe=$('motionClearAll');
  const sound=$('motionSound');
  const soundLabel=$('motionSoundLabel');
  const soundTitle=t('Sound on motion','Sonido al detectar movimiento');
  soundLabel.textContent=soundTitle;
  let audio,soundVersion=-1,soundSaved=false,soundSaving=false;
  sound.checked=false;sound.disabled=true;
  function unlockAudio(){
    if(!sound.checked||signal.aborted||audio?.state==='running')return;
    try{
      audio??=new AudioContext();
      const refresh=()=>{
        if(!signal.aborted)soundLabel.textContent=sound.checked&&audio.state!=='running'
          ?soundTitle+t(' · Tap the page to allow audio',' · Toca la página para permitir audio'):soundTitle;
      };
      audio.onstatechange=refresh;
      refresh();
      audio.resume().then(refresh,refresh);
    }catch{soundLabel.textContent=t('Audio unavailable','Audio no disponible')}
  }
  for(const type of ['click','keydown'])document.addEventListener(type,unlockAudio,{signal});
  function restoreSound(data){
    if(data.soundRevision<soundVersion||signal.aborted)return;
    soundVersion=data.soundRevision;
    sound.checked=soundSaved=data.sound;
    sound.disabled=false;
    if(!sound.checked)soundLabel.textContent=soundTitle;
    else unlockAudio();
  }
  sound.onchange=async()=>{
    soundSaving=true;sound.disabled=true;
    unlockAudio();
    try{
      restoreSound(await request({op:'monitor',sound:sound.checked,soundRevision:soundVersion}));
    }catch{
      if(!signal.aborted){
        sound.checked=soundSaved;sound.disabled=false;soundVersion=-1;
        notice.textContent=t('Sound setting not confirmed','Ajuste de sonido sin confirmar');
      }
    }finally{soundSaving=false}
  };
  function chime(){
    if(!sound.checked||audio?.state!=='running')return;
    const tone=audio.createOscillator(),gain=audio.createGain(),now=audio.currentTime;
    tone.frequency.value=740;
    gain.gain.setValueAtTime(0,now);
    gain.gain.linearRampToValueAtTime(.09,now+.015);
    gain.gain.exponentialRampToValueAtTime(.0001,now+.4);
    tone.connect(gain).connect(audio.destination);
    tone.start(now);tone.stop(now+.41);
  }
  const previews=new Map();
  let viewVersion=0;
  async function original(id,side){
    const tab=window.open('about:blank','_blank');
    if(!tab){notice.textContent=t('Allow pop-ups to open photos','Permite ventanas emergentes para abrir fotos');return}
    tab.opener=null;
    tab.document.body.textContent=t('Loading original…','Cargando original…');
    try{
      const {jpeg}=await request({op:'original',id,side});
      if(tab.closed)return;
      const raw=atob(jpeg),bytes=new Uint8Array(raw.length);
      for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
      const blob=new Blob([bytes],{type:'image/jpeg'});
      const url=URL.createObjectURL(blob);
      tab.location.replace(url);
      setTimeout(()=>URL.revokeObjectURL(url),60000);
    }catch{tab.close();failed()}
  }
  function emptyGallery(){
    gallery.replaceChildren();
  }
  const request=body=>api('/api/reolink/events',body);
  let selected=null,revision=0;
  const clock=ms=>new Date(ms).toLocaleString();
  function failed(){
    if(!signal.aborted)notice.textContent=t('Gallery unavailable or full. Check connection and storage.','Galería no disponible o llena. Revisa la conexión y el espacio.');
  }
  async function view(id){
    const version=++viewVersion;
    selected=id;
    for(const b of history.querySelectorAll('button[data-event-id]')){
      const match=b.dataset.eventId===String(id);b.setAttribute('aria-pressed',String(match));
      b.setAttribute('aria-expanded',String(match));
      if(match)b.parentElement.append(gallery);
    }
    emptyGallery();
    if(id===null){history.after(gallery);return}
    try{
      let frames=previews.get(id);
      if(!frames){
        gallery.textContent=t('Loading previews…','Cargando vistas previas…');
        ({frames}=await request({op:'preview',id}));
      }
      if(signal.aborted||selected!==id||version!==viewVersion)return;
      if(frames.length===2){
        previews.set(id,frames);
        if(previews.size>24)previews.delete(previews.keys().next().value);
      }
      emptyGallery();
      gallery.style.cssText='display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:12px';
      frames.forEach(([time,data],i)=>{
        const title=document.createElement('p'),img=document.createElement('img');
        title.textContent=(i?t('End','Fin'):t('Start','Inicio'))+' · '+clock(time);
        img.alt=title.textContent;img.style.width='100%';img.src='data:image/jpeg;base64,'+data;
        const link=document.createElement('a');
        link.href='#';
        link.onclick=e=>{e.preventDefault();original(id,i?'end':'start')};
        link.target='_blank';link.rel='noopener noreferrer';link.append(img);
        const card=document.createElement('div');card.append(title,link);gallery.append(card);
      });
    }catch{if(version===viewVersion){emptyGallery();failed()}}
  }
  async function list(){
    const seq=++revision;
    try{
      const {events}=await request({op:'list'});
      if(signal.aborted||seq!==revision)return;
      const ids=new Set(events.map(row=>row[0]));
      for(const id of previews.keys())if(!ids.has(id))previews.delete(id);
      history.after(gallery);history.replaceChildren();
      if(selected!==null&&!events.some(([id])=>id===selected)){selected=null;emptyGallery()}
      notice.textContent=events.length+' / 200 '+t('saved events','eventos guardados');
      for(const [id,start,end] of events){
        const li=document.createElement('li'),button=document.createElement('button');
        button.type='button';button.className='secondary';
        button.textContent=clock(start);
        const duration=document.createElement('span');duration.textContent=(end?Math.round((end-start)/1000+1)+' s':t('Start only','Solo inicio'));
        button.append(duration);button.style.width='100%';button.dataset.eventId=id;
        button.setAttribute('aria-pressed',String(selected===id));
        button.setAttribute('aria-expanded',String(selected===id));
        button.onclick=()=>{
          if(selected===id){view(null);return}
          view(id);button.scrollIntoView({block:'center'});
        };
        const remove=document.createElement('button');
        remove.type='button';remove.className='secondary';
        remove.textContent=t('Delete','Eliminar');
        remove.setAttribute('aria-label',remove.textContent+' '+clock(start));
        remove.onclick=async()=>{
          if(!confirm(t('Delete this event and its photos?','¿Eliminar este evento y sus fotos?')+' '+clock(start)))return;
          remove.disabled=true;
          try{
            await request({op:'delete',id,confirm:'DELETE EVENT'});
            previews.delete(id);
            if(selected===id)view(null);
            await list();
          }catch{remove.disabled=false;failed()}
        };
        li.style.cssText='display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px';
        li.append(button,remove);history.append(li);if(selected===id)li.append(gallery);
      }
    }catch{failed()}
  }
  $('motionRefresh').textContent=t('Refresh gallery','Actualizar galería');
  $('motionRefresh').onclick=list;
  wipe.textContent=t('Clear event gallery','Vaciar galería de eventos');
  wipe.onclick=async()=>{
    if(clearing||!confirm(t('Permanently delete all motion snapshots and events on the Pi? Video recordings stay untouched.','¿Eliminar todos los eventos y fotos de la Pi? Los videos se conservan.')))return;
    clearing=true;update();
    try{
      await request({op:'clear',confirm:'CLEAR EVENTS'});
      previews.clear();
      selected=null;alert.hidden=true;emptyGallery();await list();
    }catch{failed()}finally{clearing=false;update()}
  };
  function notify(id,op,time){
    if(op==='end'){alert.hidden=true;alert.onclick=null;return}
    chime();
    alert.textContent=t('Motion started','Inicio de movimiento')+' · '+new Date(time).toLocaleTimeString();
    alert.hidden=false;
    alert.onclick=()=>{select('Motion');view(id);alert.hidden=true;gallery.scrollIntoView({block:'center'})};
  }
  list();
  const draw=$('motionDraw'),maximum=$('motionMax'),clear=$('motionClear');
  const area=$('motionArea'),sample=$('motionSample'),show=$('motionShow');
  const pen=sample.getContext('2d'),key='reolink.motion.boxes.v1';
  const size=b=>b?b[2]*b[3]:0;
  const valid=b=>Array.isArray(b)&&b.length===4&&b.every(n=>Number.isFinite(n)&&n>=0&&n<=1)
    &&b[0]+b[2]<=1.000001&&b[1]+b[3]<=1.000001&&size(b)>=1/38400;
  let boxesSaved=[null,null],editing=-1,draft=null,start=null,visible=false,hideTimer;
  let minArea,maxArea;
  const ready=()=>boxesSaved.every(valid)&&size(boxesSaved[0])<=size(boxesSaved[1]);
  function render(){
    const v=frame.nextElementSibling;
    sample.hidden=panel.hidden||!visible||v?.tagName!=='VIDEO'||v.readyState<2;
    if(sample.hidden)return;
    sample.width=v.videoWidth;sample.height=v.videoHeight;
    sample.style.pointerEvents=editing<0?'none':'auto';
    for(let i=0;i<2;i++){
      const box=i===editing?draft:boxesSaved[i];
      if(!box)continue;
      const [x,y,w,h]=box.map((a,j)=>a*(j%2?sample.height:sample.width));
      const color=i?'#ffc234':'#35f5dd';
      const scale=Math.max(1,sample.width/Math.max(1,v.clientWidth));
      pen.lineWidth=scale*4;pen.strokeStyle='#101820';pen.strokeRect(x,y,w,h);
      pen.lineWidth=scale*2;pen.strokeStyle=color;pen.strokeRect(x,y,w,h);
      pen.font='bold '+12*scale+'px sans-serif';
      const label=i?'MAX':'MIN',tx=Math.min(x,sample.width-40*scale),ty=Math.max(0,y-18*scale);
      pen.fillStyle=color;pen.fillRect(tx,ty,40*scale,18*scale);
      pen.fillStyle='#101820';pen.fillText(label,tx+4*scale,ty+13*scale);
    }
  }
  function update(){
    minArea=size(boxesSaved[0]);maxArea=size(boxesSaved[1]);
    const locked=saving||clearing||version<0;
    wipe.disabled=locked;
    toggle.disabled=locked||!ready()||editing>=0;
    const pct=b=>b?(size(b)*100).toFixed(2)+'%':'—';
    area.textContent='MIN '+pct(boxesSaved[0])+' · MAX '+pct(boxesSaved[1]);
    $('motionWarning').textContent=editing>=0?t('Drag on live video, then save.','Dibuja en el video en vivo y guarda.'):
      ready()?'':t('Save both sizes before enabling motion detection.','Guarda ambos tamaños para activar la detección.');
    draw.setAttribute('aria-pressed',String(editing===0));maximum.setAttribute('aria-pressed',String(editing===1));
    draw.textContent=editing===0?t('Save minimum','Guardar mínimo'):t('Draw minimum','Dibujar mínimo');
    maximum.textContent=editing===1?t('Save maximum','Guardar máximo'):t('Draw maximum','Dibujar máximo');
    [draw,maximum].forEach((btn,i)=>btn.disabled=locked||enabled||(editing>=0&&(editing!==i||!draft||!!start)));
    clear.disabled=locked||enabled;clear.textContent=editing>=0?t('Cancel','Cancelar'):t('Reset sizes','Restablecer tamaños');
    show.disabled=editing>=0||!boxesSaved.some(Boolean);
    show.textContent=visible?t('Hide min/max boxes','Ocultar cuadros mín./máx.'):t('Show min/max boxes','Mostrar cuadros mín./máx.');
    render();
  }
  function reveal(){
    clearTimeout(hideTimer);visible=true;update();
    if(ready()&&editing<0)hideTimer=setTimeout(()=>{visible=false;update()},120000);
  }
  function edit(i){
    if(enabled||saving||version<0)return;
    if(editing===i){
      if(!draft||start)return;
      if(i===0&&boxesSaved[1]&&size(draft)>maxArea||i===1&&size(draft)<minArea){
        $('motionWarning').textContent=t('Minimum exceeds maximum. Draw again.','El mínimo supera el máximo. Dibuja otra vez.');return;
      }
      const next=boxesSaved.slice();next[i]=draft;save(next,false);return;
    }
    const v=frame.nextElementSibling;
    if(v?.tagName!=='VIDEO'||v.readyState<2){
      $('motionWarning').textContent=t('Wait for live video.','Espera al video en vivo.');return;
    }
    editing=i;start=draft=null;reveal();
    $('motionStage').scrollIntoView({block:'nearest'});
  }
  draw.onclick=()=>edit(0);maximum.onclick=()=>edit(1);
  show.onclick=()=>{if(visible){visible=false;update()}else reveal()};
  clear.onclick=()=>{
    if(editing<0){save([null,null],false);visible=false}
    start=draft=null;editing=-1;update();
  };
  function point(e){
    const r=sample.getBoundingClientRect();
    return [Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),Math.min(1,Math.max(0,(e.clientY-r.top)/r.height))];
  }
  sample.onpointerdown=e=>{
    if(editing<0||!e.isPrimary)return;
    sample.setPointerCapture(e.pointerId);start=point(e);draft=null;update();
  };
  sample.onpointermove=e=>{
    if(!start||!e.isPrimary)return;
    const [x,y]=point(e),[a,b]=start;
    draft=[Math.min(a,x),Math.min(b,y),Math.abs(a-x),Math.abs(b-y)];
    render();area.textContent=(100*size(draft)).toFixed(2)+'%';
  };
  sample.onpointerup=e=>{
    if(!start||!e.isPrimary)return;
    sample.onpointermove(e);start=null;if(!valid(draft))draft=null;update();
  };
  sample.onpointercancel=()=>{start=draft=null;update()};
  sample.redraw=render;
  signal.addEventListener('abort',()=>{clearTimeout(hideTimer);sample.hidden=true;sample.redraw=null},{once:true});
  const overlay=$('motionLive'),brush=overlay.getContext('2d');
  let known=null,pollTimer,lastState;
  const messages={
    off:t('Detection off','Detección desactivada'),
    connecting:t('Connecting to camera…','Conectando con la cámara…'),
    watching:t('Pi monitoring · 5 samples/s · continues offline','Pi vigilando · 5 muestras/s · sin navegador'),
    retrying:t('Camera unavailable · retrying','Cámara no disponible · reintentando'),
    full:t('Gallery full · clear events to resume','Galería llena · borra los eventos para continuar')
  };
  function paint(boxes){
    overlay.hidden=!boxes.length||frame.nextElementSibling?.tagName!=='VIDEO';
    brush.clearRect(0,0,960,360);
    for(const [x,y,r,b] of boxes){
      brush.strokeStyle='#ffde00';brush.lineWidth=3;
      brush.strokeRect(x*3,y*3,(r-x)*3,(b-y)*3);
    }
  }
  function accept(data){
    if(signal.aborted||data.revision<version)return;
    if(!soundSaving&&Number.isInteger(data.soundRevision)&&data.soundRevision>soundVersion)restoreSound(data);
    const changed=data.revision!==version;
    if(changed){
      version=data.revision;boxesSaved=data.boxes;enabled=data.enabled;
      editing=-1;start=draft=null;
    }
    toggle.checked=enabled;
    status.textContent=messages[data.state];
    paint(data.live);
    if(known!==null){
      for(const [id,op,time] of data.alerts){
        if(known.has(id+op))continue;
        notify(id,op,time);
        list().then(()=>{if(!signal.aborted&&selected===id)view(id)});
      }
      if(known.size&&!data.alerts.length)list();
    }
    if(!enabled||!data.alerts.length)alert.hidden=true;
    known=new Set(data.alerts.map(([id,op])=>id+op));
    if(changed||lastState!==data.state)update();
    lastState=data.state;
  }
  async function save(boxes,on){
    if(saving||version<0)return;
    saving=true;update();
    try{
      const data=await request({op:'monitor',revision:version,enabled:on,boxes});
      if(signal.aborted)return;
      accept(data);
      if(!on)reveal();
    }catch{
      if(!signal.aborted){
        version=-1;toggle.checked=enabled;
        notice.textContent=t('Change not confirmed. Reloading Pi settings.','Cambio sin confirmar. Recargando ajustes de la Pi.');
      }
    }finally{saving=false;if(!signal.aborted)update()}
  }
  async function poll(){
    if(signal.aborted)return;
    const began=Date.now();
    try{
      if(!saving&&!document.hidden){
        const data=await request({op:'monitor'});
        if(signal.aborted||saving)return;
        const initial=version<0;
        accept(data);
        if(initial&&data.revision===0){
          let legacy;
          try{legacy=JSON.parse(localStorage.getItem(key))}catch{}
          if(Array.isArray(legacy)&&legacy.length===2&&legacy.every(valid)&&size(legacy[0])<=size(legacy[1]))
            await save(legacy,false);
        }
      }
    }catch{
      if(!signal.aborted){
        status.textContent=t('Pi unavailable · retrying','Pi no disponible · reintentando');
        paint([]);lastState=null;
      }
    }finally{
      if(!signal.aborted)pollTimer=setTimeout(poll,enabled&&lastState?Math.max(25,200-(Date.now()-began)):1000);
    }
  }
  toggle.onchange=()=>save(boxesSaved,toggle.checked);
  update();poll();
  signal.addEventListener('abort',()=>{
    clearTimeout(pollTimer);alert.hidden=overlay.hidden=true;
    sound.onchange=null;audio?.close();
    history.after(gallery);sample.width=0;history.replaceChildren();panel.hidden=true;toggle.onchange=null;emptyGallery();alert.onclick=null;
  },{once:true});
}
function stopCamera(){
  if(!cameraRun)return;
  cameraRun.abort();cameraRun=null;
  $('cameraLogin').reset();
  $('cameraPassword').type='password';
  for(const id of ['cameraLogin','cameraEdit','cameraReload'])$(id).hidden=true;
  $('cameraSignal').textContent='';
  $('cameraFrame').hidden=true;
  $('cameraFrame').removeAttribute('src');
  $('cameraControls').replaceChildren();
}
async function startCamera(edit=false){
  stopCamera();
  cameraRun=new AbortController();
  const {signal}=cameraRun, frame=$('cameraFrame'), status=$('cameraStatus');
  const es=language==='es', t=(en,sp)=>es?sp:en;
  const still=$('previewStill'),state=$('previewState');
  let timeout;
  const offline=()=>{
    if(signal.aborted)return;
    state.hidden=false;still.hidden=true;state.className='';state.removeAttribute('aria-label');
    state.textContent=t('Check camera connection','Revisa la conexión de la cámara');
  };
  function pending(video){
    if(signal.aborted||timeout)return;
    if(video?.videoWidth&&video.readyState>=2){
      still.width=video.videoWidth;still.height=video.videoHeight;
      try{still.getContext('2d').drawImage(video,0,0);still.hidden=false}catch{still.hidden=true}
    }else if(video&&still.width>0)still.hidden=false;
    state.hidden=false;state.textContent='';state.className='loading';
    state.setAttribute('aria-label',t('Connecting','Conectando'));
    timeout=setTimeout(()=>{state.removeAttribute('aria-label');offline()},12000);
  }
  function visibleFrame(){
    clearTimeout(timeout);timeout=null;
    state.hidden=still.hidden=true;state.removeAttribute('aria-label');
  }
  signal.addEventListener('abort',()=>{visibleFrame();still.width=0},{once:true});
  still.width=0;pending();
  const guides=$('motionStage').querySelectorAll('.stitchGuide');
  const hideGuides=()=>guides.forEach(line=>line.hidden=true);
  signal.addEventListener('abort',hideGuides,{once:true});
  let guideState={};
  function paintGuides(){
    if(signal.aborted)return;
    guides.forEach(line=>line.hidden=activeGroup!=='Stitch'||!guideState[line.classList[1]]);
  }
  function addGuides(panel){
    const row=document.createElement('div'),note=document.createElement('span');
    row.className='guideOptions';
    const inputs=[];
    async function sync(change={}){
      inputs.forEach(input=>input.disabled=true);
      try{
        guideState=await api('/api/reolink',{action:'guides',...change});
        note.textContent='';
      }catch{
        note.textContent=t('Could not sync guides. Reload settings.','No se pudieron sincronizar las guías. Recarga los ajustes.');
      }
      inputs.forEach(input=>{
        input.checked=!!guideState[input.name];
        input.disabled=typeof guideState[input.name]!=='boolean';
      });
      paintGuides();
    }
    for(const axis of ['horizontal','vertical']){
      const label=document.createElement('label'),input=document.createElement('input');
      input.type='checkbox';input.name=axis;inputs.push(input);
      input.onchange=()=>sync({axis,enabled:input.checked});
      label.append(input,axis==='horizontal'?t('Horizontal guide','Guía horizontal'):t('Vertical guide','Guía vertical'));
      row.append(label);
    }
    note.setAttribute('role','status');row.append(note);panel.append(row);sync();
  }
  status.textContent='…';
  let profile;
  try{
    profile=await api('/api/reolink',{action:'profile'});
  }catch{
    if(!signal.aborted){
      status.textContent=t('Camera service unavailable.','Servicio de cámara no disponible.');
      $('cameraReload').hidden=false;
    }
    return;
  }
  if(signal.aborted)return;
  if(!profile.ready||edit===true){
    status.textContent='';
    $('cameraLogin').hidden=false;
    $('cameraHostLabel').textContent=t('Camera LAN IP','IP local de la cámara');
    $('cameraHost').value=profile.host;
    $('cameraPinLabel').textContent=t('HTTPS certificate fingerprint (SHA-256)','Huella del certificado HTTPS (SHA-256)');
    $('cameraPin').value=profile.fingerprint;
    $('cameraUserLabel').textContent=t('Camera username','Usuario de la cámara');
    $('cameraUser').value=profile.user;
    $('cameraPasswordLabel').textContent=t('Camera password','Contraseña de la cámara');
    $('cameraPrivacy').textContent=t('Use a trusted network. This saves the login on the Pi without changing the camera password.',
      'Usa una red de confianza. Se guarda el acceso en la Pi sin cambiar la contraseña de la cámara.');
    const pass=$('cameraPassword'), toggle=$('cameraReveal'), save=$('cameraSave');
    function reveal(show){
      pass.type=show?'text':'password';
      toggle.textContent=show?t('Hide password','Ocultar contraseña'):t('Show password','Mostrar contraseña');
      toggle.setAttribute('aria-pressed',String(show));
    }
    reveal(false);
    toggle.onclick=()=>reveal(pass.type==='password');
    $('cameraCancel').hidden=!profile.ready;
    $('cameraCancel').textContent=t('Cancel','Cancelar');
    $('cameraCancel').onclick=()=>startCamera();
    save.textContent=t('Sign in and save','Iniciar sesión y guardar');
    save.disabled=false;
    $('cameraLogin').onsubmit=async event=>{
      event.preventDefault();
      if(save.disabled||signal.aborted)return;
      save.disabled=true;reveal(false);
      status.textContent=t('Checking camera login…','Verificando acceso…');
      try{
        await api('/api/reolink',{action:'login',host:$('cameraHost').value.trim(),
          fingerprint:$('cameraPin').value.trim(),user:$('cameraUser').value.trim(),password:pass.value});
        if(!signal.aborted)startCamera();
      }catch{
        if(!signal.aborted){
          status.textContent=t('Could not confirm login. Check the camera address, certificate and credentials.',
            'No se pudo confirmar el acceso. Verifica la dirección, el certificado y las credenciales.');
          save.disabled=false;
        }
      }
    };
    return;
  }
  $('cameraReload').hidden=false;
  $('cameraEdit').hidden=false;
  $('cameraEdit').textContent=t('Change camera login','Cambiar acceso a la cámara');
  $('cameraEdit').onclick=()=>startCamera(true);

  async function live(){
    if(signal.aborted||document.hidden)return;
    const run=new AbortController();
    const stop=()=>run.abort();
    signal.addEventListener('abort',stop);
    document.addEventListener('visibilitychange',stop);
    const video=document.createElement('video');
    video.style.cssText=frame.style.cssText;
    video.muted=true;video.playsInline=true;video.autoplay=true;
    frame.after(video);
    let url,shown=false;
    try{
      const media=new MediaSource();
      const wait=(obj,type)=>new Promise((resolve,reject)=>{
        const done=e=>{
          obj.removeEventListener(type,done);
          obj.removeEventListener('error',done);
          run.signal.removeEventListener('abort',done);
          e?.type===type?resolve():reject(Error());
        };
        obj.addEventListener(type,done);
        obj.addEventListener('error',done);
        run.signal.addEventListener('abort',done);
        if(run.signal.aborted)done();
      });
      video.onerror=stop;const opened=wait(media,'sourceopen');
      video.src=url=URL.createObjectURL(media);
      await opened;
      const buffer=media.addSourceBuffer('video/mp4; codecs="avc1.640033"');
      video.onerror=stop;
      let lastTime=-1,advancedAt=0;
      const remember=setInterval(()=>{
        if(!shown||run.signal.aborted)return;
        if(video.currentTime===lastTime||video.readyState<2||!video.videoWidth){
          if(performance.now()-advancedAt>=2000)pending(video);
          return;
        }
        lastTime=video.currentTime;
        advancedAt=performance.now();
        if(!state.hidden)visibleFrame();
        if(still.width!==video.videoWidth||still.height!==video.videoHeight){
          still.width=video.videoWidth;still.height=video.videoHeight;
        }
        still.getContext('2d').drawImage(video,0,0);
      },250);
      run.signal.addEventListener('abort',()=>clearInterval(remember),{once:true});
      video.onplaying=()=>{
        if(run.signal.aborted)return;
        if(shown)return;
        advancedAt=performance.now();
        visibleFrame();
        shown=true;
        if(video.videoWidth&&video.videoHeight){
          const stage=$('motionStage');
          stage.style.aspectRatio=video.videoWidth+' / '+video.videoHeight;
          stage.style.maxWidth=(38*video.videoWidth/video.videoHeight)+'vh';
        }
        $('motionSample').redraw?.();
        $('cameraSignal').textContent=t('Live','En vivo');
      };
      const r=await fetch('/api/reolink/live',{method:'POST',body:'{}',signal:run.signal,cache:'no-store',
        headers:{'Content-Type':'application/json','X-Scoreboard-Request':'1','X-Scoreboard-CSRF':csrfToken}});
      if(r.status===401)return lock();
      if(!r.ok)throw Error();
      const reader=r.body.getReader();
      while(!run.signal.aborted){
        const {value,done}=await reader.read();
        if(done)throw Error();
        buffer.appendBuffer(value);
        await wait(buffer,'updateend');
        if(buffer.buffered.length){
          const end=buffer.buffered.end(buffer.buffered.length-1);
          if(end-video.currentTime>1.2)video.currentTime=end-0.35;
          if(video.currentTime-buffer.buffered.start(0)>15){
            buffer.remove(0,video.currentTime-6);
            await wait(buffer,'updateend');
          }
        }
      }
    }catch{
      if(!signal.aborted&&!document.hidden)$('cameraSignal').textContent=t('Retrying','Reintentando');
    }finally{
      stop();signal.removeEventListener('abort',stop);
      document.removeEventListener('visibilitychange',stop);
      if(shown)pending(video);
      video.remove();$('motionSample').hidden=true;video.removeAttribute('src');video.load();
      if(url)URL.revokeObjectURL(url);
      if(!signal.aborted){
        if(document.hidden)document.addEventListener('visibilitychange',live,{once:true,signal});
        else if(shown)setTimeout(live,1000);
        else snapshot();
      }
    }
  }
  async function snapshot(){
    if(signal.aborted)return;
    if(!document.hidden){
      try{
        const r=await fetch('/api/reolink/snapshot',{method:'POST',body:'{}',signal,cache:'no-store',
          headers:{'Content-Type':'application/json','X-Scoreboard-Request':'1','X-Scoreboard-CSRF':csrfToken}});
        if(signal.aborted)return;
        if(r.status===401)return lock();
        if(!r.ok)throw Error();
        const reader=new FileReader();
        reader.onload=()=>{if(!signal.aborted){visibleFrame();frame.src=reader.result;frame.hidden=false;$('cameraSignal').textContent=t('Snapshots','Fotos')}};
        reader.readAsDataURL(await r.blob());
      }catch{
        if(signal.aborted)return;
        frame.hidden=true;
        $('cameraSignal').textContent=t('Retrying','Reintentando');
      }
    }
    if(!signal.aborted)setTimeout(()=>{if(!signal.aborted){frame.hidden=true;if(document.hidden)document.addEventListener('visibilitychange',live,{once:true,signal});else live()}},2500);
  }

  const names={Isp:t('Day and Night','Día y noche'),dayNight:t('Color mode','Modo de color'),mode:t('Spotlight mode','Modo del foco'),Image:t('Image','Imagen'),WhiteLed:t('Spotlight','Foco'),IrLights:t('Infrared','Infrarrojos'),
    Stitch:t('Stitching','Unión de imágenes'),Storage:'SD',state:t('Light','Luz'),bright:t('Brightness','Brillo'),
    contrast:t('Contrast','Contraste'),hue:t('Hue','Tono'),saturation:t('Saturation','Saturación'),
    sharpen:t('Sharpness','Nitidez'),distance:t('Distance (m)','Distancia (m)'),stitchXMove:'Horizontal (px)',
    stitchYMove:'Vertical (px)',Start:t('Schedule start','Inicio del horario'),End:t('Schedule end','Fin del horario')};
  const lighting={};
  function syncLighting(){
    const {Isp,IrLights}=lighting;
    if(IrLights){
      const auto=IrLights.input.querySelector('option[value="Auto"]');
      auto.disabled=!['Auto','Black&White'].includes(Isp?.fields.dayNight[0]);
    }
    if(Isp)for(const option of Isp.input.options){
      option.disabled=option.value==='Color'&&IrLights?.fields.state[0]!=='Off';
    }
  }
  function addPresets(panel,stitch){
    const form=document.createElement('form');
    form.id='stitchPresets';
    const heading=document.createElement('h3'),hint=document.createElement('p'),message=document.createElement('p');
    heading.textContent=t('Calibration presets','Perfiles de calibración');
    hint.textContent=t('Measure from the ground to the lens center. Level is 0°. Adjust the tripod by hand.','Mide desde el suelo hasta el centro del objetivo. Horizontal equivale a 0°. Ajusta el trípode a mano.');
    message.setAttribute('role','status');
    form.append(heading,hint);
    function control(title,input){
      const label=document.createElement('label');
      label.append(title,input);form.append(label);return input;
    }
    const list=control(t('Saved setups','Perfiles guardados'),document.createElement('select'));
    const apply=document.createElement('button');
    apply.type='button';apply.textContent=t('Apply to camera','Aplicar a la cámara');
    form.append(apply);
    const summary=document.createElement('p');form.append(summary);
    const name=control(t('Preset name','Nombre del perfil'),document.createElement('input'));
    name.maxLength=64;name.required=true;
    function measurement(label){
      return control(label,Object.assign(document.createElement('input'),{type:'number',required:true,step:'any',min:'0',inputMode:'decimal'}));
    }
    const height=measurement(t('Lens height (m)','Altura del objetivo (m)'));
    const tilt=measurement(t('Downward tilt (°)','Inclinación hacia abajo (°)'));
    tilt.max='90';
    const save=document.createElement('button');
    save.type='submit';save.textContent=t('Save current calibration','Guardar calibración actual');
    form.append(save,message);panel.append(form);
    let presets=[];
    const selected=()=>presets[list.selectedIndex-1];
    list.onchange=()=>{
      const p=selected();
      apply.disabled=!p;
      name.value=p?.name??'';height.value=p?.height??'';tilt.value=p?.tilt??'';
      message.textContent='';
      summary.textContent=p?p.values.distance+' m · X '+p.values.stitchXMove+' px · Y '+p.values.stitchYMove+' px':'';
    };
    apply.onclick=()=>{
      const p=selected();
      if(!p)return;
      list.onchange();
      stitch.restore(p.values);
    };
    async function refresh(body={}){
      save.disabled=list.disabled=apply.disabled=true;
      try{
        const result=await api('/api/reolink',{action:'presets',...body});
        presets=result.presets;
        list.replaceChildren(new Option(t('New preset','Nuevo perfil'),''),...presets.map(p=>new Option(p.name,p.name)));
        list.value=body.name||'';list.onchange();
        if(body.name)message.textContent=t('Preset saved on the Pi.','Perfil guardado en la Pi.');
      }catch{
        message.textContent=t('Could not sync presets. Check camera settings and retry.','No se sincronizaron los perfiles. Revisa los ajustes e inténtalo de nuevo.');
      }finally{save.disabled=list.disabled=false;apply.disabled=!selected()}
    }
    form.onsubmit=e=>{
      e.preventDefault();
      const key=name.value.trim();
      if(!key||!(height.valueAsNumber>0)){
        message.textContent=t('Enter a name and a height above zero.','Indica un nombre y una altura mayor que cero.');return;
      }
      const overwrite=presets.some(p=>p.name===key);
      if(overwrite&&!confirm(t('Replace this saved preset?','¿Reemplazar este perfil?')))return;
      refresh({op:'save',name:key,height:height.valueAsNumber,tilt:tilt.valueAsNumber,values:stitch.values(),overwrite});
    };
    refresh();
  }
  function addRecording(panel){
    const row=document.createElement('div'),label=document.createElement('label');
    const input=document.createElement('input'),note=document.createElement('span');
    row.className='guideOptions';
    note.setAttribute('role','status');
    input.type='checkbox';
    label.append(input,t('Record to camera SD card 24/7','Grabar en la tarjeta SD de la cámara 24/7'));
    row.append(label,note);panel.append(row);
    async function sync(change={}){
      input.disabled=true;
      note.textContent=t('Checking camera…','Consultando la cámara…');
      try{
        const {mode}=await api('/api/reolink',{action:'recording',...change});
        if(!['off','always','custom'].includes(mode))throw Error();
        input.checked=mode==='always';input.indeterminate=mode==='custom';
        note.textContent=mode==='custom'?t('Custom schedule. Turning this on replaces the timer with every hour.','Horario personalizado. Activar sustituye el horario por todas las horas.'):
          mode==='always'?t('Continuous recording enabled','Grabación continua activada'):t('Camera recording off','Grabación de la cámara desactivada');
        if('enabled' in change&&mode!==(change.enabled?'always':'off')){
          note.textContent=t('Change rejected. Showing camera settings.','Cambio rechazado. Se muestra el ajuste de la cámara.');
        }
        input.disabled=false;
      }catch{
        input.indeterminate=true;
        note.textContent=t('Recording status unavailable. Reload settings.','Estado de grabación no disponible. Recarga los ajustes.');
      }
    }
    input.onchange=()=>sync({enabled:input.checked});
    sync();
  }
  function section(action,fields){
    const form=document.createElement('form'), title=document.createElement('h3');
    title.textContent=names[action];form.append(title);
    const save=document.createElement('button');
    save.textContent=t('Apply','Aplicar');
    const inputs={};
    if(action==='Storage'){
      const mb=n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0')+' MB';
      title.textContent+=' · '+mb(fields.capacity)+' · ID '+(fields.id??'—');
      const info=document.createElement('p');
      info.textContent=t('Reolink camera SD card only. Pi recordings are separate.',
        'Solo tarjeta SD de Reolink. Las grabaciones de la Pi están separadas.');
      form.append(info);
      if(fields.free!=null&&fields.capacity>0){
        const meter=document.createElement('progress'), summary=document.createElement('p');
        meter.max=fields.capacity;meter.value=fields.used;
        meter.style.width='100%';
        summary.textContent=mb(fields.used)+' '+t('used','usados')+' · '+mb(fields.free)+' '+t('free','libres');
        form.append(meter,summary);
      }
      if(!fields.formatAllowed){
        const note=document.createElement('p');
        note.textContent=fields.mounted?t('Formatting disabled until camera storage ID is verified.','Verifica el ID de almacenamiento para habilitar el formateo.'):t('Card not mounted.','Tarjeta sin montar.');
        form.append(note);return form;
      }
      save.textContent=t('Format camera SD card','Formatear tarjeta SD de la cámara');
      save.className='danger';
    }else{
      for(const [key,[value,min,max]] of Object.entries(fields)){
        const label=document.createElement('label');
        label.textContent=names[key];
        const input=document.createElement(['state','mode','dayNight'].includes(key)?'select':'input');
        if(key==='dayNight'){
          for(const option of min)input.add(new Option(option==='Black&White'?t('Black & White','Blanco y negro'):option,option));
        }else if(key==='mode'){
          const opts={On:t('On now','Encender ahora'),Off:t('Off','Apagado'),Timer:t('Timer mode','Temporizador'),Other:t('Current mode','Modo actual')};
          for(const k of new Set([value,...min])){
            if(k==='Smart'&&value!==k)continue;
            const option=new Option(opts[k]||opts.Other,k);
            option.disabled=k==='Other'||k==='Smart';
            input.add(option);
          }
        }else if(key==='state'){
          input.add(new Option(t('Off','Apagada'),action==='IrLights'?'Off':'0'));
          input.add(new Option(action==='IrLights'?'Auto':t('On','Encendida'),action==='IrLights'?'Auto':'1'));
        }else if(min===undefined)input.type='time';
        else Object.assign(input,{type:'number',min,max,step:key==='distance'?'any':1});
        if(key==='bright'&&action==='WhiteLed'){
          input.type='range';
          const out=document.createElement('output');
          label.append(' ',out);
          input.oninput=()=>{out.textContent=input.value+'%'};
          out.textContent=value+'%';
        }
        input.value=value;input.required=true;
        inputs[key]=input;
        if(action==='IrLights'||action==='Isp')lighting[action]={input,fields};
        if(input.type==='number'){
          input.readOnly=true;
          input.style.minWidth='0';input.style.textAlign='center';
          input.setAttribute('aria-label',names[key]);
          const group=document.createElement('div'), row=document.createElement('div');
          group.append(label.textContent,row);
          Object.assign(row.style,{display:'grid',gridTemplateColumns:'44px minmax(0,90px) 44px',gap:'6px'});
          const arrow=(direction)=>{
            const button=document.createElement('button');
            button.type='button';button.className='secondary';
            button.textContent=direction>0?'▲':'▼';
            button.style.padding='0';
            button.setAttribute('aria-label',(direction>0?t('Increase','Aumentar'):t('Decrease','Disminuir'))+' '+names[key]);
            button.onclick=()=>{
              const old=Number(input.value);
              const next=Math.min(max,Math.max(min,Number((old+direction*(key==='distance'?0.1:1)).toFixed(6))));
              if(old===next)return;
              input.value=next;
              sync();
              input.dispatchEvent(new Event('change',{bubbles:true}));
            };
            return button;
          };
          const down=arrow(-1),up=arrow(1);
          function sync(){down.disabled=Number(input.value)<=min;up.disabled=Number(input.value)>=max}
          input.onkeydown=e=>{
            if(['ArrowUp','ArrowDown'].includes(e.key)){
              e.preventDefault();
              (e.key==='ArrowUp'?up:down).click();
            }
          };
          input.syncButtons=sync;
          sync();row.append(down,input,up);form.append(group);
        }else{label.append(input);form.append(label)}
      }
    }
    if(inputs.mode&&inputs.Start){
      inputs.mode.onchange=()=>{
        for(const input of [inputs.Start,inputs.End]){
          input.disabled=inputs.mode.value!=='Timer';
          input.parentElement.hidden=input.disabled;
        }
      };
      inputs.mode.onchange();
    }
    const timer=()=>inputs.mode?.value==='Timer';
    const updateButton=()=>{save.hidden=action!=='Storage'&&!timer()};
    updateButton();
    if(action==='Isp'){
      const hint=document.createElement('small');
      hint.textContent=t('Select Auto or Black & White here to enable infrared Auto. Turn infrared off to choose Color.','Elige Auto o Blanco y negro aquí para habilitar infrarrojos en Auto. Apaga los infrarrojos para elegir Color.');
      form.append(hint);
    }
    form.append(save);
    let busy=false;
    async function refreshAfterFormat(body){
      const progress=document.createElement('p');
      progress.setAttribute('role','status');
      form.querySelector('progress')?.nextElementSibling?.remove();
      form.querySelector('progress')?.remove();
      form.insertBefore(progress,save);
      progress.textContent=t('Sending format request…','Enviando solicitud de formateo…');
      let accepted=false;
      try{
        // Send only once. A camera reboot can close the connection before the reply.
        const response=await fetch('/api/reolink',{method:'POST',body:JSON.stringify(body),
          signal:AbortSignal.timeout?.(25000),
          headers:{'Content-Type':'application/json','X-Scoreboard-Request':'1','X-Scoreboard-CSRF':csrfToken}});
        accepted=response.ok&&(await response.json()).requested===true;
      }catch{}
      if(signal.aborted)return;
      status.textContent='';
      progress.textContent=accepted?t('Waiting for the camera to restart and mount the card…','Esperando el reinicio de la cámara y el montaje de la tarjeta…'):
        t('No confirmation yet. Checking the card automatically…','Sin confirmación. Comprobando la tarjeta automáticamente…');
      const started=Date.now();
      let interrupted=false,stable=0;
      while(!signal.aborted&&Date.now()-started<180000){
        await new Promise(resolve=>setTimeout(resolve,5000));
        if(signal.aborted)return;
        let card;
        try{card=(await api('/api/reolink',{action:'read'})).Storage}catch{}
        if(signal.aborted)return;
        if(!card?.mounted||card.free==null||card.id!==fields.id){
          interrupted=true;stable=0;continue;
        }
        if(!interrupted&&card.used>=fields.used&&Date.now()-started<60000)continue;
        if(++stable<2)continue;
        const fresh=section('Storage',card);
        progress.textContent=t('Storage refreshed. Check the used space below.','Espacio actualizado. Revisa el uso abajo.');
        fresh.querySelector('h3').after(progress);
        form.replaceWith(fresh);
        return;
      }
      progress.textContent=t('Card status unavailable. Reload settings before retrying.','Tarjeta no disponible. Recarga los ajustes antes de reintentar.');
    }
    if(action==='Stitch'){
      form.values=()=>Object.fromEntries(Object.entries(inputs).map(([k,input])=>[k,Number(input.value)]));
      form.restore=values=>{
        if(busy||signal.aborted)return;
        if(Object.entries(values).some(([k,n])=>!inputs[k]||n<fields[k][1]||n>fields[k][2])){
          status.textContent=t('Preset outside camera limits.','Perfil fuera de los límites de la cámara.');return;
        }
        for(const [key,n] of Object.entries(values)){
          inputs[key].value=n;inputs[key].syncButtons();
        }
        form.requestSubmit();
      };
    }
    form.onchange=()=>{
      updateButton();
      if(action!=='Storage'&&!timer())form.requestSubmit();
    };
    form.onsubmit=async e=>{
      e.preventDefault();
      if(busy||signal.aborted)return;
      let body;
      if(action==='Storage'){
        if(prompt(t('Erase ALL recordings on the camera SD card? Type FORMAT to continue.','¿Borrar TODAS las grabaciones de la tarjeta SD de la cámara? Escribe FORMAT para continuar.'))!=='FORMAT')return;
        body={action:'format',confirm:'FORMAT'};
      }else{
        if(inputs.mode?.value==='Timer'&&inputs.Start.value===inputs.End.value){
          status.textContent=t('Choose different start and end times.','Elige horas diferentes.');return;
        }
        const changes={};
        for(const [key,input] of Object.entries(inputs)){
          if(input.disabled||input.value===String(fields[key][0])||(['number','range'].includes(input.type)&&Number(input.value)===fields[key][0]))continue;
          changes[key]=key==='dayNight'||key==='mode'||input.type==='time'||action==='IrLights'?input.value:Number(input.value);
        }
        if(!Object.keys(changes).length)return;
        body={action,changes};
      }
      const linked=action==='IrLights'||action==='Isp';
      if(linked)for(const control of Object.values(lighting))control.input.disabled=true;
      busy=true;
      save.disabled=true;status.textContent='…';
      try{
        if(action==='Storage')return await refreshAfterFormat(body);
        let result=await api('/api/reolink',body);
        if(action==='WhiteLed'&&body.changes.mode && result.mode?.[0]!==body.changes.mode&&!signal.aborted){
          await new Promise(resolve=>setTimeout(resolve,950));
          if(signal.aborted)return;
          result=(await api('/api/reolink',{action:'read'})).WhiteLed;
        }
        if(signal.aborted)return;
        for(const [key,value] of Object.entries(body.changes)){
          fields[key][0]=result[key][0];
          if(String(result[key][0])!==String(value)){
            status.textContent=t('Camera did not confirm this value. Reload to check.','La cámara no confirmó el valor. Recarga para verificar.');
            return;
          }
        }
        status.textContent=t('Saved','Guardado');
        busy=false;save.disabled=false;
        if(!timer())queueMicrotask(()=>form.requestSubmit());
      }catch{if(!signal.aborted)status.textContent=t('Change unconfirmed. Reload before retrying.','Cambio sin confirmar. Recarga antes de reintentar.')}
      finally{
        if(linked){
          for(const control of Object.values(lighting)){
            control.input.disabled=false;
            control.input.value=(control.fields.dayNight||control.fields.state)[0];
          }
          syncLighting();
        }
        if(action!=='Storage'&&busy){busy=false;save.disabled=false}}
    };
    return form;
  }
  status.textContent='…';
  {
    const blanks={
      Display:[names.bright,names.contrast,names.saturation,names.hue,names.sharpen],
      Light:[names.dayNight,names.mode,names.IrLights,names.bright],
      Stitch:[names.distance,names.stitchXMove,names.stitchYMove,t('Horizontal guide','Guía horizontal'),t('Vertical guide','Guía vertical'),t('Presets','Preajustes'),t('Lens height','Altura de lente'),t('Downward tilt','Inclinación')],
      Storage:[t('SD card','Tarjeta SD'),t('Record to camera SD card 24/7','Grabar en SD 24/7'),t('Format SD card','Formatear tarjeta SD')]
    };
    const bar=document.createElement('div'), panels=[];
    bar.className='actions';
    const menus={Motion:[t('Motion','Movimiento')],Display:[t('Display','Pantalla'),'Image'],
      Light:[t('Light','Luz'),'WhiteLed','IrLights','Isp'],Stitch:[names.Stitch,'Stitch'],
      Storage:[t('Storage','Almacenamiento'),'Storage']};
    const root=$('cameraControls');
    root.replaceChildren(bar);
    let clockRequest=0;
    function addClockSync(panel,disabled){
      const sync=document.createElement('button'),result=document.createElement('output');
      const row=document.createElement('div');
      row.className='actions';
      sync.type='button';sync.className='secondary';sync.disabled=disabled;
      sync.textContent=t('Sync time from Pi','Sincronizar hora con la Pi');
      result.hidden=true;
      sync.onclick=async()=>{
        result.hidden=false;
        sync.disabled=true;
        result.textContent=t('Synchronizing…','Sincronizando…');
        try{
          const {difference}=await api('/api/reolink',{action:'syncClock'});
          if(!Number.isFinite(difference))throw Error();
          result.textContent=(Math.abs(difference)<=1?t('Synchronized. ','Sincronizado. '):'')+
            t('Camera minus Pi','Cámara menos Pi')+' '+difference+' s';
        }catch{
          result.textContent=t('Could not verify camera time. Check Motion.','No se pudo verificar la hora. Revisa Movimiento.');
        }finally{sync.disabled=false}
      };
      row.append(sync,result);panel.append(row);
    }
    async function clocks(){
      const request=++clockRequest;
      const area=$('motionClocks');
      const fields=[t('Pi timestamp','Fecha y hora de la Pi'),t('Reolink timestamp','Fecha y hora de Reolink'),t('Difference','Diferencia')].map(label=>{
        const wrap=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');
        dt.textContent=label;dt.style.cssText='font-size:13px;color:var(--muted);font-weight:600';
        dd.style.cssText='margin:5px 0 0;font-size:15px;font-weight:600';dd.textContent='…';
        wrap.append(dt,dd);return wrap;
      });
      area.replaceChildren(...fields);
      const data=await api('/api/reolink',{action:'clock'}).catch(()=>({}));
      if(signal.aborted||request!==clockRequest)return;
      const d=data.difference;
      const values=[data.pi,data.camera,Number.isFinite(d)?(d>0?'+':'')+d+' s':null];
      fields.forEach((wrap,i)=>wrap.lastChild.textContent=values[i]||'—');
    }
    function select(key){
      if(key==='Motion'&&($('cameraMotion').hidden||!$('motionClocks').childElementCount))clocks();
      activeGroup=key;
      paintGuides();
      for(const [id,button,panel] of panels){
        panel.hidden=id!==key;if(id==='Motion')$('motionSample').redraw?.();
        button.className=id===key?'':'secondary';
        button.setAttribute('aria-pressed',String(id===key));
      }
    }
    for(const [id,[caption,...keys]] of Object.entries(menus)){
      const panel=id==='Motion'?$('cameraMotion'):document.createElement('div'),button=document.createElement('button');
      button.type='button';button.textContent=caption;button.onclick=()=>select(id);
      bar.append(button);if(id!=='Motion')root.append(panel);else root.after(panel);panels.push([id,button,panel]);
      if(id==='Motion')continue;
      const form=document.createElement('form');
      for(const name of blanks[id]){
        const label=document.createElement('label'),input=document.createElement('input');
        label.textContent=name;input.disabled=true;label.append(input);form.append(label);
      }
      panel.append(form);
      if(id==='Display')addClockSync(panel,true);
    }
    const localControls=[$('motionToggle').closest('label'),$('motionSound').closest('label'),...$('motionDraw').parentElement.querySelectorAll('button')];
    function lockSettings(locked){
      for(const element of localControls){element.inert=locked;element.style.opacity=locked?'.5':''}
    }
    lockSettings(true);
    watchMotion(frame,signal,t,select);
    $('motionClocks').replaceChildren();
    select(activeGroup);
    api('/api/reolink',{action:'read'}).then(data=>{
      if(signal.aborted)return;
      const groups=Object.entries(data).filter(([,fields])=>Object.keys(fields).length);
      if(!groups.length)throw Error();
      lockSettings(false);
      if(document.hidden)document.addEventListener("visibilitychange",live,{once:true,signal});else live();
      for(const [id,,panel] of panels){
      if(id==='Motion')continue;
      const available=menus[id].slice(1).filter(k=>data[k]&&Object.keys(data[k]).length);
      if(!available.length&&id!=='Storage')continue;
      panel.replaceChildren();
      if(id==='Stitch')addGuides(panel);
      if(id==='Storage'&&available.length)addRecording(panel);
      for(const key of available)panel.append(section(key,data[key]));
      if(id==='Display')addClockSync(panel,false);
      if(id==='Stitch')addPresets(panel,panel.querySelector('form'));
      if(id==='Storage'&&!available.length)panel.textContent=t('No accessible SD card.','No hay tarjeta SD accesible.');
    }
    syncLighting();
    select(activeGroup);
    status.textContent=groups.length?'':t('No supported settings.','Sin ajustes compatibles.');
  }).catch(()=>{if(!signal.aborted){visibleFrame();offline();status.textContent=t('Check camera access and reload.','Verifica el acceso y recarga.')}});
  }
}
$('cameraReload').onclick=startCamera;
window.addEventListener('pagehide',stopCamera);

window.reolinkPanel={startCamera,stopCamera};
if(activeView==='reolink'&&setupState?.reolink)startCamera();
})();
