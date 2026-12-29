from pathlib import Path
import hashlib,json,wave
from PIL import Image
R=Path(__file__).resolve().parents[1]; A=R/'ArtRuntime'; S=R/'ArtSource'
rows=json.loads((A/'manifest.json').read_text()); assert len(rows)==99
assert len(set(x['name'] for x in rows))==99
counts={k:sum(r['kind']==k for r in rows) for k in ['sprite','tileset','sound']};assert counts=={'sprite':85,'tileset':4,'sound':10}
for r in rows:
    p=A/r['file'];assert p.is_file()
    if r['kind']=='sound':
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
        with wave.open(str(p)) as w:assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==22050 and w.getnframes()>1000
    else:
        im=Image.open(p).convert('RGBA')
        assert list(im.size)==r['size'] and hashlib.sha256(im.tobytes()).hexdigest()==r['sha256']
        assert 0<=r['pivot'][0]<=im.width and 0<=r['pivot'][1]<=im.height
        if r['kind']=='tileset':assert im.width%64==im.height%64==0
for i,n in enumerate(['sul','sudeste','leste','nordeste','norte','noroeste','oeste','sudoeste']):
    assert Image.open(A/f'Idle_{i}.png').tobytes()==Image.open(S/'personagem/v3/sprites'/f'{n}.png').convert('RGBA').tobytes()
for n,src in [('Terrain','tiles_solo.png'),('GrassEdge','transicoes_grama_chao.png'),('SoilEdge','transicoes_chao_cultivavel.png')]:
    assert Image.open(A/(n+'.png')).tobytes()==Image.open(S/'solo/v06'/src).convert('RGBA').tobytes()
assert Image.open(A/'House.png').tobytes()==Image.open(S/'casa_v03/casa_neocolonial_v03.png').convert('RGBA').tobytes()
for n,p in enumerate(sorted((S/'enxada_sudeste_v03/png').glob('*.png')),1):
    assert Image.open(A/f'HoeSE_{n:02}.png').tobytes()==Image.open(p).convert('RGBA').tobytes()
assert len(list((S/'integracao_editaveis').glob('*.aseprite')))==28
print(f'{counts}, RGBA and hashes verified, source images preserved; 28 new editable documents')
