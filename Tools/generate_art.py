"""Deterministic original pixel assets and import manifest.
Existing artist-approved source image bytes are kept in ArtSource.
New assets are integration candidates, not replacements for approved source art.
"""
from PIL import Image, ImageDraw, ImageChops
from pathlib import Path
import json, math, random, wave, struct, shutil, hashlib
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'ArtSource'; O=ROOT/'ArtRuntime'
O.mkdir(exist_ok=True)
manifest=[]
def save(name,im,kind='sprite',pivot=None):
    im=im.convert('RGBA')
    im.save(O/(name+'.png'),optimize=True)
    manifest.append(dict(name=name,file=name+'.png',kind=kind,size=list(im.size),pivot=pivot or [im.width//2,im.height//2],sha256=hashlib.sha256(im.tobytes()).hexdigest()))
def src(path):return Image.open(A/path).convert('RGBA')
for n,f in [('Terrain','tiles_solo.png'),('GrassEdge','transicoes_grama_chao.png'),('SoilEdge','transicoes_chao_cultivavel.png')]:
    save(n,src('solo/v06/'+f),'tileset')
dirs=['sul','sudeste','leste','nordeste','norte','noroeste','oeste','sudoeste']
for i,d in enumerate(dirs):
    base=src('personagem/v3/sprites/'+d+'.png');save(f'Idle_{i}',base,pivot=[32,90])
    # Pose keys retain face/torso; legs and arm silhouettes are displaced by integer pixels.
    # Deliberately a temporary walk study, ready to replace with Aseprite exports.
    for phase in range(4):
        im=Image.new('RGBA',(64,96))
        bob=[0,-1,0,-1][phase]
        if i in (2,6):
            im.alpha_composite(base.crop((0,0,64,66)),(0,bob))
            leg=base.crop((0,64,64,90))
            dx=[-3,0,3,0][phase]*(1 if i==2 else -1)
            im.alpha_composite(leg,(dx,64+([0,-2,0,-1][phase])))
        else:
            im.alpha_composite(base.crop((0,0,64,65)),(0,bob))
            for left,(l,r) in enumerate([(0,32),(32,64)]):
                dy=([-3,0,0,0] if left==0 else [0,0,-3,0])[phase]
                im.alpha_composite(base.crop((l,64,r,90)),(l,64+dy))
        save(f'Walk_{i}_{phase}',im,pivot=[32,90])
# Shadow (solid inner / broken outer alpha; mask uses translucent sprite material)
im=Image.new('RGBA',(48,20));d=ImageDraw.Draw(im)
d.ellipse((2,2,45,17),fill=(39,30,24,85));d.ellipse((7,5,40,14),fill=(39,30,24,125));save('Shadow',im,pivot=[24,10])
# Existing house V03. Four door overlays cover only its door panel, frame unaffected.
house=src('casa_v03/casa_neocolonial_v03.png');save('House',house,pivot=[240,376])
# Door panel coordinates from original native pixels; no changes to source.
crop=house.crop((217,266,263,334))
for k in range(4):
    if k==0: door=crop.copy()
    else:
        door=Image.new('RGBA',crop.size,(38,34,27,255));d=ImageDraw.Draw(door)
        d.rectangle((0,0,45,67),fill='#302920');d.rectangle((3,3,42,67),fill='#191a17')
        w=[46,32,17,6][k]
        door.alpha_composite(crop.resize((w,68),Image.Resampling.NEAREST),(0,0))
        d.line((w,2,w,66),fill='#4a3024',width=2)
    save(f'Door_{k}',door,pivot=[23,34])
# Interior tile atlas: floor wood, wall plaster, threshold and rug as 64px modular tiles.
rng=random.Random(260123)
floor=Image.new('RGBA',(4*64,64))
for n in range(4):
    t=Image.new('RGBA',(64,64),'#b58255');d=ImageDraw.Draw(t)
    if n==0:
        for row in range(5):
            y=row*14
            d.rectangle((0,y,63,min(y+12,63)),fill=['#b58255','#b98a5a','#af7d50'][row%3])
            d.line((0,y,63,y),fill='#74523d')
            d.line(((row*23)%64,y,(row*23)%64,min(y+12,63)),fill='#8c603f')
        for _ in range(30):
            x,y=rng.randrange(55),rng.randrange(64);d.line((x,y,x+rng.randint(2,7),y),fill='#ae7b50')
    elif n==1:
        d.rectangle((0,0,63,49),fill='#d7bd91');d.rectangle((0,0,63,7),fill='#b68256')
        d.rectangle((0,49,63,63),fill='#98613e');d.line((0,49,63,49),fill='#71492f',width=2)
        for _ in range(25):
            x,y=rng.randrange(64),rng.randrange(10,44);d.point((x,y),fill='#cdb186')
    elif n==2:
        d.rectangle((0,0,63,63),fill='#926445');d.rectangle((3,3,60,60),fill='#c69a63')
        for x in range(5,60,8):d.line((x,4,x,59),fill='#aa764a')
    else:
        d.rectangle((0,0,63,63),fill='#ae7a50');d.rectangle((3,3,60,60),fill='#773b32')
        d.rectangle((8,8,55,55),outline='#d3a76c',width=2)
        for y in range(14,56,8):
            for x in range(14,56,8):d.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],fill='#b66a48')
    floor.alpha_composite(t,(n*64,0))
save('InteriorTiles',floor,'tileset')
# Props are original pixel-art integration candidates.
def prop(name,w,h,fn):
    im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);fn(d,w,h);save(name,im,pivot=[w//2,h-4])
def bed(d,w,h):
    d.rounded_rectangle((5,8,w-6,h-5),radius=5,fill='#684632',outline='#3f3026',width=3)
    d.rectangle((10,17,w-11,h-13),fill='#dac7a1');d.rectangle((13,20,w-14,39),fill='#eae0c5')
    d.rectangle((10,46,w-11,h-15),fill='#47674c');d.rectangle((10,h-25,w-11,h-14),fill='#c1955d')
    for x in range(15,w-10,8):d.line((x,48,x,h-26),fill='#557756',width=2)
    d.rectangle((5,4,w-6,15),fill='#855d3b',outline='#4b352c',width=2)
def table(d,w,h):
    d.rectangle((8,24,14,h-5),fill='#68462f');d.rectangle((w-15,24,w-9,h-5),fill='#68462f')
    d.rounded_rectangle((3,8,w-4,h-17),radius=3,fill='#b07c49',outline='#603e28',width=3)
    for y in range(13,h-16,10):d.line((8,y,w-9,y),fill='#936337')
    d.ellipse((w//2-10,15,w//2+10,31),fill='#d7cfab',outline='#76684d',width=2)
    d.ellipse((w//2-6,18,w//2+6,28),fill='#e4d6b1')
def kitchen(d,w,h):
    d.rectangle((5,9,w-6,h-6),fill='#9a7049',outline='#5c3c2b',width=3)
    d.rectangle((5,5,w-6,24),fill='#d1bc96',outline='#9a7956',width=2)
    for x in [10,w//2,w-45]:
        d.rectangle((x,28,x+26,h-11),fill='#b1875a',outline='#744b36',width=2);d.rectangle((x+19,40,x+22,43),fill='#d6ae6b')
    d.rectangle((15,7,49,21),fill='#776d5e');d.rectangle((18,9,46,19),fill='#a5b2ab')
    d.rectangle((w-40,6,w-9,22),fill='#363832');d.ellipse((w-35,9,w-25,19),outline='#b5a08b',width=2);d.ellipse((w-22,9,w-12,19),outline='#b5a08b',width=2)
def chest(d,w,h):
    d.rounded_rectangle((4,7,w-5,h-5),radius=4,fill='#9c683c',outline='#593c2a',width=3)
    d.line((7,20,w-7,20),fill='#5d3e29',width=3)
    for x in (12,w-16):d.rectangle((x,8,x+4,h-7),fill='#51443a')
    d.rectangle((w//2-4,17,w//2+4,26),fill='#d9b46c',outline='#75583d')
def shelf(d,w,h):
    d.rectangle((3,3,w-4,h-4),fill='#956740',outline='#5a3c29',width=3)
    for y in (18,41):
        d.rectangle((7,y,w-8,y+4),fill='#68462f')
        for i in range(7):
            x=9+i*9
            d.rectangle((x,y-12,x+5,y-1),fill=['#a64f37','#4d6850','#d0af69','#826347'][i%4])
prop('Bed',128,100,bed);prop('Table',110,82,table);prop('Kitchen',192,82,kitchen);prop('Chest',104,84,chest);prop('Shelf',180,76,shelf)
def tree(d,w,h):
    d.ellipse((35,h-21,90,h-7),fill='#63543a')
    d.polygon([(54,h-7),(69,h-7),(72,42),(51,42)],fill='#684b35',outline='#49382c')
    randomizer=random.Random(9)
    for x,y,r in [(64,53,35),(38,61,26),(89,64,27),(47,30,26),(79,24,23),(68,76,28)]:
        d.ellipse((x-r,y-r,x+r,y+r),fill='#40563a',outline='#364b35',width=2)
        d.ellipse((x-r+4,y-r+3,x+r-8,y+r-6),fill=randomizer.choice(['#627b42','#6e8346','#798c49']))
        d.ellipse((x-r+8,y-r+7,x+r-15,y+r-15),fill='#87974f')
    for _ in range(70):
        x=randomizer.randrange(16,112);y=randomizer.randrange(12,97)
        if ((x-64)/46)**2+((y-50)/42)**2<1:d.rectangle((x,y,x+2,y+1),fill=randomizer.choice(['#6e8045','#a0a25b','#50653d']))
def rock(d,w,h):
    d.polygon([(5,h-13),(11,17),(28,5),(49,8),(59,21),(56,h-10),(24,h-5)],fill='#74736a',outline='#484b45',width=2)
    d.polygon([(11,17),(28,5),(49,8),(43,25),(21,29)],fill='#aaa696')
    d.polygon([(21,29),(43,25),(56,h-10),(24,h-5)],fill='#66665e')
def weed(d,w,h):
    for x,y in [(12,10),(20,4),(29,9),(37,5),(42,18),(18,22)]:
        d.line((27,h-5,x,y),fill='#4e6535',width=3);d.line((27,h-7,x,y),fill='#84964b')
    for x,y in [(18,10),(35,8)]:d.rectangle((x,y,x+2,y+2),fill='#cfb45f')
prop('Tree',128,144,tree);prop('Rock',64,48,rock);prop('Weed',52,36,weed)
for stage in (1,2):
    im=Image.new('RGBA',(48,52));d=ImageDraw.Draw(im)
    for x,y in [(14,40),(33,42),(25,29)]:
        d.line((x,y,x,y-14-(stage-1)*7),fill='#476539',width=2)
        d.ellipse((x-9,y-17,x,y-10),fill='#779952');d.ellipse((x,y-23,x+9,y-15),fill='#5e8644')
        if stage==2:d.ellipse((x-3,y-26,x+4,y-19),fill='#d6a24f',outline='#99613b')
    save(f'Crop_{stage}',im,pivot=[24,46])
# Target outline and original seed pouch/tools. World-hand pose fallback uses discrete swing overlays.
im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im)
for x,y,dx,dy in [(3,3,1,1),(60,3,-1,1),(60,60,-1,-1),(3,60,1,-1)]:
    d.line((x+dx*12,y,x,y,x,y+dy*12),fill='#f9d38c',width=2)
save('Target',im)
tools=['Hoe','Axe','Pickaxe','Sickle','Water','Seed']
def tool_image(name):
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im);wood='#a66f3b';edge='#4b4136';metal='#9aaca6';light='#d9dbbe'
    if name in ('Hoe','Axe','Pickaxe','Sickle'):
        d.line((14,55,45,15),fill=edge,width=7);d.line((14,55,45,15),fill=wood,width=4);d.line((13,55,43,15),fill='#c28b50',width=1)
        if name=='Hoe':
            d.polygon([(33,7),(55,20),(60,14),(37,1)],fill=metal,outline=edge);d.line((37,3,57,15),fill=light,width=2)
        elif name=='Axe':
            d.polygon([(42,7),(58,8),(60,25),(46,29),(39,18)],fill=metal,outline=edge);d.line((58,10,59,24),fill=light,width=2)
        elif name=='Pickaxe':
            d.polygon([(23,11),(36,5),(49,8),(59,27),(50,19),(44,13),(33,12)],fill=metal,outline=edge);d.line((25,10,37,6,49,9),fill=light)
        else:
            d.arc((25,1,60,30),190,360,fill=edge,width=7);d.arc((25,1,60,30),190,360,fill=metal,width=4);d.arc((25,1,60,30),190,360,fill=light,width=1)
    elif name=='Water':
        d.ellipse((9,13,37,43),outline='#4f5145',width=5);d.rounded_rectangle((17,22,48,54),radius=6,fill='#6e9792',outline='#405f5e',width=3);d.rectangle((21,24,43,30),fill='#a1b7a6');d.polygon([(44,33),(57,14),(62,17),(51,43)],fill='#70918d',outline='#425a52')
    else:
        d.polygon([(19,16),(41,16),(48,45),(37,55),(21,55),(13,44)],fill='#c7a166',outline='#775537');d.rectangle((21,12,40,18),fill='#b76d41');d.ellipse((26,30,36,41),fill='#6e894b')
    return im
for n in tools:save('Tool_'+n,tool_image(n),pivot=[32,32])
# Exact 22-frame pilot candidate from previous session for SE hoe.
for i,p in enumerate(sorted((A/'enxada_sudeste_v03/ png'.replace('/ ','/')).glob('*.png'))):
    save(f'HoeSE_{i+1:02}',Image.open(p),pivot=[64,132])
# Short original, generated non-musical sound effects. No soundtrack.
def sfx(name, duration, fn):
    sr=22050; r=random.Random(sum(map(ord,name)));samples=[]
    for i in range(int(sr*duration)):
        t=i/sr;v=fn(t,duration,r);samples.append(max(-32767,min(32767,int(v*32767))))
    path=O/(name+'.wav')
    with wave.open(str(path),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*len(samples),*samples))
    manifest.append(dict(kind='sound',name=name,file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
def noise(t,d,r):return r.uniform(-1,1)
sfx('StepGrass',.13,lambda t,d,r:(.12*noise(t,d,r)+.09*math.sin(2*math.pi*105*t))*math.exp(-t*33))
sfx('StepDirt',.12,lambda t,d,r:(.10*noise(t,d,r)+.16*math.sin(2*math.pi*77*t))*math.exp(-t*35))
sfx('StepWood',.10,lambda t,d,r:(.13*noise(t,d,r)+.13*math.sin(2*math.pi*170*t))*math.exp(-t*45))
sfx('HoeHit',.20,lambda t,d,r:(.22*noise(t,d,r)+.19*math.sin(2*math.pi*68*t))*math.exp(-t*27))
sfx('AxeHit',.20,lambda t,d,r:(.2*noise(t,d,r)+.18*math.sin(2*math.pi*140*t))*math.exp(-t*24))
sfx('PickHit',.20,lambda t,d,r:(.09*noise(t,d,r)+.15*math.sin(2*math.pi*620*t))*math.exp(-t*20))
sfx('SickleHit',.23,lambda t,d,r:.20*noise(t,d,r)*math.sin(math.pi*t/d)**2*math.exp(-t*4))
sfx('WaterHit',.37,lambda t,d,r:.14*noise(t,d,r)*math.sin(math.pi*t/d)**2+.03*math.sin(2*math.pi*(1000*t-800*t*t))*math.exp(-t*5))
sfx('SeedHit',.14,lambda t,d,r:.10*noise(t,d,r)*math.exp(-t*27))
sfx('DoorSound',.37,lambda t,d,r:(.10*math.sin(2*math.pi*(150*t+65*t*t))+.065*noise(t,d,r))*math.sin(math.pi*t/d)**2)
(O/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(len(manifest),'assets')
