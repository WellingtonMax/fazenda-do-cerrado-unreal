from pathlib import Path
from PIL import Image
from hashlib import sha256
import json
d=Path(__file__).parent;s=json.loads((d/'casa_neocolonial_v03.json').read_text())
p=[tuple(bytes.fromhex(c[1:])) for c in s['palette_rgba']]
assert len(s['rows_rle'])==s['height'] and all(sum(n for _,n in row)==s['width'] for row in s['rows_rle'])
pix=[p[k] for row in s['rows_rle'] for k,n in row for _ in range(n)]
im=Image.new('RGBA',(s['width'],s['height']));im.putdata(pix)
assert sha256(im.tobytes()).hexdigest()==s['sha256_rgba'];im.save(d/'casa_reproduzida.png')
print('Todos os pixels conferem.')
