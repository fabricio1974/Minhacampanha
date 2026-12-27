import pickle,sys,os,subprocess,concurrent.futures as cf,time
z=int(sys.argv[1]);L=pickle.load(open(f'tiles_jp_{z}.pkl','rb'))
s=set()
for x,y in L:
    for dx in(-1,0,1):
        for dy in(-1,0,1): s.add((x+dx,y+dy))
print(len(s))
def g(t):
    p=f'dem/{z}/{t[0]}/{t[1]}.png'
    if os.path.exists(p) and os.path.getsize(p): return 1
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(4):
        if subprocess.run(['curl','-s','-f','-m','40','-o',p,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png']).returncode==0:return 1
        time.sleep(1)
    print('fail',t);return 0
with cf.ThreadPoolExecutor(24) as ex:print(sum(ex.map(g,s)))
