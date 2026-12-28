# baixa relevo: fetch.py z lon0 lat0 lon1 lat1 [lista.pkl]
import mercantile,os,sys,time,urllib.request,concurrent.futures as cf,pickle
z=int(sys.argv[1]);ts=[]
for b in sys.argv[2:]: W,S,E,N=map(float,b.split(','));ts+=[(t.x,t.y) for t in mercantile.tiles(W,S,E,N,z)]
ts=[t for t in set(ts) if not(os.path.exists(p:=f'dem/{z}/{t[0]}/{t[1]}.png') and os.path.getsize(p)>0)]
def g(t):
    p=f'dem/{z}/{t[0]}/{t[1]}.png';os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(5):
        try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png',timeout=30).read();open(p,'wb').write(d);return 1
        except Exception as e: time.sleep(1+k)
    print('fail',t);return 0
print(z,len(ts));t0=time.time()
with cf.ThreadPoolExecutor(32) as ex: print(sum(ex.map(g,ts)),'ok',round(time.time()-t0))
