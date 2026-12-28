# lê Overture por intervalos HTTP, só as faixas que tocam a caixa: ovt.py tema tipo saida lon0 lat0 lon1 lat1 colunas...
import sys,os,io,re,subprocess,time,pickle,urllib.request,xml.etree.ElementTree as ET,concurrent.futures as cf
import pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc
B='https://overturemaps-us-west-2.s3.amazonaws.com/';REL='release/2026-12-16.0/'
def get(u,r=None):
    for k in range(4):
        try:
            q=urllib.request.Request(u,headers={'Range':r} if r else {});return urllib.request.urlopen(q,timeout=60).read()
        except Exception as e: err=e;time.sleep(1+k)
    raise err
def lista(p):
    x=get(B+'?list-type=2&prefix='+p).decode();return [(k,int(s)) for k,s in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',x)]
class F(io.RawIOBase):
    def __init__(s,k,n): s.u=B+k;s.n=n;s.p=0;s.c=None
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def size(s):return s.n
    def read(s,n=-1):
        if n is None or n<0:n=s.n-s.p
        n=min(n,s.n-s.p)
        if n<=0:return b''
        d=get(s.u,f'bytes={s.p}-{s.p+n-1}');s.p+=len(d);return d
def ler(tema,tipo,box,cols):
    x0,y0,x1,y1=box;L=lista(f'{REL}theme={tema}/type={tipo}/');print(tipo,len(L),'arquivos',flush=True)
    def um(a):
        k,n=a;f=pq.ParquetFile(F(k,n),pre_buffer=True,buffer_size=0);m=f.metadata;ix={m.row_group(0).column(i).path_in_schema:i for i in range(m.num_columns)};G=[]
        for g in range(m.num_row_groups):
            r=m.row_group(g);s=lambda c:r.column(ix['bbox.'+c]).statistics
            if s('xmin').min>x1 or s('xmax').max<x0 or s('ymin').min>y1 or s('ymax').max<y0: continue
            G.append(g)
        if not G:return None
        T=[]
        for g in G:
            t=f.read_row_group(g,columns=cols+['bbox']);b=t['bbox'].combine_chunks();q=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),x1),pc.greater_equal(b.field('xmax'),x0)),pc.and_(pc.less_equal(b.field('ymin'),y1),pc.greater_equal(b.field('ymax'),y0)));t=t.filter(q)
            if len(t):T.append(t.drop(['bbox']))
        return pa.concat_tables(T) if T else None
    with cf.ThreadPoolExecutor(10) as ex:R=[r for r in ex.map(um,L) if r is not None]
    return pa.concat_tables(R)
if __name__=='__main__':
    t=time.time();tema,tipo,out=sys.argv[1:4];box=list(map(float,sys.argv[4:8]));T=ler(tema,tipo,box,sys.argv[8:]);pq.write_table(T,out);print(out,len(T),round(time.time()-t),'s',os.path.getsize(out)//1024,'KB')
