#!/usr/bin/env python3
"""Confere o mundo.json: ligações, ids, referências, imagens e cartas sobrepostas. Uso: python3 saber_confere.py [lista-de-palavras.txt]"""
import json, os, re, sys, unicodedata
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(A, '..', '..')
T = open(os.path.join(R, 'mundos/icaro/mundo.json'), encoding='utf8').read(); M = json.loads(T); erros = []
sa = lambda s: re.sub(r'\s+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower()).strip()
N, ids = {}, {}
def por(t, o):
    k = f"{t}:{o['id']}"
    if o['id'] in ids: erros.append('id repetido ' + o['id'])
    ids[o['id']] = 1; N[k] = o
def dentro(o):
    for x in o.get('npcs', []): por('npc', x)
    for x in o.get('locais', []): por('local', x)
for c, t in [('lugares', 'lugar'), ('dominios', 'dominio'), ('rotas', 'rota'), ('terras', 'terra'), ('organizacoes', 'org'), ('quadros', 'quadro')]:
    for o in M[c]: por(t, o); dentro(o)
for o in M['fichas']: por(o['tipo'], o)
nomes = {}
for k, o in N.items(): nomes.setdefault(sa(o['nome']), []).append(k)
for n, l in nomes.items():
    if len(l) > 1: erros.append(f'nome repetido {n}: {l}')
for a in re.findall(r'\[\[([^\[\]|]+)(?:\|[^\[\]]+)?\]\]', T.replace('\\"', '"')):
    if sa(a.split(' @ ')[0]) not in nomes: erros.append('ligação solta: ' + a)
def anda(o, c=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('segredo', 'segredos', 'exemplo'): erros.append('campo proibido ' + c + k)
            if k in ('ref', 'sede', 'a', 'b') and isinstance(v, str) and v and v not in N: erros.append(f'{c}{k} não existe: {v}')
            anda(v, c + k + '.')
    elif isinstance(o, list): [anda(v, c) for v in o]
    elif isinstance(o, str) and o.startswith('mundos/') and not os.path.exists(os.path.join(R, o)): erros.append('sem imagem ' + o)
anda(M)
for q in M['quadros']:
    C = [c for c in q['cartas'] if c['tipo'] != 'grupo']; I = {c['id'] for c in q['cartas']}
    for i, a in enumerate(C):
        for b in C[i + 1:]:
            if a['x'] < b['x'] + b['w'] and b['x'] < a['x'] + a['w'] and a['y'] < b['y'] + b['h'] and b['y'] < a['y'] + a['h']: erros.append(f"cartas sobrepostas {a['id']} {b['id']}")
    for s in q['setas']:
        if s['de'] not in I or s['para'] not in I: erros.append('seta solta ' + s['id'])
for o in M['organizacoes']:
    I = {m['id'] for m in o['membros']}
    for m in o['membros']:
        for x in m.get('pais', []) + m.get('par', []) + ([m['sup']] if m.get('sup') else []):
            if x not in I: erros.append('membro solto ' + x)
if len(sys.argv) > 1:
    for w in open(sys.argv[1], encoding='utf8').read().split('\n'):
        if w.strip() and sa(w) in sa(T): erros.append('palavra vetada: ' + w)
usadas = set(re.findall(r'imgs/([\w-]+\.webp)', T)); todas = {f for f in os.listdir(os.path.join(R, 'mundos/icaro/imgs')) if f.endswith('.webp')}
print('nós', len(N), {t: sum(k.startswith(t + ':') for k in N) for t in ('lugar', 'npc', 'local', 'org')}, 'imagens usadas', len(usadas), 'sobrando', sorted(todas - usadas))
print('\n'.join(erros) or 'tudo certo')
