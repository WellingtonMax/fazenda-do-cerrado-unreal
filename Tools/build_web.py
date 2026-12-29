from pathlib import Path
import json,base64,mimetypes
root=Path(__file__).resolve().parents[1]
web=root/'WebPreview'
assets={}
for entry in json.loads((root/'ArtRuntime/manifest.json').read_text()):
    path=root/'ArtRuntime'/entry['file']
    kind='audio/wav' if entry['kind']=='sound' else 'image/png'
    assets[entry['name']]={**entry,'data':f'data:{kind};base64,'+base64.b64encode(path.read_bytes()).decode()}
html=(web/'index.html').read_text().replace('/*ASSET_DATA*/','const ASSETS='+json.dumps(assets,separators=(',',':'))+';').replace('/*FARM_MODEL*/',(web/'farm.js').read_text()).replace('/*BROWSER_APP*/',(web/'app.js').read_text())
out=root.parent/'Fazenda_do_Cerrado_Teste.html'
out.write_text(html)
print(out, out.stat().st_size)
