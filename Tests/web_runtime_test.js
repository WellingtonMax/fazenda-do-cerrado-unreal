// Exercise the integrated HTML scripts without a browser binary. Not a visual browser test.
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../../Fazenda_do_Cerrado_Teste.html'),'utf8');
let frame=null,draws=0;
const ctx={save(){},restore(){},translate(){},rotate(){},fillRect(){},drawImage(){draws++}};
const nodes=new Map();
function element(){return {textContent:'',innerHTML:'',children:[],style:{},classList:{add(){},remove(){},toggle(){}},setAttribute(){},appendChild(n){this.children.push(n)},addEventListener(){},getContext(){return ctx}}}
const document={getElementById(k){if(!nodes.has(k))nodes.set(k,element());return nodes.get(k)},querySelectorAll(){return []},createElement:element};
const storage=new Map();
class Img{set src(v){let buf=Buffer.from(v.split(',')[1],'base64');this.width=buf.readUInt32BE(16);this.height=buf.readUInt32BE(20)}decode(){return Promise.resolve()}}
const env=vm.createContext({document,window:{addEventListener(){}},Image:Img,Audio:class{play(){return Promise.resolve()}},console,performance:{now:()=>0},requestAnimationFrame(fn){frame=fn},setInterval(){},confirm:()=>true,localStorage:{setItem(k,v){storage.set(k,v)},getItem(k){return storage.get(k)},removeItem(k){storage.delete(k)}}});
(async()=>{for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],env);await new Promise(r=>setImmediate(r));assert(frame);frame(16);assert(draws>100);assert(nodes.get('clock').textContent.includes('Dia 1'));vm.runInContext("farm.feet={x:500,y:430};action('interact');for(let i=0;i<10;i++)farm.tick(.1);render();ui()",env);assert.equal(nodes.get('scene').textContent,'Casa');console.log('Integrated HTML scripts: assets decoded, exterior/interior draw paths, UI and transition PASS (mock canvas)')})().catch(e=>{console.error(e);process.exit(1)})
