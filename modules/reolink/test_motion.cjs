const assert=require("node:assert/strict");
const code=require("fs").readFileSync("modules/reolink/camera.js","utf8");
const {motionCells,nearbyMotion,filterMotionArea}=new Function(code.slice(code.indexOf("function motionCells"),code.indexOf("function watchMotion"))+"return {motionCells,nearbyMotion,filterMotionArea}")();
function frame(x){
  const a=new Uint8Array(320*120);
  if(x!=null)for(let y=48;y<60;y++)a.fill(80,y*320+x,y*320+x+16);
  return a;
}
const dark=frame(),dust=frame();
for(let i=0;i<dust.length;i+=53)dust[i]=180;
assert.equal(motionCells(dark,dust).length,0);
assert.equal(motionCells(dark,frame().fill(100)).length,0);
const first=motionCells(dark,frame(50));
assert(nearbyMotion(first,motionCells(frame(50),frame(58))));
assert(!nearbyMotion(first,motionCells(dark,frame(160))));
assert(!nearbyMotion(first,motionCells(dark,dark)));
console.log('Motion checks passed');

assert(filterMotionArea(first,dark,frame(50),0.004).length);
assert(!filterMotionArea(first,dark,frame(50),0.006).length);
const pair=frame(50).map((x,i)=>x||((i%320>=180&&i%320<196&&i>=48*320&&i<60*320)?80:0));
assert(!filterMotionArea(motionCells(dark,pair),dark,pair,0.006).length);
console.log('Area checks passed');
const boxes=[];
assert(!filterMotionArea(first,dark,frame(50),0,0.004,boxes).length);
assert.equal(boxes.length,0);
assert(filterMotionArea(first,dark,frame(50),0.005,0.005,boxes).length);
assert.deepEqual(boxes,[[50,48,16,12]]);
