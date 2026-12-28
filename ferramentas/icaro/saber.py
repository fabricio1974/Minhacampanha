#!/usr/bin/env python3
"""Monta mundos/icaro/mundo.json: o caderno do que o Ícaro sabe da região.

Uso: python3 saber.py [lugares-reais.json]
Os textos ficam em saber_lugares.py, saber_gente.py e saber_papeis.py.
Regra: só entra o que o Ícaro viu, ouviu ou aprendeu em jogo. `visto` diz se ele esteve lá ou conheceu.
"""
import json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
SAI = os.path.join(AQUI, '..', '..', 'mundos', 'icaro', 'mundo.json')
IMGS = os.path.join(AQUI, '..', '..', 'mundos', 'icaro', 'imgs')
COORD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'coordenadas.json')
P = {k: (v['p'] if isinstance(v, dict) else v) for k, v in json.load(open(COORD, encoding='utf8')).items()}
sys.path.insert(0, AQUI)

M = dict(v=1, titulo='Ícaro', subtitulo='Da Mani a Alexandria', lugares=[], dominios=[], rotas=[], terras=[],
         fichas=[], organizacoes=[], quadros=[], ligacoes=[], notas='', npcs=[], ganchos=[])

# nome curto usado nos textos → nome inteiro da ficha
APELIDO = {
    'Nyx': 'Nyx “Sete-Vidas”', 'Kostis': 'Kostis “Rede-Firme”', 'Elpida': 'Elpida “Barro-Quente”', 'Martis': 'Martis “Manopla”',
    'Rhea': 'Rhea Stavrou', 'Mitsos': 'Mitsos Stavrou', 'Kolias': 'Kolias Grigorakos', 'Despina': 'Despina Antonakou',
    'Dafni': 'Dafni Kalogeraki', 'Eirini': 'Eirini Vlassi', 'Darzanos': 'Giorgos Darzanos', 'Savarese': 'Ettore Savarese',
    'Agnese': 'Agnese Corvo', 'Dario': 'Dario Sartori', 'Livia': 'Livia Sartori', 'Sevastos': 'Sevastos Halkitis',
    'Kanellos': 'Sargento Kanellos', 'Mourtzinos': 'Andreas Mourtzinos', 'Ladas': 'Kyr Sotiris Ladas', 'Pagonis': 'Kyr Thrasyvoulos Pagonis',
    'Giorgos': 'Giorgos Mavrakis', 'Michalios': 'Michalios Mavrakis', 'Yorgos': 'Yorgos Kalogerakos', 'Lampros': 'Kyr Lampros',
    'Viros': 'Garganta do Viros', 'Diros': 'Cavernas de Diros', 'Tainaron': 'Cabo Tainaron', 'Foteinos': 'Mestre Kyriakos Foteinos',
    'Liga': 'Liga dos Licenciados', 'Pyrgos': 'Pyrgos Dirou', 'Titanus': 'Casa Titanus', 'Trovão': 'O Trovão', 'Bigorna': 'A Bigorna',
    'Haddad': 'Dra. Samira Haddad', 'Karas': 'Stelios Karas', 'Academia': 'Academia do Farol', 'Kelefa': 'Castelo de Kelefa',
    'Eco': 'O Eco', 'Vangelis': 'Kyr Vangelis', 'Lefteris Kouris': 'Lefteris Kouris', 'Stelios': 'Kapetan Stelios', 'Vasiliki': 'Kyra Vasiliki',
}

_n = {}
def ident(base):
    s = re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in unicodedata.normalize('NFD', base.lower()) if not unicodedata.combining(c))).strip('-')
    _n[s] = _n.get(s, 0) + 1
    if _n[s] > 1: raise SystemExit('id repetido: ' + s)
    return 'ic-' + s

FOCO = dict(areopoli=55, bigorna=45, **{'casa-titanus': 66, 'diros-lago': 42, 'diros-entrada': 50, 'gythio-cais': 50, 'gythio-feira': 60, 'jardim-palido': 45,
            'porto-kagio': 45, 'limeni-enseada': 45, 'fonte-das-ras': 28, 'teatro-das-flores': 45, 'festa-do-telhado': 68, 'javali-branco': 38,
            'fera-de-bronze': 42, 'taygetos-noite': 62}, gerolimenas=48, gythio=32, kalamata=55, kardamyli=42, kastania=35, kythira=45, limeni=50,
            monemvasia=55, mystras=35, tainaron=30, taygetos=32, viros=36, trovao=62, vathia=42, farol=34, kelefa=20)

def fig(slug, leg=None):
    f = f'{slug}.webp'
    if not os.path.exists(os.path.join(IMGS, f)): raise SystemExit('falta a imagem ' + f)
    o = {'id': 'mundos/icaro/imgs/' + f}
    if slug in FOCO: o['foco'] = FOCO[slug]
    if leg: o['leg'] = leg
    return o

# altura do rosto dentro do recorte quadrado, para as molduras largas
FACE = {'livia-sartori': 45, 'dafni': 40, 'nikos': 50, 'myrto': 45, 'gemeos': 30, 'phokion': 28, 'mitsos': 22, 'kyra-morfo': 38, 'martis': 34, 'dario-sartori': 42, 'batrachos': 55, 'pavlos': 48, 'icaro': 42, 'rhea': 58, 'aris': 48, 'agnese': 28, 'ermioni': 60, 'iris': 42, 'kapetan-stelios': 42, 'zoe': 55, 'nyx': 45, 'karas': 40, 'haddad': 45, 'despo': 40, 'nikandros': 45, 'atlas': 48, 'elpida': 32}
def retrato(slug, foco=10):
    L = [dict(fig(slug), foco=FACE.get(slug, 34))]
    if os.path.exists(os.path.join(IMGS, slug + '-inteira.webp')): L.append(dict(fig(slug + '-inteira'), foco=foco))
    return L

def gente(nome, papel, atitude='Neutro', notas='', povo='', jeito='', quer='', img=None, visto=True, busto=None, id=None, foco=10):
    o = dict(id=ident('n-' + (id or nome)), nome=nome, papel=papel, povo=povo, atitude=atitude, jeito=jeito, quer=quer, notas=notas,
             imgs=retrato(img, foco) if img else [], visto=visto)
    if busto: o['busto'] = busto
    return o

def canto(nome, texto, img=None, p=None, visto=True, leg=None):
    o = dict(id=ident('c-' + nome), nome=nome, texto=texto, imgs=[fig(i, leg) for i in ([img] if isinstance(img, str) else img or [])], visto=visto)
    if p: o['p'] = P[p] if isinstance(p, str) else p
    return o

def fio(texto, feito=False): return dict(id=ident('g-' + texto[:48]), texto=texto, feito=feito)

def lugar(nome, tipo, p, resumo, notas, npcs=(), locais=(), ganchos=(), imgs=(), governo='', povo='', visto=True, tam=None):
    o = dict(id=ident(nome), tipo=tipo, nome=nome, p=P[p] if isinstance(p, str) else p, resumo=resumo, notas=notas, governo=governo, povo=povo,
             npcs=list(npcs), locais=list(locais), ganchos=list(ganchos), imgs=[fig(*(i if isinstance(i, tuple) else (i,))) for i in imgs], visto=visto)
    if tam: o['tam'] = tam
    M['lugares'].append(o); return o

if __name__ == '__main__':
    sys.modules['saber'] = sys.modules['__main__']
    import saber_lugares, saber_gente, saber_papeis            # noqa: F401  (cada um preenche o M)

    def troca(t):
        def f(m):
            alvo, como = m[1], m[2]
            return f'[[{APELIDO[alvo]}|{como or alvo}]]' if alvo in APELIDO and APELIDO[alvo] != alvo else m[0]
        return re.sub(r'\[\[([^\[\]|]+)(?:\|([^\[\]]+))?\]\]', f, t)
    def anda(o):
        if isinstance(o, dict): return {k: anda(v) for k, v in o.items()}
        if isinstance(o, list): return [anda(v) for v in o]
        return troca(o) if isinstance(o, str) else o
    json.dump(anda(M), open(SAI, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print({k: len(v) for k, v in M.items() if isinstance(v, list)}, os.path.getsize(SAI) // 1024, 'KB')
