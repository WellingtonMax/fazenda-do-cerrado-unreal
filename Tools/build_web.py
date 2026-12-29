from pathlib import Path
import json,base64,sys
root=Path(__file__).resolve().parents[1]
web=root/'WebPreview'
assets={}
for entry in json.loads((root/'ArtRuntime/manifest.json').read_text()):
    path=root/'ArtRuntime'/entry['file']
    kind='audio/wav' if entry['kind']=='sound' else 'image/png'
    assets[entry['name']]={**entry,'data':f'data:{kind};base64,'+base64.b64encode(path.read_bytes()).decode()}
html=(web/'index.html').read_text().replace('/*ASSET_DATA*/','const ASSETS='+json.dumps(assets,separators=(',',':'))+';').replace('/*FARM_MODEL*/',(web/'farm.js').read_text()).replace('/*BROWSER_APP*/',(web/'app.js').read_text())
out=root/'Fazenda_do_Cerrado_Teste.html'
if '--check' in sys.argv:
    if not out.exists() or out.read_text(encoding='utf-8') != html:
        raise SystemExit('HTML desatualizado: execute python Tools/build_web.py e inclua o arquivo gerado no commit.')
else:
    out.write_text(html,encoding='utf-8',newline='\n')
print(out, out.stat().st_size)
