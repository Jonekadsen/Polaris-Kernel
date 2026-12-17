import datetime, json, os
from pathlib import Path
from image import sha

d = Path('dist')
ref = json.loads(Path('configs/reference.json').read_text())
new = json.loads((d/'image.json').read_text())
if sha((d/'.config').read_bytes()) != new['config']:
    raise ValueError('嵌入配置不符')
sources = {}
for line in Path('sources.lock').read_text().splitlines():
    key,repo,branch,commit = line.split()
    sources[key] = dict(repo='https://github.com/'+repo,branch=branch,commit=commit)
info = dict(date=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            device='polaris',linux='4.9.186',status='experimental',nova=dict(sources['nova'],version='3.0.0 builtin-new',code=30007),
            sources=sources,run=os.getenv('GITHUB_RUN_ID'), version=new['version'],
            features=['SukiSU Nova'],config=new['config'],
            same={k:ref[k]==new[k] for k in ref},
            same_dtb_set=sorted(x['hash'] for x in ref['dtbs']) == sorted(x['hash'] for x in new['dtbs']),
            hashes={f.name:sha(f.read_bytes()) for f in d.iterdir()
                    if f.name not in ('manifest.json','build.log','SHA256SUMS')})
(d/'manifest.json').write_text(json.dumps(info,indent=2))
print(info['same'])
