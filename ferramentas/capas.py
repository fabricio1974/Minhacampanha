# põe as fotos de data/exemplo no mundo de exemplo e as deixa leves
import json,os,glob
from PIL import Image
D='/home/claude/minhacampanha/data/';ex=json.load(open(D+'exemplo.json'))
for f in glob.glob(D+'exemplo/*.webp'):
    if os.path.getsize(f)>170e3: im=Image.open(f).convert('RGB');im.save(f,quality=68,method=6)
for l in ex['lugares']+ex['terras']:
    f=l['id'][3:]+'.webp'
    if os.path.exists(D+'exemplo/'+f): l['imgs']=[m for m in l.get('imgs',[]) if '/l-' in m['id']]+[dict(id='data/exemplo/'+f)]
json.dump(ex,open(D+'exemplo.json','w'),ensure_ascii=False,separators=(',',':'));print(sum('imgs' in l for l in ex['lugares']+ex['terras']),'com foto',sum(os.path.getsize(f) for f in glob.glob(D+'exemplo/*.webp'))//1024,'KB')
