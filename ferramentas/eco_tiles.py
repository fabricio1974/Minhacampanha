src=open('raster_tiles.py').read().split("z,x0,y0,w,h=loadm('asia')")
exec(src[0]);
b=src[1];exec(b[b.index('def cut'):b.index('def demenc')]);exec(b[b.index('def aligned'):b.index('def eq')]);
z,x0,y0,w,h=loadm('asia');M=np.load('grid/asia_land.npy');E=np.load('grid/eco.npy')
E=E[...,::-1].copy()  # grava RGB: floresta, tipo, brejo
def eq(E):
    E=E.copy();E[...,2]=(E[...,2]//10)*10;E[...,0]=(E[...,0]//14)*14;return E
while z>=3:
    cut('e',z,eq(E),x0,y0,101,cv2.dilate(M,np.ones((9,9),np.uint8))>0)
    M,E=aligned(M,x0,y0),aligned(E,x0,y0);S=(M.shape[1]//2,M.shape[0]//2)
    ty=E[::2,::2,1].copy();E=cv2.resize(E,S,interpolation=cv2.INTER_AREA);E[...,1]=ty;M=(cv2.resize(M.astype(np.float32),S,interpolation=cv2.INTER_AREA)>.4).astype(np.uint8);x0//=2;y0//=2;z-=1
