# terreno suavizado que a câmera acompanha: z6, uma célula a cada ~4 km
import numpy as np,cv2
from PIL import Image
W=np.zeros((7*256,7*256),np.float32);B='/home/user/mc/mundos/icaro/data/d/6/'
import os
for x in range(33,40):
    for y in range(23,30):
        f=f'{B}{x}_{y}.webp'
        if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)[2:258,2:258];W[(y-23)*256:(y-22)*256,(x-33)*256:(x-32)*256]=a[...,0]*256+a[...,1]
m=cv2.GaussianBlur(W,(0,0),2.0);W=cv2.resize(m,(W.shape[1]//2,W.shape[0]//2),interpolation=cv2.INTER_AREA);print(W.max(),W.shape)
o=np.clip(W/12+.5,0,255).astype(np.uint8);Image.fromarray(np.dstack([o]*3)).save('/home/user/mc/mundos/icaro/data/alto.webp',lossless=True,method=6);print(os.path.getsize('/home/user/mc/mundos/icaro/data/alto.webp')//1024,'KB')
