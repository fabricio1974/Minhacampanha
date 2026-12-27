import mercantile,os,sys,urllib.request,concurrent.futures as cf,subprocess,time
z=int(sys.argv[1]); W,S,E,N=map(float,sys.argv[2:6])
ts=list(mercantile.tiles(W,S,E,N,z))
print(z,len(ts))
urls=[]
for t in ts:
    p=f'dem/{z}/{t.x}/{t.y}.png'
    if os.path.exists(p) and os.path.getsize(p)>0: continue
    os.makedirs(os.path.dirname(p),exist_ok=True)
    urls.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t.x}/{t.y}.png',p))
def g(a):
    for k in range(4):
        r=subprocess.run(['curl','-s','-f','-m','40','-o',a[1],a[0]])
        if r.returncode==0: return 1
        time.sleep(1)
    print('fail',a); return 0
with cf.ThreadPoolExecutor(24) as ex: print(sum(ex.map(g,urls)),'ok')
