from pathlib import Path
from PIL import Image
from hashlib import sha256
import json
D=Path(__file__).parent;s=json.loads((D/'tiles_solo.json').read_text())
pal=[tuple(bytes.fromhex(v[1:])) for v in s['palette_rgba']]
out=D/'reproduzido';out.mkdir(exist_ok=True)
atlases={q['file']:Image.new('RGBA',(q['width'],q['height'])) for q in [s['atlas'],s['transitions_atlas'],s['soil_transitions_atlas']]}
for name,t in s['tiles'].items():
 w,h=t['width'],t['height'];assert len(t['rows_rle'])==h and all(sum(n for _,n in row)==w for row in t['rows_rle'])
 pix=[pal[k] for row in t['rows_rle'] for k,n in row for _ in range(n)]
 im=Image.new('RGBA',(w,h));im.putdata(pix);assert sha256(im.tobytes()).hexdigest()==t['sha256_rgba'],name
 im.save(out/(name+'.png'));atlases[t['atlas']].paste(im,tuple(t['atlas_rect'][:2]))
for name,im in atlases.items():im.save(out/name)
print(f"{len(s['tiles'])} tiles e {len(atlases)} atlas reconstruídos.")
