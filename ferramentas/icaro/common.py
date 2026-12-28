import numpy as np, math, pickle, shapely
from shapely import wkb
W,S,E,N=11.5,25.5,40.5,44.
def mx(lon): return (lon+180)/360
def my(lat):
    r=np.radians(lat); return (1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2
def lon(x): return x*360-180
def lat(y): return np.degrees(np.arctan(np.sinh(np.pi*(1-2*y))))
CAIXA=shapely.box(11.5,25.5,40.5,44.)
# onde há detalhe até o z10: Grécia com Creta e ilhas, e a costa do Egito
JP=shapely.unary_union([shapely.box(19.2,34.6,28.6,40.3),shapely.box(28.6,30.2,32.6,31.85)])
