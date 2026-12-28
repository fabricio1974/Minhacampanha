#!/usr/bin/env python3
"""Prepara as imagens do mundo do Ícaro: rosto quadrado, corpo inteiro e lugares, em webp.

Uso: python3 saber_imagens.py <db.json> <pasta com assets/camp> <pasta das figuras públicas>
Os recortes de rosto foram marcados à mão, em frações da imagem: centro x, centro y, lado (fração da largura).
"""
import json, os, sys
from PIL import Image

DB, CAMP, FIG = sys.argv[1:4]
SAI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'icaro', 'imgs')
os.makedirs(SAI, exist_ok=True)
db = json.load(open(DB, encoding='utf8'))
cred = {}

def fonte(ref):
    if '/' in ref and ref.split('/')[0] in ('known', 'people', 'places'):
        d = db[ref]
        return os.path.join(CAMP, os.path.basename(d['img'])), d.get('credit', '')
    if ref.startswith('fig:'):
        return os.path.join(FIG, ref[4:] + '.jpg'), ''
    return os.path.join(CAMP, ref + '.jpg'), ''

def grava(im, nome, q=84):
    im.save(os.path.join(SAI, nome + '.webp'), 'WEBP', quality=q, method=6)

def pessoa(slug, ref, cx, cy, lado, apara=0.0):
    f, c = fonte(ref)
    im = Image.open(f).convert('RGB')
    if apara:                                     # tira os cantos arredondados do arquivo
        w, h = im.size; a = int(w * apara); im = im.crop((a, a, w - a, h - a))
        cx = (cx * w - a) / (w - 2 * a); cy = (cy * h - a) / (h - 2 * a); lado = lado * w / (w - 2 * a)
    w, h = im.size
    s = min(lado * w, w, h)
    x = min(max(cx * w - s / 2, 0), w - s); y = min(max(cy * h - s / 2, 0), h - s)
    r = im.crop((round(x), round(y), round(x + s), round(y + s))).resize((480, 480), Image.LANCZOS)
    if not slug.endswith('-asas'): grava(r, slug)
    if slug == 'nyx': im = im.crop((0, 0, w, round(h * .41))); h = im.size[1]      # só o alto da figura
    if h > 1100: im = im.resize((round(w * 1100 / h), 1100), Image.LANCZOS)
    grava(im, slug + '-inteira')
    cred[slug] = c

def lugar(slug, ref):
    f, c = fonte(ref)
    im = Image.open(f).convert('RGB'); w, h = im.size
    k = min(1, 1600 / w, 1700 / h)
    if k < 1: im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    grava(im, slug, 82)
    cred[slug] = c


G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saber_recortes.json'), encoding='utf8'))
for slug, (ref, cx, cy, l, apara) in G['pessoas'].items(): pessoa(slug, ref, cx, cy, l, apara)
for slug, ref in G['lugares'].items(): lugar(slug, ref)

with open(os.path.join(SAI, 'CREDITOS.md'), 'w', encoding='utf8') as o:
    o.write('# Créditos das imagens\n\nImagens de referência reunidas para a mesa. Os direitos são dos autores de cada uma.\n\n')
    for s in sorted(cred): o.write(f'- `{s}.webp`: {cred[s] or "arte via Pinterest"}\n')
print(len(cred), 'imagens')
