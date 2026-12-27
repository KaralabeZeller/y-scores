const assert=require("node:assert/strict");
const code=require("fs").readFileSync(__dirname+"/camera.js","utf8");
const nodes={},timers=[],lines=[];
const $=id=>nodes[id]??={hidden:true,style:{},setAttribute(){},replaceChildren(){},after(){},
  getContext:()=>({clearRect(){},strokeRect(...args){lines.push(args)}})};
const boxes=[[0,0,.1,.1],[0,0,.6,.6]];
let state={revision:0,sound:false,soundRevision:0,boxes:[null,null],enabled:false,state:'off',live:[],alerts:[],busy:false};
async function api(url,body){
  if(body.op==='list')return {events:[['abc',1000,2000]]};
  if(body.op==='preview')return {frames:[[1000,'YQ=='],[2000,'Yg==']]};
  assert.equal(body.op,'monitor');
  if('sound' in body)state={...state,sound:body.sound,soundRevision:body.soundRevision+1};
  if(body.revision!==undefined){
    assert.equal(body.revision,state.revision);
    state={...state,...body,revision:state.revision+1};
  }
  return state;
}
const doc={hidden:false,addEventListener(){},createElement:()=>({children:[],style:{},dataset:{},setAttribute(){},scrollIntoView(){},
  append(...items){this.children.push(...items)}})};
let button,tones=0;
$('motionLog').append=li=>button=li.children[0];
$('motionLog').querySelectorAll=()=>[button];
button=null;
const cards=[];
$('motionGallery').append=c=>cards.push(c);
$('motionGallery').replaceChildren=()=>cards.length=0;
class AudioMock {
  resume(){this.state='running'}
  close(){}
  createOscillator(){return {frequency:{},connect:x=>x,start(){tones++},stop(){}}}
  createGain(){return {connect(){},gain:{setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}}}}
}
const watch=new Function('$','api','document','localStorage','setTimeout','clearTimeout','AudioContext',
  code.slice(code.indexOf('function watchMotion'),code.indexOf('function stopCamera'))+'return watchMotion')(
    $,api,doc,{getItem:()=>JSON.stringify(boxes)},(fn,ms)=>timers.push({fn,ms}),()=>{},AudioMock);
(async()=>{
  const controller=new AbortController();
  watch({nextElementSibling:{tagName:'VIDEO',readyState:2}},controller.signal,a=>a,()=>{});
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepEqual(state.boxes,boxes);
  button.parentElement=doc.createElement();
  button.onclick();
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(cards.length,2);
  for(const card of cards){
    assert.equal(card.children[1].target,'_blank');
    assert.equal(typeof card.children[1].onclick,'function');
  }
  button.onclick();
  assert.equal(cards.length,0);
  $('motionSound').checked=true;
  await $('motionSound').onchange();
  assert.equal(state.sound,true);
  assert.equal(state.enabled,false);
  const toggle=$('motionToggle');
  assert.equal(toggle.disabled,false);
  toggle.checked=true;
  await toggle.onchange();
  assert.equal($('motionClearAll').disabled,false);
  state={...state,state:'watching',live:[[2,3,12,10]],alerts:[[1,'start',Date.now()]]};
  await timers.find(t=>t.ms===1000).fn();
  assert.deepEqual(lines.at(-1),[6,9,30,21]);
  assert.match($('motionBanner').textContent,/Motion started/);
  assert.ok(timers.at(-1).ms<=200);
  assert.equal($('motionBanner').hidden,false);
  state.alerts.push([1,'end',Date.now()]);
  await timers.at(-1).fn();
  assert.equal($('motionBanner').hidden,true);
  assert.equal(tones,1);
  controller.abort();
  const next=new AbortController();
  watch({nextElementSibling:{tagName:'VIDEO',readyState:2}},next.signal,a=>a,()=>{});
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal($('motionSound').checked,true);
  next.abort();
  assert.equal(state.enabled,true);
  assert.equal($('motionLive').hidden,true);
})().catch(error=>{console.error(error);process.exitCode=1});
