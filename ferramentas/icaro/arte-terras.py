# corta as fotos de arte-terras.mjs para o painel: python3 arte-terras.py pasta  -> mundos/icaro/assets/terras/<uso>.webp (240x180)
import sys,os,glob
from PIL import Image,ImageEnhance
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','mundos/icaro/assets/terras');os.makedirs(S,exist_ok=True)
for f in glob.glob(sys.argv[1]+'/*.png'): i=Image.open(f).convert('RGB').crop((40,60,600,480)).resize((240,180),Image.LANCZOS);ImageEnhance.Contrast(i).enhance(1.08).save(f'{S}/{os.path.basename(f)[:-4]}.webp',quality=86,method=6)
