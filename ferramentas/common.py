import numpy as np, math, pickle, shapely
from shapely import wkb
W,S,E,N=118.,20.,156.,52.
def mx(lon): return (lon+180)/360
def my(lat):
    r=np.radians(lat); return (1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2
def lon(x): return x*360-180
def lat(y): return np.degrees(np.arctan(np.sinh(np.pi*(1-2*y))))
# poligono grosseiro do Japao (inclui Curilas do sul)
JP=shapely.Polygon([(122.5,23.6),(131.5,23.6),(143.5,23.6),(143.5,33),(142.6,36),(149.3,43.6),(149.3,45.8),(146.5,45.4),(145.2,44.8),(143.5,45.0),(142.3,45.75),(140.8,45.75),(138.6,42.5),(138.6,39),(135.5,37.6),(132.5,37.2),(131.5,35.6),(129.75,34.95),(129.0,34.65),(127.6,33.4),(127.5,31.5),(125.5,27.5),(122.5,25.2)])
