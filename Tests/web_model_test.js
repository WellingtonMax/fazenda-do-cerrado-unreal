const assert=require('node:assert/strict');
const {Farm,center,W,H}=require('../WebPreview/farm.js');
let f=new Farm();assert.equal(f.ground.length,1224);assert.equal(f.ground.filter(g=>g.cultivated).length,529);
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const field=x>=7&&x<30&&y>=7&&y<30;assert.equal(f.at(x,y).cultivated,field);
  if(field){assert(f.passable(center(x,y)));assert.equal(f.at(x,y).resource,0)}
}
let x=0,y=0;outer:for(y=1;y<H;y++)for(x=1;x<W;x++)if(f.at(x,y).cultivated&&f.at(x,y-1).cultivated)break outer;
f.feet=center(x,y-1);f.facing=0;
function use(t){f.selected=t;assert(f.use());for(let i=0;i<5;i++)f.tick(.1);assert(f.swing.applied);for(let i=0;i<4;i++)f.tick(.1);assert(!f.swing)}
use(0);assert(f.at(x,y).tilled);use(0);assert.equal(f.inv.seeds,24);use(4);use(0);assert(f.at(x,y).wet);f.advance();use(5);assert.equal(f.inv.seeds,23);f.selected=0;assert(!f.use());use(4);f.advance();use(4);f.advance();assert.equal(f.at(x,y).growth,2);use(3);assert.equal(f.inv.crops,1);f.sell();assert.equal(f.inv.coins,12);f.buy();assert.equal(f.inv.coins,9);
for(const [tx,ty] of [[3,8],[4,13],[21,6]]){
  f.feet=center(tx,ty-1);f.facing=0;f.selected=1;
  const inventory={...f.inv},ground={...f.at(tx,ty)};
  for(let i=0;i<3;i++){
    assert(!f.use());assert(!f.swing);assert.equal(f.message,'Árvore viva: não pode cortar.');
    for(let j=0;j<10;j++)assert.deepEqual(f.tick(.1),[]);
    assert.equal(f.apply({tool:1,x:tx,y:ty}),'protected-tree');
    assert.deepEqual(f.at(tx,ty),ground);assert.deepEqual(f.inv,inventory);assert(!f.passable(center(tx,ty)));
  }
  const restored=new Farm();assert(restored.restore(JSON.parse(JSON.stringify(f.snapshot()))));
  assert.deepEqual(restored.at(tx,ty),ground);assert.deepEqual(restored.inv,inventory);assert(!restored.passable(center(tx,ty)));
}
for(const [tx,ty,t,r] of [[31,10,2,'stone'],[8,31,3,'fiber']]){
  f.feet=center(tx,ty-1);f.facing=0;use(t);assert.equal(f.at(tx,ty).resource,0);assert(f.inv[r]>0);
}
f.feet={x:500,y:430};assert(f.interact());for(let i=0;i<10;i++)f.tick(.1);assert(f.inside&&!f.door);assert(f.interact());for(let i=0;i<10;i++)f.tick(.1);assert(!f.inside&&!f.door);
let s=JSON.parse(JSON.stringify(f.snapshot()));let other=new Farm();assert(other.restore(s));assert.equal(other.inv.coins,9);assert(!other.swing);assert(!other.restore({...s,ground:[]}));
const old={...s,version:1,ground:Array.from({length:26*18},()=>({tilled:false,planted:false,wet:false,growth:0,resource:0}))};
for(const [x,y,r] of [[4,13,1],[21,6,1],[17,14,2],[8,14,3],[5,10,3],[20,13,3]])old.ground[y*26+x].resource=r;
Object.assign(old.ground[6*26+10],{tilled:true,planted:true,wet:true,growth:1});
old.ground[9*26+13].tilled=true;
assert(other.restore(old));assert.equal(other.at(3,8).resource,0);assert(other.at(10,29).planted&&other.at(10,29).wet&&other.at(10,29).growth===1);
assert(other.at(13,9).tilled);assert.equal(other.at(31,10).resource,0);assert.equal(other.at(31,22).resource,2);
assert(other.at(21,10).cultivated);assert.equal(other.snapshot().version,2);assert.equal(other.inv.coins,9);
console.log('Browser model: map, farming, inventory, door, persistence PASS');
