// Browser preview of the same rules as Core/FarmModel.hpp, not a UE runtime.
const TILE=64,W=36,H=34,RW=12,RH=8,DAY=1200;
const DIR=[[0,1],[1,1],[1,0],[1,-1],[0,-1],[-1,-1],[-1,0],[-1,1]];
const TOOLS=['Hoe','Axe','Pickaxe','Sickle','Water','Seed'];
const LABELS=['Enxada','Machado','Picareta','Foice','Regador','Sementes'];
const HIT=['HoeHit','AxeHit','PickHit','SickleHit','WaterHit','SeedHit'];
const HOUSE=[282,54,714,412],FURN=[[75,85,203,178],[492,70,684,147],[278,76,467,144],[100,287,213,370],[505,235,635,326]];
const LEGACY_W=26,LEGACY_H=18,FIELD_LEFT=7,FIELD_TOP=7,FIELD_SIZE=23;
const LEGACY_RES=[[3,8,1],[4,13,1],[21,6,1],[21,10,2],[17,14,2],[8,14,3],[5,10,3],[20,13,3]];
const RES=[[3,8,1],[4,13,1],[21,6,1],[31,10,2],[31,22,2],[8,31,3],[5,10,3],[32,13,3]];
const clamp=(n,min,max)=>Math.max(min,Math.min(max,n)),dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const center=(x,y)=>({x:x*64+32,y:y*64+32}),cell=p=>[Math.floor(p.x/64),Math.floor(p.y/64)];
const rect=(r,p,d)=>p.x>=r[0]-d&&p.x<=r[2]+d&&p.y>=r[1]-d&&p.y<=r[3]+d;
class Farm {
  constructor(){
    this.ground=[];this.feet={x:800,y:480};this.facing=0;this.day=1;this.clock=0;this.selected=0;this.inside=false;this.moving=false;this.steps=0;this.swing=null;this.door=0;this.doorT=0;this.message='Bem-vindo à Fazenda do Cerrado!';
    this.inv={seeds:24,wood:0,stone:0,fiber:0,crops:0,coins:0};
    for(let y=0;y<H;y++)for(let x=0;x<W;x++){
      let soil=0,grass=0;
      [[0,0],[1,0],[1,1],[0,1]].forEach(([dx,dy],i)=>{let px=x+dx,py=y+dy,dxField=Math.max(FIELD_LEFT-px,px-(FIELD_LEFT+FIELD_SIZE),0),dyField=Math.max(FIELD_TOP-py,py-(FIELD_TOP+FIELD_SIZE),0);
        if(dxField===0&&dyField===0)soil|=1<<i;else if(Math.hypot(dxField,dyField)>2&&!(Math.abs(py-7)<1.6&&px<13)&&!(px>=4&&px<=11&&py<7))grass|=1<<i;
      });
      this.ground.push({soil,grass,variant:(((Math.imul(x,73856093)^Math.imul(y,19349663))>>>0)%6),cultivated:soil===15,tilled:false,planted:false,wet:false,growth:0,resource:0});
    }
    for(const [x,y,r] of RES){const g=this.at(x,y);g.resource=r;g.cultivated=false}
  }
  at(x,y){return x>=0&&x<W&&y>=0&&y<H?this.ground[y*W+x]:null}
  target(){let [x,y]=cell(this.feet),[dx,dy]=DIR[this.facing];return [x+dx,y+dy]}
  tile(x,y){let g=this.at(x,y);if(g.cultivated)return [0,g.variant*8+2+(g.planted?2:g.tilled?1:0)+(g.wet?3:0)];if(!g.soil&&(g.grass===0||g.grass===15))return [0,g.variant*8+(g.grass===15?1:0)];let m=Math.max(g.soil,g.grass);return [g.soil?2:1,m%4+4*((m>>2)+4*(g.variant%3))]}
  passable(p){if(p.x<20||p.y<(this.inside?72:20)||p.x>(this.inside?RW:W)*64-20||p.y>(this.inside?RH:H)*64-20)return false;
    if(this.inside)return !FURN.some(r=>rect(r,p,10));
    if(rect(HOUSE,p,10))return false;
    let [a,b]=cell(p);for(let y=Math.max(0,b-1);y<Math.min(H,b+2);y++)for(let x=Math.max(0,a-1);x<Math.min(W,a+2);x++){let g=this.at(x,y);if((g.resource===1||g.resource===2)&&dist(p,center(x,y))<(g.resource===1?26:25))return false}return true}
  move(dx,dy,dt){this.moving=false;if(this.swing||this.door||(!dx&&!dy))return;dx=Math.sign(dx);dy=Math.sign(dy);this.facing=DIR.findIndex(d=>d[0]===dx&&d[1]===dy);
    let n=Math.hypot(dx,dy),len=175*clamp(dt,0,.05),old={...this.feet},x=old.x+dx*len/n,y=old.y+dy*len/n;
    if(this.passable({x,y:old.y}))this.feet.x=x;if(this.passable({x:this.feet.x,y}))this.feet.y=y;let d=dist(old,this.feet);this.steps+=d;this.moving=d>.01;
  }
  allowed(tool,x,y){let g=this.at(x,y);if(this.inside||!g)return '';
    if(tool===1)return g.resource===1?'protected-tree':'';if(tool===2)return g.resource===2?'stone':'';if(tool===3)return g.resource===3?'fiber':g.planted&&g.growth>=2?'harvest':'';
    if(!g.cultivated||g.resource)return '';if(tool===0)return !g.planted?'till':'';if(tool===4)return !g.wet?'water':'';if(tool===5)return g.tilled&&!g.planted&&this.inv.seeds?'seed':'';return '';
  }
  use(){if(this.swing||this.door||this.inside)return false;let [x,y]=this.target(),r=this.allowed(this.selected,x,y);
    if(r==='protected-tree'){this.message='Árvore viva: não pode cortar.';return false}
    if(!r){this.message=this.selected===5&&!this.inv.seeds?'Sem sementes.':'Escolha um alvo adequado.';return false}
    this.swing={tool:this.selected,x,y,facing:this.facing,t:0,applied:false};this.moving=false;return true}
  apply(s){const g=this.at(s.x,s.y),r=this.allowed(s.tool,s.x,s.y);
    switch(r){case 'till':g.tilled=true;this.message='Terra cavada.';break;case 'water':g.wet=true;this.message='Solo regado.';break;case 'seed':g.planted=true;g.growth=0;this.inv.seeds--;this.message='Semente plantada.';break;case 'protected-tree':this.message='Árvore viva: não pode cortar.';break;case 'stone':g.resource=0;this.inv.stone+=2;this.message='+2 pedra';break;case 'fiber':g.resource=0;this.inv.fiber++;this.message='+1 fibra';break;case 'harvest':g.planted=false;g.growth=0;g.tilled=true;this.inv.crops++;this.message='+1 colheita';break}
    return r}
  advance(){if(this.swing||this.door)return false;this.day++;this.clock=0;for(const g of this.ground){if(g.planted&&g.wet)g.growth=Math.min(2,g.growth+1);g.wet=false}this.message='Um novo dia começa.';return true}
  interact(){if(this.swing||this.door)return false;const door=this.inside?{x:384,y:443}:{x:500,y:430};
    if(dist(this.feet,door)<=58){this.door=1;this.doorT=0;this.moving=false;return true}
    if(this.inside&&dist(this.feet,{x:139,y:178})<90){this.advance();this.message='Descansou. Um novo dia começa.';return true}
    this.message='Aproxime-se da porta ou da cama.';return false}
  doorFrame(){if(!this.door)return 0;let f=Math.min(3,Math.floor(this.doorT/.10));return this.door===1?f:3-f}
  tick(dt){dt=clamp(dt,0,.25);this.clock+=dt;if(this.clock>=DAY&&!this.swing&&!this.door)this.advance();let events=[];
    let s=this.swing;if(s){s.t+=dt;if(!s.applied&&s.t>=.5){const result=this.apply(s);s.applied=true;if(result&&result!=='protected-tree')events.push(HIT[s.tool])}if(s.t>=.8)this.swing=null}
    if(this.door){this.doorT+=dt;if(this.doorT>=.4){this.doorT=0;if(this.door===1){this.inside=!this.inside;this.feet=this.inside?{x:384,y:443}:{x:500,y:430};this.facing=this.inside?4:0;this.door=2;events.push('DoorSound')}else this.door=0}}
    return events}
  sell(){if(this.swing||this.door)return;this.inv.coins+=this.inv.crops*12;this.inv.crops=0;this.message='Colheita vendida.'}
  buy(){if(this.swing||this.door)return;if(this.inv.coins>=3){this.inv.coins-=3;this.inv.seeds++;this.message='Uma semente comprada.'}else this.message='Faltam moedas.'}
  snapshot(){return {version:2,ground:this.ground,feet:this.feet,facing:this.facing,day:this.day,clock:this.clock,inv:this.inv,inside:this.inside,selected:this.selected}}
  restore(s){
    const legacy=s?.version===1,width=legacy?LEGACY_W:W,height=legacy?LEGACY_H:H;
    if((!legacy&&s?.version!==2)||!Array.isArray(s.ground)||s.ground.length!==width*height||!s.feet||!Number.isFinite(s.feet.x)||!Number.isFinite(s.feet.y)||!Number.isInteger(s.facing)||s.facing<0||s.facing>7||!Number.isInteger(s.day)||s.day<1||!Number.isFinite(s.clock)||s.clock<0||s.clock>=DAY||!Number.isInteger(s.selected)||s.selected<0||s.selected>5||!s.inv||typeof s.inside!=='boolean')return false;
    if(!['seeds','wood','stone','fiber','crops','coins'].every(k=>Number.isSafeInteger(s.inv[k])&&s.inv[k]>=0))return false;
    const copy=new Farm(),resources=legacy?LEGACY_RES:RES;
    for(let y=0;y<height;y++)for(let x=0;x<width;x++){
      const g=s.ground[y*width+x],index=resources.findIndex(([rx,ry])=>rx===x&&ry===y);
      if(!g||!['tilled','planted','wet'].every(k=>typeof g[k]==='boolean')||!Number.isInteger(g.growth)||g.growth<0||g.growth>2||!Number.isInteger(g.resource)||g.resource<0||g.resource>3||g.planted&&!g.tilled||!g.planted&&g.growth)return false;
      const active=g.tilled||g.planted||g.wet||g.growth;
      if(index>=0){
        if(active||(g.resource!==0&&g.resource!==resources[index][2]))return false;
        copy.at(RES[index][0],RES[index][1]).resource=g.resource;
      }else if(g.resource!==0)return false;
      if(active){
        if(legacy&&![[0,0],[1,0],[1,1],[0,1]].every(([dx,dy])=>{
          const px=x+dx,py=y+dy;return Math.hypot((px-13)/6.5,(py-10)/4.3)+Math.sin(px*1.7+py)*.08<1
        }))return false;
        const target=copy.at(x,legacy&&y<FIELD_TOP?FIELD_TOP+FIELD_SIZE-1:y);
        if(!target?.cultivated||index>=0)return false;
        Object.assign(target,{tilled:g.tilled,planted:g.planted,wet:g.wet,growth:g.growth});
      }
    }
    Object.assign(copy,{feet:{...s.feet},facing:s.facing,day:s.day,clock:s.clock,inv:{...s.inv},inside:s.inside,selected:s.selected});
    if(!copy.passable(copy.feet))return false;
    Object.assign(this,copy,{message:legacy?'Partida anterior convertida ao novo terreno.':'Partida retomada.'});return true
  }
}
if(typeof module!=='undefined')module.exports={Farm,DIR,center,W,H};
