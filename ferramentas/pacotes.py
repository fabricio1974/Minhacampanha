# Junta os arquivos do terreno de perto (níveis 8 a 10) em pacotes de quatro ladrilhos irmãos, com a altitude arredondada onde o olho não vê.
# Uso: python3 ferramentas/pacotes.py            refaz data/p e data/pacotes.json a partir de data/{d,e,h,v}
#      python3 ferramentas/pacotes.py ramos <sha do ramo terreno> <sha do ramo tinta>   anota em data/pacotes.json de onde o servidor rápido (jsDelivr) lê
# Os ramos `terreno` (cópia de data/p) e `tinta` (cópia de data/tinta) existem só para o jsDelivr, que não atende repositório com mais de 50 MB. Mudou data/p ou data/tinta: refaça o ramo e rode `ramos` de novo
# Pacote: 4 bytes com o tamanho do índice, o índice em JSON {"d/8/224_100": [início, tamanho], ...} e os arquivos em seguida. O contorno (v) vai comprimido com deflate.
# O nome leva os 8 primeiros algarismos do SHA-256 do conteúdo: pacote novo, nome novo, e o navegador pode guardar o antigo para sempre.
import glob, hashlib, io, json, os, re, struct, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); N = (8, 9, 10); F = 8

def alt(z, x, y):
    f = f'{D}/d/{z}/{x}_{y}.webp'
    if not os.path.exists(f): return None
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.int32); return a[..., 0] * 256 + a[..., 1]

# o passo depende de quanto o terreno sobe em volta: 1 m na planície, onde qualquer degrau aparece, até 16 m na serra. Os vizinhos entram na conta para as emendas casarem
def altitude(z, x, y):
    t = alt(z, x, y); g = np.pad(t, F - 2, mode='edge')
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            v = (i or j) and alt(z, x + i, y + j)
            if v is None or v is False or isinstance(v, int): continue
            a0, b0 = F + 256 * i, F + 256 * j; X0, X1 = max(0, a0), min(256 + 2 * F, a0 + 256); Y0, Y1 = max(0, b0), min(256 + 2 * F, b0 + 256)
            g[Y0:Y1, X0:X1] = v[Y0 - b0 + 2:Y1 - b0 + 2, X0 - a0 + 2:X1 - a0 + 2]
    q = g.astype(np.float32); k = np.ones((11, 11)); r = cv2.dilate(q, k) - cv2.erode(q, k); s = np.select([r < 20, r < 60, r < 170, r < 600], [1, 2, 4, 8], 16) * (11 - z)          # de mais longe, a célula é maior e o degrau some antes
    h = np.where(g > 0, np.maximum(1, np.round(g / s) * s), 0).astype(np.int32)[F - 2:F + 258, F - 2:F + 258]
    a = np.zeros((260, 260, 3), np.uint8); a[..., 0] = h >> 8; a[..., 1] = h & 255; b = io.BytesIO(); Image.fromarray(a).save(b, 'WEBP', lossless=True, quality=80, method=5, exact=True); return b.getvalue()

def pacote(a):
    z, X, Y = a; dir, corpo = {}, b''
    for i in range(4):
        x, y = 2 * X + (i & 1), 2 * Y + (i >> 1)
        for k in 'dehv':
            f = f'{D}/{k}/{z}/{x}_{y}.' + ('json' if k == 'v' else 'webp')
            if not os.path.exists(f) or k == 'h' and z == 10: continue
            if k == 'v': c = zlib.compressobj(9, zlib.DEFLATED, -15); b = c.compress(open(f, 'rb').read()) + c.flush()
            else: b = altitude(z, x, y) if k == 'd' else open(f, 'rb').read()
            dir[f'{k}/{z}/{x}_{y}'] = [len(corpo), len(b)]; corpo += b
    j = json.dumps(dir, separators=(',', ':')).encode(); return a, struct.pack('<I', len(j)) + j + corpo

if __name__ == '__main__':
    P = f'{D}/p'; I = f'{D}/pacotes.json'
    if sys.argv[1:2] == ['ramos']:
        d = json.load(open(I)); d['rapido'], d['longe'] = [f'https://cdn.jsdelivr.net/gh/fabricio1974/Minhacampanha@{s}/' for s in sys.argv[2:4]]; json.dump(d, open(I, 'w'), separators=(',', ':')); sys.exit()
    L = sorted({(z, int(m[1]) >> 1, int(m[2]) >> 1) for z in N for k in 'dehv' for f in glob.glob(f'{D}/{k}/{z}/*') if (m := re.match(r'(\d+)_(\d+)\.', os.path.basename(f)))})
    os.makedirs(P, exist_ok=True); O = {}; antes = set(os.listdir(P)); tot = 0
    with ProcessPoolExecutor() as E:
        for (z, X, Y), b in E.map(pacote, L, chunksize=4):
            s = hashlib.sha256(b).hexdigest()[:8]; n = f'{z}-{X}_{Y}.{s}.bin'; tot += len(b); O[f'{z}/{X}_{Y}'] = [s, len(b)]
            if n not in antes: open(f'{P}/{n}', 'wb').write(b)
            antes.discard(n)
    json.dump({'rapido': '', 'longe': '', 'p': O}, open(I, 'w'), separators=(',', ':')); [os.remove(f'{P}/{n}') for n in antes]; print(len(L), 'pacotes,', round(tot / 1e6, 1), 'MB;', 'antigos trocados:', len(antes))
