'use strict';
// Node.js 22.2 ou mais recente. Usa somente módulos da distribuição.
// O comando não altera os arquivos que o artista editou. Exige uma pasta de saída nova.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const join=parts=>Buffer.concat(parts);
const zero=n=>Buffer.alloc(n);
const u8=v=>Buffer.from([v]);
function u16(v){const b=zero(2);b.writeUInt16LE(v);return b}
function u32(v){const b=zero(4);b.writeUInt32LE(v);return b}
function be(v){const b=zero(4);b.writeUInt32BE(v);return b}
function str(t){const b=Buffer.from(t,'utf8');return join([u16(b.length),b])}
function chunk(k,...parts){const data=join(parts);return join([u32(data.length+6),u16(k),data])}
function expand(rows,w,h,pal,hash){
 if(rows.length!==h)throw Error('altura incorreta');
 const rgba=zero(w*h*4);
 for(let y=0;y<h;y++){
  let x=0;
  for(const [i,n] of rows[y]){
   if(!Number.isInteger(n)||n<1||!pal[i]||x+n>w)throw Error('RLE inválido');
   rgba.fill(pal[i],(y*w+x)*4,(y*w+x+n)*4);x+=n
  }
  if(x!==w)throw Error('linha incompleta');
 }
 if(sha(rgba)!==hash)throw Error('divergência de pixels');
 return rgba
}
function png(w,h,rgba){
 function c(k,...parts){let bytes=join([Buffer.from(k),...parts]);return join([be(bytes.length-4),bytes,be(z.crc32(bytes))])}
 const scan=zero((w*4+1)*h);
 for(let y=0;y<h;y++)rgba.copy(scan,(w*4+1)*y+1,y*w*4,(y+1)*w*4);
 return join([Buffer.from('89504e470d0a1a0a','hex'),c('IHDR',be(w),be(h),Buffer.from([8,6,0,0,0])),c('IDAT',z.deflateSync(scan,{level:9})),c('IEND')])
}
function ase(doc,pal,ids,prepared,master){
 const [w,h]=doc.tela,[px,py]=doc.pivo,N=ids.length;
 const header=zero(128);
 header.writeUInt16LE(0xa5e0,4);header.writeUInt16LE(N,6);header.writeUInt16LE(w,8);header.writeUInt16LE(h,10);
 header.writeUInt16LE(32,12);header.writeUInt32LE(1,14);
 // O formato exige um campo de duração. O valor padrão é uniforme e não representa coreografia.
 const padrao=100;
 header.writeUInt16LE(padrao,18);header.writeUInt16LE(pal.length,32);
 header[34]=header[35]=1;
 header.writeInt16LE((px-32)%64,36);header.writeInt16LE((py-32)%64,38);
 header.writeUInt16LE(64,40);header.writeUInt16LE(64,42);
 const frames=ids.map((id,n)=>{
  const chunks=[];
  if(n===0){
   chunks.push(chunk(0x2007,u16(1),zero(14)));
   chunks.push(chunk(0x2019,u32(pal.length),u32(0),u32(pal.length-1),zero(8),...pal.map(b=>join([u16(0),b]))));
   for(let label of doc.camadas)chunks.push(chunk(0x2004,u16(3),u16(0),u16(0),u16(0),u16(0),u16(0),u8(255),zero(3),str(label)));
   if(master){
    const tags=doc.grupos.map(([start,last,t])=>join([u16(start-1),u16(last-1),u8(0),u16(0),zero(6),Buffer.from([109,155,120,0]),str(t)]));
    chunks.push(chunk(0x2018,u16(tags.length),zero(8),...tags));
   }
   // Fatia do tamanho da tela. Pivô local relativo à origem da fatia.
   chunks.push(chunk(0x2022,u32(1),u32(2),u32(0),str('Apoio dos pés'),u32(0),u32(0),u32(0),u32(w),u32(h),u32(px),u32(py)));
  }
  chunks.push(...prepared[id]);
  const data=join(chunks);
  return join([u32(16+data.length),u16(0xf1fa),u16(chunks.length),u16(padrao),zero(2),u32(chunks.length),data])
 });
 const file=join([header,...frames]);file.writeUInt32LE(file.length);return file
}
function save(doc,where){
 if(!z.crc32)throw Error('É preciso Node.js 22.2 ou superior.');
 const [w,h]=doc.tela, pal=doc.paleta.map(t=>Buffer.from(t.slice(1),'hex'));
 const ids=Object.keys(doc.poses);
 const prepared={};
 for(let sub of ['png','aseprite'])fs.mkdirSync(path.join(where,sub),{recursive:true});
 for(let id of ids){
  if(!/^\d\d_[a-z_]+$/.test(id))throw Error(id);
  const p=doc.poses[id];
  const mat=expand(p.rows_rle,w,h,pal,p.sha256_rgba);
  fs.writeFileSync(path.join(where,'png',id+'.png'),png(w,h,mat));
  if(p.cels.length!==doc.camadas.length)throw Error('camadas');
  prepared[id]=p.cels.map((cel,i)=>{
   const [x,y,ww,hh]=cel.retangulo;
   if(x<0||y<0||ww<1||hh<1||x+ww>w||y+hh>h)throw Error('cel fora dos limites');
   const b=expand(cel.rows_rle,ww,hh,pal,cel.sha256_rgba);
   return chunk(0x2005,u16(i),u16(x),u16(y),u8(255),u16(2),u16(0),zero(5),u16(ww),u16(hh),z.deflateSync(b,{level:9}))
  });
  fs.writeFileSync(path.join(where,'aseprite',id+'.aseprite'),ase(doc,pal,[id],prepared,false))
 }
 fs.writeFileSync(path.join(where,'Enxada_sudeste_V03.aseprite'),ase(doc,pal,ids,prepared,true));
 console.log(ids.length+' PNGs, '+ids.length+' Aseprites individuais e um mestre em '+where)
}
module.exports={save};
if(require.main===module){
 const doc=JSON.parse(fs.readFileSync(path.join(__dirname,'matrizes.json'),'utf8'));
 const where=path.resolve(process.argv[2]||path.join(__dirname,'reproduzido'));
 if(fs.existsSync(where))throw Error('Escolha uma pasta de saída que ainda não existe.');
 fs.mkdirSync(where,{recursive:true});save(doc,where)
}
