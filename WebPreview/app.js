const canvas=document.getElementById('screen'),ctx=canvas.getContext('2d',{alpha:false});
ctx.imageSmoothingEnabled=false;
const images={},sounds={},keys=new Set(),touch=new Map();
const slot='cerrado-web-v1';let farm=new Farm(),muted=false,audioCtx=null,walk=0,lastStep=0,previous=performance.now(),origin={x:0,y:0},lastUi='',dirty=true;
const $=id=>document.getElementById(id);
function unlock(){try{if(!audioCtx)audioCtx=new (window.AudioContext||window.webkitAudioContext)();if(audioCtx.state==='suspended')audioCtx.resume()}catch(_){}}
function play(n){if(muted)return;const src=sounds[n];if(!src)return;try{const a=new Audio(src);a.volume=.6;a.play().catch(()=>{})}catch(_){}}
function select(i){if(!farm.swing&&!farm.door){farm.selected=i;dirty=true}}
function action(a){unlock();switch(a){case 'use':farm.use();break;case 'interact':if(farm.interact()&&farm.door)play('DoorSound');break;case 'advance':farm.advance();break;case 'sell':farm.sell();break;case 'buy':farm.buy();break;case 'save':save(true);break;case 'load':load();break;case 'reset':if(confirm('Recomeçar a partida desta prévia?')){farm=new Farm();lastStep=0;walk=0;try{localStorage.removeItem(slot)}catch(_){}}}
 dirty=true}
function save(explicit=false){try{localStorage.setItem(slot,JSON.stringify(farm.snapshot()));if(explicit)farm.message='Partida salva.'}catch(_){if(explicit)farm.message='Este navegador não permite salvar localmente.'}}
function load(){try{let raw=localStorage.getItem(slot);if(raw&&farm.restore(JSON.parse(raw))){lastStep=0;walk=0;farm.message='Partida retomada.'}else farm.message='Nenhuma partida válida encontrada.'}catch(_){farm.message='Não foi possível carregar.'}}
function sprite(n,x,y,scale=1,rot=0){let im=images[n];if(!im)return;let p=ASSETS[n].pivot;ctx.save();ctx.translate(Math.round(x-origin.x),Math.round(y-origin.y));if(rot)ctx.rotate(rot);ctx.drawImage(im,-p[0]*scale,-p[1]*scale,im.width*scale,im.height*scale);ctx.restore()}
function tile(n,i,x,y){const a=images[n];if(!a)return;let cols=a.width/64;ctx.drawImage(a,(i%cols)*64,Math.floor(i/cols)*64,64,64,Math.round(x*64-origin.x),Math.round(y*64-origin.y),64,64)}
function render(){
  const p=farm.feet,view=farm.inside?{x:384,y:256}:{x:clamp(p.x,480,W*64-480),y:clamp(p.y,270,H*64-270)};
  origin={x:Math.round(view.x-480),y:Math.round(view.y-270)};ctx.fillStyle='#24392a';ctx.fillRect(0,0,960,540);
  const props=[];
  if(farm.inside){
    for(let y=0;y<RH;y++)for(let x=0;x<RW;x++)tile('InteriorTiles',y===0?1:y===7&&x>=5&&x<=6?2:x>=4&&x<=7&&y>=3&&y<=5?3:0,x,y);
    for(const [n,x,y] of [['Bed',139,178],['Kitchen',588,147],['Shelf',373,144],['Chest',157,370],['Table',570,326]])props.push({y,draw:()=>sprite(n,x,y)});
    props.push({y:475,draw:()=>sprite('Door_'+farm.doorFrame(),384,475,.8)});
  }else{
    const x0=clamp(Math.floor(origin.x/64),0,W-1),x1=clamp(Math.ceil((origin.x+960)/64),0,W),y0=clamp(Math.floor(origin.y/64),0,H-1),y1=clamp(Math.ceil((origin.y+540)/64),0,H);
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){let g=farm.at(x,y),[set,i]=farm.tile(x,y);tile(['Terrain','GrassEdge','SoilEdge'][set],i,x,y);if(g.resource||g.planted&&g.growth){const c=center(x,y),n=g.resource?['','Tree','Rock','Weed'][g.resource]:'Crop_'+g.growth;props.push({y:c.y,draw:()=>sprite(n,c.x,c.y)})}}
    props.push({y:416,draw:()=>{sprite('House',500,416);sprite('Door_'+farm.doorFrame(),500,340)}});
    if(!farm.door){const t=farm.swing?[farm.swing.x,farm.swing.y]:farm.target();if(farm.at(...t)){const c=center(...t);sprite('Target',c.x,c.y)}}
  }
  props.push({y:p.y,draw:()=>{
    sprite('Shadow',p.x,p.y,.8);
    let s=farm.swing,pilot=s&&s.tool===0&&s.facing===1;
    const hand=()=>{let t=s.t/.8,[dx,dy]=DIR[s.facing];sprite('Tool_'+TOOLS[s.tool],p.x+dx*(12+Math.sin(t*Math.PI)*24),p.y-43+dy*20+t*27,.85,(-25+100*t)*Math.PI/180)};
    if(s&&!pilot&&DIR[s.facing][1]<0)hand();
    if(pilot){const f=s.t<.5?1+Math.min(14,Math.floor(s.t/.5*15)):16+Math.min(6,Math.floor((s.t-.5)/.3*7));sprite('HoeSE_'+String(f).padStart(2,'0'),p.x,p.y)}
    else sprite(farm.moving?'Walk_'+farm.facing+'_'+(Math.floor(walk*9)%4):'Idle_'+farm.facing,p.x,p.y-(s?Math.sin(s.t/.8*Math.PI)*2:0));
    if(s&&!pilot&&DIR[s.facing][1]>=0)hand();
  }});
  props.sort((a,b)=>a.y-b.y).forEach(q=>q.draw());
}
function ui(){let m=360+Math.floor(farm.clock/DAY*1080),time=String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');$('clock').textContent='Dia '+farm.day+' · '+time;$('scene').textContent=farm.inside?'Casa':'Fazenda';$('msg').textContent=farm.message;
 const val=[farm.inv.seeds,farm.inv.wood,farm.inv.stone,farm.inv.fiber,farm.inv.crops,farm.inv.coins,farm.selected].join(',');
 if(val!==lastUi){lastUi=val;let labels=['🌱 Sementes','Madeira','Pedra','Fibra','Colheita','Moedas'];$('inventory').innerHTML=Object.values(farm.inv).map((n,i)=>'<span>'+labels[i]+' <b>'+n+'</b></span>').join('');document.querySelectorAll('.slot').forEach((el,i)=>{el.classList.toggle('active',farm.selected===i);el.setAttribute('aria-pressed',farm.selected===i)})}}
function frame(time){const dt=Math.min(.1,(time-previous)/1000);previous=time;
 let dx=Number(keys.has('d')||keys.has('arrowright'))-Number(keys.has('a')||keys.has('arrowleft')),dy=Number(keys.has('s')||keys.has('arrowdown'))-Number(keys.has('w')||keys.has('arrowup'));
 for(const [x,y] of touch.values()){dx+=x;dy+=y}farm.move(Math.sign(dx),Math.sign(dy),dt);farm.tick(dt).forEach(play);
 if(farm.moving){walk+=dt;if(farm.steps-lastStep>=30){lastStep=farm.steps;let g=farm.at(...cell(farm.feet));play(farm.inside?'StepWood':g?.grass===15?'StepGrass':'StepDirt')}}else walk=0;
 render();ui();requestAnimationFrame(frame)}
async function start(){
 for(const [name,a] of Object.entries(ASSETS)){if(a.kind==='sound')sounds[name]=a.data;else{let i=new Image();i.src=a.data;images[name]=i}}
 await Promise.all(Object.values(images).map(i=>i.decode()));$('loading').classList.add('hidden');
 $('tools').innerHTML=TOOLS.map((n,i)=>'<button class="slot" data-tool="'+i+'" aria-pressed="false"><img alt="" src="'+ASSETS['Tool_'+n].data+'"><span>'+LABELS[i]+'</span><kbd>'+ (i+1) +'</kbd></button>').join('');
 $('tools').addEventListener('click',e=>{let b=e.target.closest('[data-tool]');if(b){unlock();select(Number(b.dataset.tool))}});
 document.querySelectorAll('[data-act]').forEach(b=>b.addEventListener('click',()=>action(b.dataset.act)));
 $('mute').onclick=()=>{unlock();muted=!muted;$('mute').textContent=muted?'🔇 Som':'🔊 Som'};
 const pad=$('pad'),spec=[[-1,-1,'↖'],[0,-1,'↑'],[1,-1,'↗'],[-1,0,'←'],[0,0,'·'],[1,0,'→'],[-1,1,'↙'],[0,1,'↓'],[1,1,'↘']];
 for(const [dx,dy,label] of spec){let b=document.createElement('button');b.textContent=label;if(!dx&&!dy)b.disabled=true;b.setAttribute('aria-label','Mover '+label);pad.appendChild(b);
 b.onpointerdown=e=>{e.preventDefault();unlock();b.setPointerCapture(e.pointerId);touch.set(e.pointerId,[dx,dy]);b.classList.add('active')};b.onpointerup=b.onpointercancel=b.onlostpointercapture=e=>{touch.delete(e.pointerId);b.classList.remove('active')}}
 window.addEventListener('keydown',e=>{let k=e.key.toLowerCase();if([' ','arrowup','arrowdown','arrowleft','arrowright','f5','f9'].includes(k))e.preventDefault();unlock();keys.add(k);if(e.repeat)return;if(/^[1-6]$/.test(k))select(Number(k)-1);let map={' ':'use',e:'interact',n:'advance',v:'sell',b:'buy',f5:'save',f9:'load'};if(map[k])action(map[k])});
 window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));window.addEventListener('blur',()=>{keys.clear();touch.clear()});
 canvas.addEventListener('pointerdown',e=>{unlock();if(farm.swing||farm.door)return;let r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)*960/r.width+origin.x-farm.feet.x,y=(e.clientY-r.top)*540/r.height+origin.y-farm.feet.y;if(Math.hypot(x,y)>8){let a=Math.atan2(y,x),dir=DIR.map(([dx,dy])=>Math.cos(a-Math.atan2(dy,dx)));farm.facing=dir.indexOf(Math.max(...dir));dirty=true}if(e.pointerType==='mouse')farm.use()});
 try{let raw=localStorage.getItem(slot);if(raw)farm.restore(JSON.parse(raw))}catch(_){}
 setInterval(()=>{if(!farm.swing&&!farm.door)save()},6000);
 previous=performance.now();requestAnimationFrame(frame);
}
start().catch(e=>{$('loading').textContent='Erro ao carregar a prévia: '+e.message;console.error(e)});
