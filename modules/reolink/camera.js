(()=>{
document.querySelector('[data-page="reolink"]').innerHTML=`        <div class="section reolinkSettings">
<style>
.reolinkSettings [hidden]{display:none!important}
.reolinkSettings :is(p:empty,#motionLog:empty){display:none}
.reolinkSettings button{border-radius:9px;min-height:42px}
#cameraSignal:not(:empty){display:inline-block;padding:5px 12px;background:var(--selected);color:var(--accent);border-radius:22px;font-weight:600;font-size:13px}
#motionStage{overflow:hidden;border-radius:12px;box-shadow:0 0 0 1px var(--border)}
#motionStage #motionBanner{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);z-index:2;width:max-content;max-width:94%;min-height:36px;padding:8px 14px;border:0;border-radius:20px;background:#ffda79;color:#241b06;box-shadow:0 2px 10px #0004;font-size:14px;font-weight:600;white-space:normal}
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
#motionToggle{height:21px;min-width:21px;margin:0;accent-color:var(--focus)}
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
          <button type="button" id="cameraEdit" class="secondary" hidden></button>
          <button type="button" hidden id="cameraReload"  class="secondary" data-i18n="cameraReload">Reload settings</button>
          <p id="cameraStatus" role="status"></p>
          <p id="cameraSignal" role="status"></p>
          <div id="motionStage" style="position:sticky;top:0;z-index:1;background:#111;margin:auto;width:100%;max-width:101.33vh">
            <img id="cameraFrame" alt="Reolink" hidden style="width:100%;height:auto;vertical-align:top">
            <canvas id="motionSample" hidden style="position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:crosshair"></canvas>
            <span class="stitchGuide horizontal" hidden></span>
            <span class="stitchGuide vertical" hidden></span>
            <button type="button" hidden id="motionBanner"></button>
          </div>
          <div id="cameraMotion" hidden style="margin:12px 0">
<label><input id="motionToggle" type="checkbox" style="width:auto"> <span id="motionLabel"></span></label>
            <span id="motionStatus" role="status"></span>
            <div><button type="button" class="secondary" id="motionDraw"></button>
            <button type="button" class="secondary" id="motionMax"></button>
            <button type="button" class="secondary" id="motionClear"></button>
            <span id="motionArea"></span>
            <button type="button" class="secondary" id="motionShow"></button>
            <p id="motionWarning" class="warning" role="status"></p></div>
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
let cameraRun=null,activeGroup='Display';
// Compare tiny luminance frames locally. Never request another stream.
function motionCells(previous,current){
  const cells=new Uint8Array(40*15);
  let changed=0;
  for(let y=0;y<120;y++)for(let x=0;x<320;x++){
    const i=y*320+x;
    if(Math.abs(current[i]-previous[i])<22)continue;
    changed++;
    cells[(y>>3)*40+(x>>3)]++;
  }
  // Ignore broad lighting changes and sparse isolated pixels.
  if(changed>current.length*0.30)return [];
  const hits=[];
  for(let y=0;y<14;y++)for(let x=0;x<39;x++){
    const i=y*40+x;
    const block=[cells[i],cells[i+1],cells[i+40],cells[i+41]];
    if(block.filter(n=>n>=7).length>=2&&block.reduce((a,b)=>a+b,0)>=42)hits.push([x,y]);
  }
  return hits;
}
function filterMotionArea(hits,previous,current,minArea,maxArea=1,boxes=[]){
  const pending=new Set(hits.map(([x,y])=>y*40+x)),accepted=[];
  for(const seed of pending){
    pending.delete(seed);
    const group=[seed];
    let left=320,right=-1,top=120,bottom=-1;
    for(const cell of group){
      const x=cell%40,y=Math.floor(cell/40);
      for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++){
        const neighbor=cell+dx+dy*40;
        if(pending.delete(neighbor))group.push(neighbor);
      }
      for(let j=y*8;j<y*8+16;j++)for(let i=x*8;i<x*8+16;i++){
        const k=j*320+i;
        if(Math.abs(current[k]-previous[k])<22)continue;
        left=Math.min(left,i);right=Math.max(right,i);
        top=Math.min(top,j);bottom=Math.max(bottom,j);
      }
    }
    const area=(right-left+1)*(bottom-top+1)/current.length;
    if(area<minArea||area>maxArea)continue;
    boxes.push([left,top,right-left+1,bottom-top+1]);
      for(const cell of group)accepted.push([cell%40,Math.floor(cell/40)]);
  }
  return accepted;
}
function nearbyMotion(last,hits){
  return hits.some(([x,y])=>last.some(([a,b])=>Math.abs(x-a)<=4&&Math.abs(y-b)<=3));
}
function watchMotion(frame,signal,t,select){
  const panel=$('cameraMotion'),toggle=$('motionToggle'),status=$('motionStatus');
  const alert=$('motionBanner'),history=$('motionLog');
  $('motionLabel').textContent=t('Enable motion detection and alerts','Activar detección de movimiento y avisos');
  $('motionTitle').textContent=t('Event gallery','Galería de eventos');
  const canvas=document.createElement('canvas');
  canvas.width=320;canvas.height=120;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  let timer,previous,source,lastTime=-1,last=[],event,first,until=0;
  const gallery=$('motionGallery'),notice=$('motionNotice'),wipe=$('motionClearAll');
  const request=body=>api('/api/reolink/events',body);
  let writes=Promise.resolve(),selected=null,recent=null,revision=0;
  const clock=ms=>new Date(ms).toLocaleString();
  function failed(){
    if(!signal.aborted)notice.textContent=t('Gallery unavailable or full. Check connection and storage.','Galería no disponible o llena. Revisa la conexión y el espacio.');
  }
  async function view(id){
    selected=id;
    for(const b of history.querySelectorAll('button')){
      const match=b.dataset.eventId===String(id);b.setAttribute('aria-pressed',String(match));
      if(match)b.parentElement.append(gallery);
    }
    gallery.replaceChildren();
    try{
      await writes;
      const {frames}=await request({op:'view',id});
      if(signal.aborted||selected!==id)return;
      gallery.replaceChildren();
      gallery.style.cssText='display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:12px';
      frames.forEach(([time,data],i)=>{
        const title=document.createElement('p'),img=document.createElement('img');
        title.textContent=(i?t('End','Fin'):t('Start','Inicio'))+' · '+clock(time);
        img.alt=title.textContent;img.style.width='100%';img.src='data:image/jpeg;base64,'+data;
        const card=document.createElement('div');card.append(title,img);gallery.append(card);
      });
    }catch{failed()}
  }
  async function list(){
    const seq=++revision;
    try{
      const {events}=await request({op:'list'});
      if(signal.aborted||seq!==revision)return;
      history.after(gallery);history.replaceChildren();
      notice.textContent=events.length+' / 200 '+t('saved events','eventos guardados');
      for(const [id,start,end] of events){
        const li=document.createElement('li'),button=document.createElement('button');
        button.type='button';button.className='secondary';
        button.textContent=clock(start);
        const duration=document.createElement('span');duration.textContent=(end?Math.round((end-start)/1000+1)+' s':t('Start only','Solo inicio'));
        button.append(duration);button.style.width='100%';button.dataset.eventId=id;
        button.setAttribute('aria-pressed',String(selected===id));
        button.onclick=()=>{
          view(id);button.scrollIntoView({block:'center'});
        };
        li.append(button);history.append(li);if(selected===id)li.append(gallery);
      }
    }catch{failed()}
  }
  $('motionRefresh').textContent=t('Refresh gallery','Actualizar galería');
  $('motionRefresh').onclick=list;
  wipe.textContent=t('Clear event gallery','Vaciar galería de eventos');
  wipe.onclick=async()=>{
    if(timer||!confirm(t('Permanently delete all motion snapshots and events on the Pi? Video recordings stay untouched.','¿Eliminar todos los eventos y fotos de la Pi? Los videos se conservan.')))return;
    toggle.disabled=wipe.disabled=true;
    try{
      await writes;
      await request({op:'clear',confirm:'CLEAR EVENTS'});
      selected=null;gallery.replaceChildren();await list();
    }catch{failed()}finally{wipe.disabled=false;update()}
  };
  function capture(v,boxes,time){
    const shot=document.createElement('canvas');
    shot.width=960;shot.height=360;
    const brush=shot.getContext('2d');
    brush.drawImage(v,0,0,960,360);
    brush.strokeStyle='#ffde00';brush.lineWidth=3;
    for(const [x,y,w,h] of boxes)brush.strokeRect(x*3,y*3,w*3,h*3);
    return {time,shot};
  }
  function notify(id,op,{time,shot}){
    const jpeg=shot.toDataURL('image/jpeg',0.78).split(',')[1];
    writes=writes.then(()=>request({op,id,time,jpeg})).then(()=>{
      if(signal.aborted)return;
      list();
      if(selected===id)view(id);
    }).catch(failed);
    if(signal.aborted)return;
    alert.textContent=(op==='start'?t('Motion started','Inicio de movimiento'):t('Motion ended','Fin de movimiento'))+' · '+new Date(time).toLocaleTimeString();
    alert.hidden=false;until=Date.now()+10000;
    alert.onclick=()=>{select('Motion');view(id);alert.hidden=true;gallery.scrollIntoView({block:'center'})};
  }
  function finish(){
    if(event&&recent)notify(event,'end',recent);
    event=null;recent=null;
  }
  list();
  const reset=()=>{finish();previous=null;source=null;last=[];event=null;lastTime=-1};
  const draw=$('motionDraw'),maximum=$('motionMax'),clear=$('motionClear');
  const area=$('motionArea'),sample=$('motionSample'),show=$('motionShow');
  const pen=sample.getContext('2d'),key='reolink.motion.boxes.v1';
  const size=b=>b?b[2]*b[3]:0;
  const valid=b=>Array.isArray(b)&&b.length===4&&b.every(n=>Number.isFinite(n)&&n>=0&&n<=1)
    &&b[0]+b[2]<=1.000001&&b[1]+b[3]<=1.000001&&size(b)>=1/38400;
  let boxesSaved=[null,null],editing=-1,draft=null,start=null,visible=false,hideTimer;
  try{
    const saved=JSON.parse(localStorage.getItem(key));
    if(Array.isArray(saved)&&saved.length===2)boxesSaved=saved.map(b=>valid(b)?b:null);
  }catch{}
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
    toggle.disabled=!ready()||editing>=0;
    const pct=b=>b?(size(b)*100).toFixed(2)+'%':'—';
    area.textContent='MIN '+pct(boxesSaved[0])+' · MAX '+pct(boxesSaved[1]);
    $('motionWarning').textContent=editing>=0?t('Drag on live video, then save.','Dibuja en el video en vivo y guarda.'):
      ready()?'':t('Save both sizes before enabling motion detection.','Guarda ambos tamaños para activar la detección.');
    draw.setAttribute('aria-pressed',String(editing===0));maximum.setAttribute('aria-pressed',String(editing===1));
    draw.textContent=editing===0?t('Save minimum','Guardar mínimo'):t('Draw minimum','Dibujar mínimo');
    maximum.textContent=editing===1?t('Save maximum','Guardar máximo'):t('Draw maximum','Dibujar máximo');
    [draw,maximum].forEach((btn,i)=>btn.disabled=!!timer||(editing>=0&&(editing!==i||!draft||!!start)));
    clear.disabled=!!timer;clear.textContent=editing>=0?t('Cancel','Cancelar'):t('Reset sizes','Restablecer tamaños');
    show.disabled=editing>=0||!boxesSaved.some(Boolean);
    show.textContent=visible?t('Hide min/max boxes','Ocultar cuadros mín./máx.'):t('Show min/max boxes','Mostrar cuadros mín./máx.');
    render();
  }
  function reveal(){
    clearTimeout(hideTimer);visible=true;update();
    if(ready()&&editing<0)hideTimer=setTimeout(()=>{visible=false;update()},120000);
  }
  function persist(){
    try{localStorage.setItem(key,JSON.stringify(boxesSaved))}catch{}
  }
  function edit(i){
    if(timer)return;
    if(editing===i){
      if(!draft||start)return;
      if(i===0&&boxesSaved[1]&&size(draft)>maxArea||i===1&&size(draft)<minArea){
        $('motionWarning').textContent=t('Minimum exceeds maximum. Draw again.','El mínimo supera el máximo. Dibuja otra vez.');return;
      }
      boxesSaved[i]=draft;editing=-1;draft=null;persist();reveal();return;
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
    if(editing<0){boxesSaved=[null,null];persist();visible=false}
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
  update();
  function tick(){
    const video=frame.nextElementSibling;
    const now=Date.now();
    if(now>=until)alert.hidden=true;
    if(document.hidden||video?.tagName!=='VIDEO'||video.readyState<2||
       video.paused||video.currentTime===lastTime){
      reset();
      status.textContent=t('Paused · waiting for live video','En pausa · esperando video en vivo');
      return;
    }
    if(source!==video||video.currentTime<lastTime||video.currentTime-lastTime>2.5)reset();
    source=video;lastTime=video.currentTime;
    let pixels;
    try{
      ctx.drawImage(video,0,0,320,120);
      pixels=ctx.getImageData(0,0,320,120).data;
    }catch{
      reset();status.textContent=t('Paused · cannot read video','En pausa · no se puede leer el video');return;
    }
    const current=new Uint8Array(38400);
    for(let i=0;i<current.length;i++){
      const k=i*4;
      current[i]=(pixels[k]+2*pixels[k+1]+pixels[k+2])>>2;
    }
    const boxes=[];
    const hits=previous?filterMotionArea(motionCells(previous,current),previous,current,minArea,maxArea,boxes):[];
    previous=current;
    status.textContent=t('Watching · 1 sample/sec','Vigilando · 1 muestra/s');
    if(!hits.length)finish();
    else{
      if(!event&&nearbyMotion(last,hits)){
        event=Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,'0')).join('');
        notify(event,'start',recent);
      }
      recent=capture(video,boxes,now);
    }
    last=hits;
  }
  function stop(){
    clearInterval(timer);timer=null;reset();alert.hidden=true;
    status.textContent=t('Keep this page visible and unlocked.','Mantén esta página visible y la pantalla desbloqueada.');
    toggle.checked=false;wipe.disabled=false;update();
  }
  stop();
  toggle.onchange=()=>{
    if(!toggle.checked||!ready()||editing>=0)return stop();
    wipe.disabled=true;
    timer=setInterval(tick,1000);update();tick();
  };
  document.addEventListener('visibilitychange',reset,{signal});
  signal.addEventListener('abort',()=>{
    history.after(gallery);stop();sample.width=0;history.replaceChildren();panel.hidden=true;toggle.onchange=null;gallery.replaceChildren();alert.onclick=null;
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
      video.onplaying=()=>{shown=true;$('motionStage').style.maxWidth=(38*video.videoWidth/video.videoHeight)+'vh';$('motionSample').redraw?.();$('cameraSignal').textContent=t('Live','En vivo')};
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
      if(!signal.aborted&&!document.hidden)$('cameraSignal').textContent=t('Live view interrupted','Vista en vivo interrumpida');
    }finally{
      stop();signal.removeEventListener('abort',stop);
      document.removeEventListener('visibilitychange',stop);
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
        reader.onload=()=>{if(!signal.aborted){frame.src=reader.result;frame.hidden=false;$('cameraSignal').textContent=t('Snapshots · retrying live video','Fotos · reintentando video en vivo')}};
        reader.readAsDataURL(await r.blob());
      }catch{
        if(signal.aborted)return;
        frame.hidden=true;
        $('cameraSignal').textContent=t('Preview unavailable. Retrying…','Sin imagen. Reintentando…');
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
  api('/api/reolink',{action:'read'}).then(data=>{
    if(signal.aborted)return;
    if(document.hidden)document.addEventListener("visibilitychange",live,{once:true,signal});else live();
    const groups=Object.entries(data).filter(([,fields])=>Object.keys(fields).length);
    const bar=document.createElement('div'), panels=[];
    bar.className='actions';
    const menus={Display:[t('Display','Pantalla'),'Image'],Light:[t('Light','Luz'),'WhiteLed','IrLights','Isp'],
      Stitch:[names.Stitch,'Stitch'],Motion:[t('Motion','Movimiento')],Storage:[t('Storage','Almacenamiento'),'Storage']};
    const root=$('cameraControls');
    root.replaceChildren(bar);
    function select(key){
      activeGroup=key;
      paintGuides();
      for(const [id,button,panel] of panels){
        panel.hidden=id!==key;if(id==='Motion')$('motionSample').redraw?.();
        button.className=id===key?'':'secondary';
        button.setAttribute('aria-pressed',String(id===key));
      }
    }
    for(const [id,[caption,...keys]] of Object.entries(menus)){
      const available=keys.filter(k=>data[k]&&Object.keys(data[k]).length);
      if(!available.length&&id!=='Storage'&&id!=='Motion')continue;
      const panel=id==='Motion'?$('cameraMotion'):document.createElement('div'),button=document.createElement('button');
      button.type='button';button.textContent=caption;button.onclick=()=>select(id);
      bar.append(button);if(id!=='Motion')root.append(panel);else root.after(panel);panels.push([id,button,panel]);
      if(id==='Stitch')addGuides(panel);
      if(id==='Storage'&&available.length)addRecording(panel);
      for(const key of available)panel.append(section(key,data[key]));
      if(id==='Stitch')addPresets(panel,panel.querySelector('form'));
      if(id==='Storage'&&!available.length)panel.textContent=t('No accessible SD card.','No hay tarjeta SD accesible.');
    }
    syncLighting();
    watchMotion(frame,signal,t,select);
    select(panels.some(([id])=>id===activeGroup)?activeGroup:panels[0][0]);
    status.textContent=groups.length?'':t('No supported settings.','Sin ajustes compatibles.');
  }).catch(()=>{if(!signal.aborted)status.textContent=t('Check camera access and reload.','Verifica el acceso y recarga.')});
}
$('cameraReload').onclick=startCamera;
window.addEventListener('pagehide',stopCamera);

window.reolinkPanel={startCamera,stopCamera};
if(activeView==='reolink'&&setupState?.reolink)startCamera();
})();
