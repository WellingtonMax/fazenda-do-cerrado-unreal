"""Create RGBA Aseprite documents for NEW integration art; originals remain unmodified."""
from pathlib import Path
from PIL import Image
from struct import pack,unpack_from
import zlib,json
R=Path(__file__).resolve().parents[1];A=R/'ArtRuntime';O=R/'ArtSource'/'integracao_editaveis';O.mkdir(exist_ok=True)
def chunk(t,p):return pack('<IH',len(p)+6,t)+p
def string(s):
    b=s.encode('utf8');return pack('<H',len(b))+b
def write(name,names,duration):
    ims=[Image.open(A/(n+'.png')).convert('RGBA') for n in names];w,h=ims[0].size
    assert all(im.size==(w,h) for im in ims)
    layer=chunk(0x2004,pack('<HHHHHHB',3,0,0,0,0,0,255)+bytes(3)+string(name))
    frames=[]
    for i,im in enumerate(ims):
        cel=chunk(0x2005,pack('<HhhBHh',0,0,0,255,2,0)+bytes(5)+pack('<HH',w,h)+zlib.compress(im.tobytes(),9))
        chunks=[layer,cel] if i==0 else [cel]
        frames.append(pack('<IHHH2xI',16+sum(map(len,chunks)),0xF1FA,len(chunks),duration,len(chunks))+b''.join(chunks))
    header=pack('<IHHHHHIHIIB3xHBBhhHH',128+sum(map(len,frames)),0xA5E0,len(frames),w,h,32,1,duration,0,0,0,0,1,1,0,0,64,64)+bytes(84)
    assert len(header)==128
    data=header+b''.join(frames);(O/(name+'.aseprite')).write_bytes(data)
    pos=128
    for im in ims:
        fs,magic,n,_=unpack_from('<IHHH',data,pos); assert magic==0xF1FA
        p=pos+16
        for j in range(n):
            length,kind=unpack_from('<IH',data,p)
            if kind==0x2005:
                assert zlib.decompress(data[p+26:p+length])==im.tobytes()
            p+=length
        assert p==pos+fs;pos+=fs
    assert pos==len(data)
for i in range(8):write(f'Caminhada_{i}',[f'Walk_{i}_{j}' for j in range(4)],110)
write('Porta',[f'Door_{i}' for i in range(4)],100)
for n in ['Shadow','InteriorTiles','Bed','Kitchen','Table','Chest','Shelf','Tree','Rock','Weed','Crop_1','Crop_2','Target','Tool_Hoe','Tool_Axe','Tool_Pickaxe','Tool_Sickle','Tool_Water','Tool_Seed']:
    write(n,[n],100)
print(f'{len(list(O.glob("*.aseprite")))} documentos editáveis verificados.')
