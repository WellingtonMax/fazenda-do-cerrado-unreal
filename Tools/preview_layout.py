"""Compositional art proof using real tile lookup; NOT an Unreal screenshot."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os
R=Path(__file__).resolve().parents[1];A=R/'ArtRuntime'
def load(n):return Image.open(A/(n+'.png')).convert('RGBA')
def place(im,n,x,y,pivot=None):
    p=load(n);px,py=pivot or (p.width//2,p.height-4);im.alpha_composite(p,(int(x-px),int(y-py)))
atlas=[load(s) for s in ['Terrain','GrassEdge','SoilEdge']]
layout=[tuple(map(int,line.split())) for line in (R/'Tests/build/layout.txt').read_text().splitlines()]
out=Image.new('RGBA',((max(row[0] for row in layout)+1)*64,(max(row[1] for row in layout)+1)*64))
resources=[]
for x,y,s,i,r in layout:
    a=atlas[s];w=a.width//64;u=i%w*64;v=i//w*64
    out.alpha_composite(a.crop((u,v,u+64,v+64)),(x*64,y*64))
    if r:resources.append((x*64+32,y*64+32,['','Tree','Rock','Weed'][r]))
props=resources+[(500,416,'House'),(797,490,'Idle_0')]
for x,y,s in sorted(props,key=lambda p:p[1]):
    if s.startswith('Idle'):place(out,'Shadow',x,y,(24,10));place(out,s,x,y,(32,90))
    elif s=='House':place(out,s,x,y,(240,376));place(out,'Door_0',500,340,(23,34))
    else:place(out,s,x,y)
# Show one strip of cultivated states with the original exact tile atlas.
for i,state in enumerate([2,3,4,5,6,7]):
    x,y=10+i,9
    out.alpha_composite(atlas[0].crop((state*64,0,(state+1)*64,64)),(x*64,y*64))
room=Image.new('RGBA',(768,512),'#252b22');a=load('InteriorTiles')
for y in range(8):
    for x in range(12):
        i=1 if y==0 else 2 if y==7 and 5<=x<=6 else 3 if 4<=x<=7 and 3<=y<=5 else 0
        room.alpha_composite(a.crop((i*64,0,(i+1)*64,64)),(x*64,y*64))
for n,x,y in [('Bed',139,178),('Kitchen',588,147),('Shelf',373,144),('Chest',157,370),('Table',570,326)]:
    place(room,n,x,y)
place(room,'Door_0',384,475,(23,34));place(room,'Shadow',384,383,(24,10));place(room,'Idle_4',384,383,(32,90))
# Use an actual viewport crop; labels separate from the artwork.
result=Image.new('RGB',(1260,710),'#172a20');d=ImageDraw.Draw(result)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=ImageFont.truetype(font,18);b=ImageFont.truetype(bold,25);sm=ImageFont.truetype(font,14)
d.text((22,16),'FAZENDA DO CERRADO  /  ESTUDO DE INTEGRAÇÃO',font=b,fill='#efd7a3')
d.text((22,48),'Composição dos sprites e tilemaps • prévia de arte, não captura da Unreal Engine',font=f,fill='#c1c9ae')
outside=out.crop((230,20,1460,830)).resize((790,520),Image.Resampling.NEAREST)
result.paste(outside,(22,90));inside=room.resize((405,270),Image.Resampling.NEAREST);result.paste(inside,(832,90));d.text((832,365),'Interior • planta de integração',font=f,fill='#efd7a3')
for i,n in enumerate(['Hoe','Axe','Pickaxe','Sickle','Water','Seed']):
    p=load('Tool_'+n).resize((60,60),Image.Resampling.NEAREST);result.paste(p,(832+i*68,420),p)
for i,lab in enumerate(['Enxada','Machado','Picareta','Foice','Regador','Semente']):d.text((832+i*68,484),lab,font=sm,fill='#efd7a3')
for i in range(4):
    q=load('Door_'+str(i)).resize((46,68),Image.Resampling.NEAREST);result.paste(q,(850+i*72,525),q)
d.text((832,603),'Porta • 4 quadros',font=f,fill='#efd7a3')
d.text((22,635),'Personagem V03, solo V06 e casa V03 preservados; prop/andar/interior são candidatos.',font=f,fill='#d6d5bd')
d.text((22,667),'Escala nativa: 64 px por tile. Câmera ortográfica, 8 direções, edição fonte em Aseprite.',font=sm,fill='#c1c9ae')
result.save(R/'Docs/Previa_integracao.png')
