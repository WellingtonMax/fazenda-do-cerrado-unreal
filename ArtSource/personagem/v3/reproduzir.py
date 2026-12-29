from pathlib import Path
from hashlib import sha256
from PIL import Image
import json
root=Path(__file__).parent
s=json.loads((root/'sprites.json').read_text())
palette={k:tuple(bytes.fromhex(v[1:])) for k,v in s['palette'].items()}
out=root/'reproduzido';out.mkdir(exist_ok=True)
atlas=Image.new('RGBA',(s['atlas']['width'],s['atlas']['height']),(0,0,0,0))
for name,a in s['sprites'].items():
    assert len(a['rows'])==a['height'] and all(len(row)==a['width'] for row in a['rows'])
    pixels=[palette[k] for row in a['rows'] for k in row]
    img=Image.new('RGBA',(a['width'],a['height']));img.putdata(pixels)
    assert sha256(img.tobytes()).hexdigest()==a['sha256_rgba'],name
    assert sum(p[3]>0 for p in pixels)==a['pixels_visible'],name
    img.save(out/(name+'.png'))
    atlas.paste(img,tuple(a['atlas_rect'][:2]))
atlas.save(out/s['atlas']['file'])
print('Matrizes e hashes dos oito sprites conferidos.')
