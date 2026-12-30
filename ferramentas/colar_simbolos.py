# Cola em assets/arvores.webp os símbolos feitos por simbolos3d.mjs, no mesmo lugar dos antigos: contorno a pena da grossura das árvores e sombra no chão.
# Uso: python3 ferramentas/colar_simbolos.py pasta [base.webp]
import json, os, sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageEnhance
R = Path(__file__).resolve().parent.parent / ('mundos/icaro' if os.environ.get('PERFIL') == 'icaro' else ''); pasta = Path(sys.argv[1]); base = Path(sys.argv[2]) if len(sys.argv) > 2 else R / 'assets/arvores.webp'
J = json.loads((R / 'assets/arvores.json').read_text()); N, CEL, TINTA = J['n'], 256, (51, 33, 19); A = Image.open(base).convert('RGBA'); K = 4
MAIOR = {'h': 1.22, 'A': 1.15, 'M': 1.16, 'O': 1.12, 'L': 1.1, 'R': 1.12}
def cel(i): return (i % N * CEL, i // N * CEL, i % N * CEL + CEL, i // N * CEL + CEL)
def solido(c): return c.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
def arvore(i, alto): c = A.crop(cel(i)); c = c.crop(solido(c)); return c.resize((round(c.width * alto / c.height), round(alto)), Image.LANCZOS)
for f in sorted(pasta.glob('*.png')):
    q, n = f.stem[:-1], int(f.stem[-1]); i = J['q'][q][n]; velho = A.crop(cel(i)); b = solido(velho); e = MAIOR.get(q, 1.06 if q.startswith('cid') else 1)
    im = Image.open(f); im = im.crop(im.getbbox()); L, H = min(236, max(b[2] - b[0], (b[3] - b[1]) * .9) * e), min(232, (b[3] - b[1]) * e); k = min(L / im.width, H / im.height); w, h = max(1, round(im.width * k)), max(1, round(im.height * k)); pe = b[3] if q != 'ilha' else b[3]
    g = im.resize((w * K, h * K), Image.LANCZOS); g = Image.blend(g.convert('RGB'), g.convert('RGB').filter(ImageFilter.MinFilter(5)), .36).convert('RGBA'); al = im.resize((w * K, h * K), Image.LANCZOS).getchannel('A'); g.putalpha(al)
    T = Image.new('RGBA', (CEL * K, CEL * K), (0, 0, 0, 0)); x = (CEL * K - w * K) // 2; y = pe * K - h * K; T.paste(g, (x, y)); a = T.getchannel('A').point(lambda v: 255 if v > 110 else 0)
    fora = a.filter(ImageFilter.MaxFilter(2 * 4 + 1)).filter(ImageFilter.MaxFilter(2 * 4 + 1)).filter(ImageFilter.GaussianBlur(1.6))                      # contorno: cerca de 2 pontos
    P = Image.new('RGBA', T.size, TINTA + (0,)); P.putalpha(fora); P.alpha_composite(T); P = P.resize((CEL, CEL), Image.LANCZOS)
    S = Image.new('L', (CEL, CEL), 0)
    if q != 'ilha': ImageDraw.Draw(S).ellipse((128 - w * .50, pe - h * .11 - 6, min(252, 128 + w * .58), min(254, pe + 7)), fill=118); S = S.filter(ImageFilter.GaussianBlur(5))
    O = Image.new('RGBA', (CEL, CEL), (74, 50, 26, 0)); O.putalpha(S)
    if q == 'ilha': [P.alpha_composite(t, (round(128 + dx - t.width / 2), round(pe - h + dy - t.height))) for t, dx, dy in [(arvore(0, 78), -14, 30), (arvore(2, 60), 24, 36)][: 2 if n != 1 else 1]]
    if q == 'cris': r, gg, bb, aa = P.split(); P = Image.merge('RGBA', (r.point(lambda v: v * .82), gg.point(lambda v: v * .66), bb.point(lambda v: v * .93), aa))
    O.alpha_composite(P); A.paste(O, cel(i))
for i, s in [] if os.environ.get('PERFIL') == 'icaro' else [(i, .70) for i in J['q'].get('cogu', [])] + [(i, .74) for i in J['q'].get('fada', [])] + [(i, .8) for i in J['q'].get('cact', [])]:
    c = A.crop(cel(i)); al = c.getchannel('A'); c = ImageEnhance.Color(c.convert('RGB')).enhance(s).convert('RGBA'); c.putalpha(al); A.paste(c, cel(i))
A.save(R / 'assets/arvores.webp', quality=88, method=6, alpha_quality=92); print((R / 'assets/arvores.webp').stat().st_size)

# As gravuras em sépia da lista de arquiteturas (assets/marcos): as quatro que não vinham de gravura antiga saem dos mesmos modelos
if os.environ.get('PERFIL') != 'icaro':
    for e in ('feerica', 'fungos', 'gelo', 'gigante'):
        for n, t in ((0, 'g'), (1, 'p')):
            im = Image.open(pasta / f'cid_{e}{n}.png'); im = im.crop(im.getbbox()); k = 152 * 4 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); al = im.getchannel('A')
            c = im.convert('RGB').filter(ImageFilter.MinFilter(3)).convert('L').point(lambda v: max(0, min(255, int((v - 62) * 1.5)))); T = [tuple(round(a + (b - a) * (v / 255) ** .9) for a, b in zip((48, 27, 12), (243, 226, 188))) for v in range(256)]; g = Image.merge('RGB', [c.point([p[i] for p in T]) for i in range(3)]).convert('RGBA'); g.putalpha(al)
            M = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0)); M.paste(g, (40, 40)); a = M.getchannel('A').point(lambda v: 255 if v > 110 else 0); B = Image.new('RGBA', M.size, (246, 232, 200, 0)); B.putalpha(a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: round(v * .8))); K2 = Image.new('RGBA', M.size, (48, 27, 12, 0)); K2.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.6))); B.alpha_composite(K2); B.alpha_composite(M)
            B.resize((B.width // 4, B.height // 4), Image.LANCZOS).save(R / f'assets/marcos/{e}-{t}.webp', quality=90, method=6)
