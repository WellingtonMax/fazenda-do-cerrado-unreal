"""A new anatomical construction study. Native 64x96 coordinates, separate art and rig.
Foot placements exist in sagittal world coordinates; knees use fixed-length two-link IK.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, json, hashlib, zlib, sys
from struct import pack, unpack_from
R=Path(__file__).resolve().parents[1]
HANDS_ORIGINAL='--maos-originais' in sys.argv
O=R/('ArtSource/personagem/estudos_caminhada_v3b' if HANDS_ORIGINAL else 'ArtSource/personagem/estudos_caminhada_v3')
O.mkdir(exist_ok=True)
SRC=R/'ArtSource/personagem/v3/sprites/sul.png'
original=Image.open(SRC).convert('RGBA')
W,H=original.size
palette={tuple(p) for p in original.get_flattened_data()}
# Ground and projection of depth vs height. All lengths remain constant.
G=89.5; DEP=.34; VERT=.835
THIGH=15.3; SHIN=15.3
# A stance advances in screen coordinates because the character moves through the world.
# Relative ground depth retreats uniformly, then swing clears and returns.
# step: depth, ankle height, foot pitch indicator
phases=[(8.5,8.5,0),(4.25,8.5,0),(0,8.5,0),(-4.25,8.5,0),
        (-8.5,9.5,-1),(-7.5,10.0,-1),(-1.5,10.9,-1),(5.5,9.4,1)]
hip_z=[35.2,34.2,35.4,36.0,35.2,34.2,35.4,36.0]
def project(x,d,z):return (x,G+DEP*d-VERT*z)
def solve(x,phase,h):
    d,z,pitch=phases[phase]
    dz=z-h; length=math.hypot(d,dz)
    assert abs(THIGH-SHIN)<length<THIGH+SHIN
    a=(THIGH**2-SHIN**2+length**2)/(2*length); b=math.sqrt(THIGH**2-a*a)
    # anterior bend: perpendicular to hip -> ankle points in positive depth
    angle=(.19 if phase>=4 else .035)*(-1 if x<31 else 1)
    kx=x+b*math.sin(angle)
    bend=b*math.cos(angle)
    kd=a*d/length-bend*dz/length
    kz=h+a*dz/length+bend*d/length
    return dict(depth=d,z=z,pitch=pitch,hip=[x,0,h],knee=[kx,kd,kz],ankle=[x,d,z],
                h2=project(x,0,h),k2=project(kx,kd,kz),a2=project(x,d,z))
def roundp(p):return tuple(round(v) for v in p)
def poly(dr,pts,color):dr.polygon([roundp(p) for p in pts],fill=color)
def limb(dr,a,b,wa,wb,c):
    dx=b[0]-a[0];dy=b[1]-a[1];l=max(.01,math.hypot(dx,dy));nx=-dy/l;ny=dx/l
    poly(dr,[(a[0]+nx*wa,a[1]+ny*wa),(a[0]-nx*wa,a[1]-ny*wa),(b[0]-nx*wb,b[1]-ny*wb),(b[0]+nx*wb,b[1]+ny*wb)],c)
def ellipse(dr,p,rx,ry,c):
    x,y=p;dr.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=c)
def geometry(i):
    # small controlled lateral balance, not a giant body sway
    sway=[-.5,-.8,-.5,0,.5,.8,.5,0][i]
    h=hip_z[i]
    return [solve(24.5+sway,i,h),solve(37.5+sway,(i+4)%8,h)]
def dummy(i,legs):
    im=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(im)
    # farther limb first
    for j in sorted(range(2),key=lambda j:legs[j]['depth']):
        l=legs[j]; c=['#44b7b7','#e9a34e'][j]
        a,b,e=l['h2'],l['k2'],l['a2']
        limb(dr,a,b,5,4,c);ellipse(dr,b,4,3,c);limb(dr,b,e,3.8,3,c)
        ellipse(dr,(e[0]+(-1 if j==0 else 1),e[1]+3),4.3,3.1,c)
        for p in [a,b,e]:ellipse(dr,p,1,1,'#f1ead7')
    shift=round((35.2-hip_z[i])*VERT)
    dr.rounded_rectangle((20,35+shift,42,60+shift),radius=4,fill='#7089ad')
    dr.rounded_rectangle((19,8+shift,43,33+shift),radius=8,fill='#e7d8b9')
    for j,x in enumerate([16,46]):
        # opposite arm swings, contact/stance side hand retreats as corresponding leg advances
        idx=(i+4*j)%8;off=[-4,-3,0,3,4,3,0,-3][idx]
        a=(x,39+shift);b=(x+(-1 if j==0 else 1),49+shift+off*.4);e=(x,58+shift+off)
        c=['#e9a34e','#44b7b7'][j]
        limb(dr,a,b,3.8,3,c);limb(dr,b,e,3,2.7,c);ellipse(dr,e,3,3,c)
    return im
def save_aseprite(path,frames,duration=100,layername='Estudo',layers=None):
    def chunk(t,p):return pack('<IH',len(p)+6,t)+p
    def string(s):b=s.encode();return pack('<H',len(b))+b
    if layers is None: layers=[{layername:im} for im in frames]
    names=list(layers[0])
    layer_chunks=[chunk(0x2004,pack('<HHHHHHB',3,0,0,0,0,0,255)+bytes(3)+string(name)) for name in names]
    out=[]
    for i,ls in enumerate(layers):
        cels=[chunk(0x2005,pack('<HhhBHh',j,0,0,255,2,0)+bytes(5)+pack('<HH',W,H)+zlib.compress(ls[name].tobytes(),9)) for j,name in enumerate(names)]
        chunks=(layer_chunks if i==0 else [])+cels
        out.append(pack('<IHHH2xI',16+sum(map(len,chunks)),0xF1FA,len(chunks),duration,len(chunks))+b''.join(chunks))
    data=pack('<IHHHHHIHIIB3xHBBhhHH',128+sum(map(len,out)),0xA5E0,len(out),W,H,32,1,duration,0,0,0,0,1,1,0,0,64,64)+bytes(84)+b''.join(out)
    path.write_bytes(data)
    p=128
    for i,im in enumerate(frames):
        fs,magic,n,_=unpack_from('<IHHH',data,p);assert magic==0xF1FA
        q=p+16; actual={}
        for _ in range(n):
            length,kind=unpack_from('<IH',data,q)
            if kind==0x2005:
                j=unpack_from('<H',data,q+6)[0]
                raw=zlib.decompress(data[q+26:q+length])
                assert raw==layers[i][names[j]].tobytes()
                actual[j]=Image.frombytes('RGBA',(W,H),raw)
            q+=length
        assert q==p+fs;p+=fs
        rendered=Image.new('RGBA',(W,H))
        for j in sorted(actual):rendered.alpha_composite(actual[j])
        assert rendered.tobytes()==im.tobytes()
    assert p==len(data)
def sheet(frames,path,caption):
    scale=3; cw=216;ch=320; canvas=Image.new('RGB',(cw*4,ch*2+48),'#e8dcc8');d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
    bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',19)
    d.text((16,14),caption,fill='#3e3027',font=bold)
    names=['01 Contato E','02 Apoio','03 Passagem','04 Elevação','05 Contato D','06 Apoio','07 Passagem','08 Elevação']
    for i,im in enumerate(frames):
        x=(i%4)*cw+12;y=(i//4)*ch+50
        d.rounded_rectangle((x-4,y-3,x+W*scale+4,y+H*scale+2),radius=7,fill='#a49981')
        d.line((x,y+90*scale,x+W*scale,y+90*scale),fill='#d1c4a7')
        im=im.resize((W*scale,H*scale),Image.Resampling.NEAREST)
        canvas.paste(im,(x,y),im)
        d.text((x,y+H*scale+7),names[i],font=font,fill='#3e3027')
    canvas.save(path)
def verify(poses):
    for i,ls in enumerate(poses):
        for j,l in enumerate(ls):
            for a,b,target in [('hip','knee',THIGH),('knee','ankle',SHIN)]:
                assert abs(math.dist(l[a],l[b])-target)<1e-6
            if (i+j*4)%8<4:assert l['z']==8.5
            if i>0 and 0<(i+j*4)%8<4:assert abs(ls[j]['depth']-poses[i-1][j]['depth']+4.25)<1e-6
# Original character's face/neck/shirt center stay on a common layer.
# New trousers, feet and arm silhouettes are constructed in native pixel clusters,
# with color bands from the original palette and occlusion from the depth coordinates.
def rgb(*c):
    q=tuple(c)+(255,)
    assert q in palette, q
    return q
ink=rgb(22,15,15)
pdeep=rgb(38,35,38);pmed=rgb(46,44,48);pbase=rgb(59,56,64);plit=rgb(67,63,68)
pdark=rgb(41,38,42);patch=rgb(124,101,57);patchlight=rgb(142,112,63);patchdark=rgb(79,74,59)
bootdark=rgb(42,24,19);bootbase=rgb(66,37,27);bootlight=rgb(115,58,34);bootmid=rgb(83,47,32);boothigh=rgb(171,98,53);bootsole=rgb(21,13,13)
skinlight=rgb(193,127,70);skinbase=rgb(194,120,66);skinmid=rgb(171,98,53);skindark=rgb(145,77,42)
shirtbase=rgb(84,78,46);shirtlight=rgb(107,99,52);shirtshade=rgb(67,63,36);shirtmid=rgb(90,82,49);shirtink=rgb(28,21,18)
def band(dr,a,b,wa,wb,col):
    limb(dr,a,b,wa,wb,col)
def boot(dr,x,y,side,phase):
    # Screen-facing toe, shaped with symmetric scanline clusters; no side-view spikes.
    s=-1 if side==0 else 1; x=round(x); y=round(y)
    toe=5 if phase==0 else (4 if phase==-1 else 5)
    tt=x+s; bottom=min(94,y+toe)
    top=y-3
    poly(dr,[(x-3,top),(x+3,top),(x+4,y+1),(tt+5,y+2),(tt+5,bottom-1),(tt+3,bottom),(tt-3,bottom),(tt-5,bottom-1),(tt-5,y+2),(x-4,y+1)],bootsole)
    poly(dr,[(x-2,top+1),(x+2,top+1),(x+3,y+1),(tt+4,y+2),(tt+4,bottom-2),(tt+2,bottom-1),(tt-2,bottom-1),(tt-4,bottom-2),(tt-4,y+2),(x-3,y+1)],bootbase)
    dr.line((x-2,top+1,x+1,top+1),fill=bootmid)
    dr.line((x-2,top+2,x-2,y+1),fill=bootdark)
    dr.line((tt-3,y+2,tt+2,y+2),fill=bootmid)
    if bottom-y>=4:
        dr.line((tt-2,y+3,tt+2,y+3),fill=bootlight)
        dr.line((tt-1,y+2,tt+1,y+2),fill=boothigh)
    dr.point((x-1,top+2),fill=bootmid)
def draw_leg(dr,l,j):
    a,b,e=l['h2'],l['k2'],l['a2']; x=round(a[0])
    ky=round(b[1]);ey=round(e[1]);kx=round(b[0])
    # Preserve width of knee and thighs. Near knee occludes the receding shin.
    # The cuff lies above ankle, and cannot be drawn through the knee.
    cuff=(e[0],e[1]-3)
    # boot under the trouser edge; the shaft occupies the real ankle, not the knee
    boot(dr,*e,j,l['pitch'])
    # lower trouser, if projected length supports it
    if cuff[1]>b[1]+1:
        band(dr,b,cuff,4.4,3.6,ink)
        band(dr,b,cuff,3.7,2.9,pmed)
        band(dr,(b[0]-1,b[1]+.2),(cuff[0]-1,cuff[1]-.7),2.1,1.6,pbase)
        if cuff[1]-b[1]>5:
            dr.line((x-2,round(cuff[1])-2,x+1,round(cuff[1])-2),fill=plit)
    # thigh extends down to project knee, but if knee covers ankle, preserve readable boot toe
    visible_knee=min(ky,ey-1)
    bb=(b[0],visible_knee)
    band(dr,a,bb,5.1,4.6,pdeep)
    band(dr,(a[0],a[1]+.5),bb,4.4,3.8,pbase)
    if visible_knee-round(a[1])>5:
        dr.line((x-3,round(a[1])+4,x-2,visible_knee-4),fill=plit)
        dr.line((x+2,round(a[1])+2,x+2,visible_knee-3),fill=pmed)
    poly(dr,[(x-3,a[1]+2),(x-1,a[1]+1),(x-1,visible_knee-3),(x-3,visible_knee-1)],plit)
    dr.line((x+3,round(a[1])+2,x+3,max(round(a[1])+2,visible_knee-2)),fill=pmed)
    # pixel knee patch: repeat its size, foreshorten just one row when bending
    if visible_knee-round(a[1])>6:
        py=visible_knee-3
        dr.rectangle((kx-2,py,kx+1,py+2),fill=patchdark)
        dr.line((kx-1,py-1,kx+1,py-1),fill=patchdark)
        dr.line((kx-2,py,kx,py),fill=patch)
        dr.point((kx-1,py),fill=patchlight)
        dr.point((kx+1,py+2),fill=pmed)
    # cuff shading behind visible knee when bent
    if ey-visible_knee<4:
        dr.line((x-2,visible_knee,x+2,visible_knee),fill=pdeep)
def draw_arm(dr,j,i,shift):
    # The approved upper sleeve is conserved. Only the forearm is articulated.
    sign=-1 if j==0 else 1; x=31.5+sign*14
    phase=(i+4*j)%8
    t=[-3,-2,0,2,3,2,0,-2][phase]
    c=(x,48+shift);hand=(x+sign*.3,59+shift+t)
    band(dr,c,hand,3.2,3.3,bootdark)
    band(dr,(c[0],c[1]+1),hand,2.5,2.5,skinbase)
    band(dr,(c[0]+sign*.9,c[1]+2),(hand[0]+sign*.8,hand[1]-1),1.1,1.2,skinlight)
    band(dr,(c[0]-sign*.9,c[1]+1),(hand[0]-sign,hand[1]),.9,.9,skinmid)
    ellipse(dr,hand,3.5,3.0,bootdark)
    ellipse(dr,(hand[0],hand[1]-.3),2.7,2.3,skinbase)
    dr.line((round(hand[0]-sign),round(hand[1]),round(hand[0]-sign),round(hand[1]+1)),fill=skindark)
    dr.point(roundp((hand[0]+sign,hand[1]-1)),fill=skinlight)
    dr.point(roundp((hand[0]+sign,hand[1])),fill=skinmid)
def draw_arm_original(dr,j,i,shift):
    # The approved static fist is an exact pixel cluster, not an ellipse
    # or an independently redesigned silhouette. Preserve its knuckles
    # and thumb; the forearm only changes projected length.
    left=j==0
    xmin,xmax=(13,21) if left else (41,49)
    phase=(i+4*j)%8
    off=[-2,-1,0,1,2,1,0,-1][phase]
    # Between the fixed sleeve edge and the hand, map the 6 native rows
    # as a coherent foreshortened forearm. Copy original colors exactly.
    length=6+off
    for y in range(50,50+length):
        sy=50+min(5,round((y-50)*5/max(1,length-1)))
        for x in range(xmin,xmax+1):
            px=original.getpixel((x,sy))
            if px[3]:dr.point((x,y+shift),fill=px)
    for sy in range(56,65):
        for x in range(xmin,xmax+1):
            px=original.getpixel((x,sy))
            if px[3]:dr.point((x,sy+shift+off),fill=px)
def art(i,legs):
    shift=round((35.2-hip_z[i])*VERT)
    # Editable layers remain anatomically meaningful; closer limb is put on top.
    # The small frontal knee rotation never causes a leg to occlude the other.
    layers={}
    def layer(name):
        im=Image.new('RGBA',(W,H));layers[name]=im;return im
    for j,name in enumerate(['Perna esquerda (tela)','Perna direita (tela)']):
        draw_leg(ImageDraw.Draw(layer(name)),legs[j],j)
    pelvis=layer('Quadril e cintura')
    for y in range(54,63):
        for x in range(21,42):
            p=original.getpixel((x,y))
            if p[3] and (22<=x<=40 or y<59):pelvis.putpixel((x,y+shift),p)
    for j,name in enumerate(['Braco esquerdo (tela)','Braco direito (tela)']):
        (draw_arm_original if HANDS_ORIGINAL else draw_arm)(ImageDraw.Draw(layer(name)),j,i,shift)
    core=layer('Cabeca e tronco originais')
    for y in range(6,57):
        for x in range(W):
            if y<=49 or (22<=x<=40 and y<=56):
                p=original.getpixel((x,y))
                if p[3]:core.putpixel((x,y+shift),p)
    im=Image.new('RGBA',(W,H))
    for part in layers.values():im.alpha_composite(part)
    assert all(c in palette for c in im.get_flattened_data())
    return im,layers
poses=[geometry(i) for i in range(8)]
verify(poses)
dummies=[dummy(i,p) for i,p in enumerate(poses)]
sheet(dummies,O/'01_Modelo_Estrutural.png','Estudo anatômico • caminhada frontal')
save_aseprite(O/'01_Modelo_Estrutural.aseprite',dummies,100,'Anatomia')
dummies[0].save(O/'01_Modelo_Estrutural.gif',save_all=True,append_images=dummies[1:],duration=100,loop=0,disposal=2)
(O/'geometria.json').write_text(json.dumps({'projection':{'depth':DEP,'height':VERT,'ground_y':G},'lengths':{'thigh':THIGH,'shin':SHIN},'frames':poses},indent=2))
frames=[]; editable=[]
for i,p in enumerate(poses):
    im,parts=art(i,p);frames.append(im);editable.append(parts)
    im.save(O/f'Frente_{i+1:02}.png')
    assert im.getbbox()[0]>=0 and im.getbbox()[3]<H
    (O/f'Frente_{i+1:02}.json').write_text(json.dumps({'width':W,'height':H,'pivot':[32,90],'sha256_rgba':hashlib.sha256(im.tobytes()).hexdigest(),'pixels':[[list(im.getpixel((x,y))) for x in range(W)] for y in range(H)]},separators=(',',':')))
sheet(frames,O/('02_Caminhada_V3b.png' if HANDS_ORIGINAL else '02_Caminhada_V3.png'),'Fazenda do Cerrado • V3b — punhos originais' if HANDS_ORIGINAL else 'Fazenda do Cerrado • V3 — candidato')
save_aseprite(O/('Caminhada_Frente_V3b.aseprite' if HANDS_ORIGINAL else 'Caminhada_Frente_V3.aseprite'),frames,100,layers=editable)
frames[0].resize((W*4,H*4),Image.Resampling.NEAREST).save(O/('02_Caminhada_V3b.gif' if HANDS_ORIGINAL else '02_Caminhada_V3.gif'),save_all=True,append_images=[im.resize((W*4,H*4),Image.Resampling.NEAREST) for im in frames[1:]],duration=100,loop=0,disposal=2)
print('Eight poses verified; native artwork and Aseprite cels checked.')
