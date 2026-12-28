import os,json
D='/home/user/mc/mundos/icaro/data';o={}
for k in 'vhde':
    o[k]={z:' '.join(sorted(f.split('.')[0] for f in os.listdir(f'{D}/{k}/{z}'))) for z in sorted(os.listdir(f'{D}/{k}'),key=int)}
json.dump(o,open(f'{D}/indice.json','w'),separators=(',',':'));print({k:{z:len(s.split()) for z,s in v.items()} for k,v in o.items()},os.path.getsize(f'{D}/indice.json'))
