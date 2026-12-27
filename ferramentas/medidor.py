import json,glob,numpy as np,sys,math
def dec(a,s):
    a=np.array(a,float).reshape(-1,s); a[:,:2]=np.cumsum(a[:,:2],0); return a
def na_agua(V,p):
    # ponta dentro do mar: paridade contra os contornos de terra
    c=False;x,y=p
    for r in V.get('f') or []:
        a=dec(r,2);b=np.roll(a,-1,0);k=(a[:,1]>y)!=(b[:,1]>y)
        if k.any(): c^=bool((x<(b[k,0]-a[k,0])*(y-a[k,1])/(b[k,1]-a[k,1])+a[k,0]).sum()%2)
    return not c
def segd(p,A,B):
    d=B-A; l=(d**2).sum(1); l[l==0]=1e-9; t=np.clip(((p-A)*d).sum(1)/l,0,1); q=A+d*t[:,None]; return np.hypot(*(q-p).T),t
def run(R,z,key,scale):
    fs=glob.glob(f'{R}/data/v/{z}/*.json'); tot=0; g=[]; ex=[]
    for f in fs:
        V=json.load(open(f)); rs=V.get(key) or []
        if not rs: continue
        rv=[dec(r,3) for r in rs]; k=512/4096*scale
        A=[];B=[];W=[];I=[]
        for i,r in enumerate(rv):
            if len(r)<2: continue
            A.append(r[:-1,:2]);B.append(r[1:,:2]);W.append(np.maximum(r[:-1,2],r[1:,2])/10);I.append(np.full(len(r)-1,i))
        A=np.concatenate(A);B=np.concatenate(B);W=np.concatenate(W);I=np.concatenate(I)
        CA=[];CB=[]
        for kk in ('c','kl'):
            for c in V.get(kk) or []:
                c=dec(c,2)
                if len(c)>1: CA.append(c[:-1]);CB.append(c[1:])
        CA=np.concatenate(CA) if CA else None; CB=np.concatenate(CB) if CB is not None and len(CB) else None
        for i,r in enumerate(rv):
            if len(r)<3: continue
            e=r[0] if r[0,2]>=r[-1,2] else r[-1]; p=e[:2]
            if not (150<p[0]<3946 and 150<p[1]<3946) or e[2]/10<1.0: continue
            tot+=1
            m=I!=i; d,_=segd(p,A[m],B[m]); gap=(d*k-W[m]/2*1).min() if m.any() else 999
            if CA is not None and segd(p,CA,CB)[0].min()*k<14: continue
            if gap>1.5 and na_agua(V,p): continue
            if gap>1.5: g.append(gap); ex.append((gap,e[2]/10,f.split('/')[-1][:-5],p[0],p[1]))
    g=np.array(g); print(R,'z',z,key,'fozes',tot,'soltas >1,5px',len(g),'%.1f%%'%(100*len(g)/max(tot,1)),'entre 1,5 e 25px:',int((g<25).sum()),'mediana %.1f'%np.median(g[g<25]) if (g<25).any() else '')
    return ex
for R in ('/home/claude/minhacampanha',):
    for z,key,s in ((8,'r',1),(9,'r',1),(10,'r',1),(10,'r1',2)):
        ex=run(R,z,key,s)
        if z==10:
            ex=[e for e in ex if e[0]<25]; ex.sort(key=lambda e:-e[1]); 
            for gp,w,t,x,y in ex[:7]:
                X,Y=map(int,t.split('_')); X=(X+x/4096)/1024; Y=(Y+y/4096)/1024
                print('   ',key,'gap %.1f larg %.1f'%(gp,w),'%.3f %.3f'%(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y)))),X*360-180))
