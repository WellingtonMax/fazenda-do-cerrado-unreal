const assert=require('node:assert/strict');
const {Farm,center,W,H}=require('../WebPreview/farm.js');
let f=new Farm();assert.equal(f.ground.length,468);assert.equal(f.ground.filter(g=>g.cultivated).length,65);
let x=0,y=0;outer:for(y=1;y<H;y++)for(x=1;x<W;x++)if(f.at(x,y).cultivated&&f.at(x,y-1).cultivated)break outer;
f.feet=center(x,y-1);f.facing=0;
function use(t){f.selected=t;assert(f.use());for(let i=0;i<5;i++)f.tick(.1);assert(f.swing.applied);for(let i=0;i<4;i++)f.tick(.1);assert(!f.swing)}
use(0);assert(f.at(x,y).tilled);use(5);assert.equal(f.inv.seeds,23);use(4);f.advance();use(4);f.advance();assert.equal(f.at(x,y).growth,2);use(3);assert.equal(f.inv.crops,1);f.sell();assert.equal(f.inv.coins,12);f.buy();assert.equal(f.inv.coins,9);
f.feet={x:500,y:430};assert(f.interact());for(let i=0;i<10;i++)f.tick(.1);assert(f.inside&&!f.door);assert(f.interact());for(let i=0;i<10;i++)f.tick(.1);assert(!f.inside&&!f.door);
let s=JSON.parse(JSON.stringify(f.snapshot()));let other=new Farm();assert(other.restore(s));assert.equal(other.inv.coins,9);assert(!other.swing);assert(!other.restore({...s,ground:[]}));
console.log('Browser model: map, farming, inventory, door, persistence PASS');
