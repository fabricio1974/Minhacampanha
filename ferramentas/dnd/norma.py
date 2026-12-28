import json,re,collections
S='/home/claude/leitura/open5e/data/v2/wizards-of-the-coast/srd-2024/'
L=lambda f: json.load(open(S+f+'.json'))
C={c['pk']:c['fields'] for c in L('Creature')}
A=L('CreatureAction'); T=L('CreatureTrait')
N1='zero one two three four five six seven eight nine ten eleven twelve'.split()
COND='Blinded Charmed Deafened Exhaustion Frightened Grappled Incapacitated Invisible Paralyzed Petrified Poisoned Prone Restrained Stunned Unconscious'.split()
DANO='Acid Bludgeoning Cold Fire Force Lightning Necrotic Piercing Poison Psychic Radiant Slashing Thunder'.split()
ATR='Strength Dexterity Constitution Intelligence Wisdom Charisma'.split()
TAM='Tiny Small Medium Large Huge Gargantuan'.split()
HAB='Acrobatics|Animal Handling|Arcana|Athletics|Deception|History|Insight|Intimidation|Investigation|Medicine|Nature|Perception|Performance|Persuasion|Religion|Sleight of Hand|Stealth|Survival'.split('|')
nomesA=sorted({re.sub(r'\s*\(.*?\)','',a['fields']['name']).strip() for a in A+T},key=len,reverse=True)
MAG=json.load(open(S+'Spell.json')); MAGIAS=sorted({m['fields']['name'] for m in MAG},key=len,reverse=True)
def limpa(s):
    s=re.sub(r'\s*\[Area of Effect\]\|XPHB\|(\w+)','',s); s=re.sub(r'\|XPHB(\|\w+)?','',s); s=s.replace('−','-').replace('’',"'").replace('\u2013','-'); s=re.sub(r'_([A-Z][\w ]+:)_',r'\1',s); s=re.sub(r'\*+','',s); return re.sub(r'[ \t]+',' ',s).strip()
def norma(s,nome):
    V=[]
    def tok(k):
        def f(m): V.append(m.group(0)); return f'⟨{k}:{len(V)-1}⟩'
        return f
    pal=[p for p in re.split(r'[^a-z]+',nome.lower()) if len(p)>3]
    for k in [nome.lower()]+[' '.join(pal[a:b]) for a in range(len(pal)) for b in range(len(pal),a,-1)]+(['dragon'] if 'dragon' in nome.lower() else []):
        s=re.sub(r"\b([Tt]he|[Aa]n?|[Tt]his) "+re.escape(k)+r"\b",r'\1 NOME',s,flags=re.I)
    s=re.sub(r'\b(The|the) (sphinx|swarm)\b',r'\1 NOME',s)
    s=re.sub(r'\b\d+ \(\d+d\d+(?: ?[+-] ?\d+)?\)|\b\d+d\d+(?: ?[+-] ?\d+)?',tok('d'),s)
    s=re.sub(r'\b\d+/\d+ (?:feet|ft\.)',tok('mm'),s)
    s=re.sub(r'\b(\d+)(\+)?(?: feet|-foot| foot| ft\.)',tok('m'),s)
    s=re.sub(r'\b('+'|'.join(ATR)+r')\b',tok('at'),s)
    s=re.sub(r'\b('+'|'.join(DANO)+r')\b(?= damage| or| and|,)(?! (?:Bolt|Arrow|Ray|Knife|Spray))',tok('t'),s)
    s=re.sub(r'\b('+'|'.join(COND)+r')\b(?! Terrain)',tok('c'),s)
    s=re.sub(r'\b('+'|'.join(TAM)+r')\b',tok('z'),s)
    s=re.sub(r'(?<![\w⟨:])\+\d+',tok('b'),s); s=re.sub(r'(?<![⟨\w:])\d+(?:,\d+)?\b(?!⟩)',tok('n'),s)
    return s,V
chave=lambda q: re.sub(r':\d+⟩','⟩',q)
def frases(s): return [q for q in re.split(r'(?<=[.!?:])\s+(?=[A-Z⟨"])|\n+|(?<=[.])\s+(?=(?:First|Second) Failure)',re.sub(r'((?:First|Second) Failure)(?!:)',r'\1:',s)) if q.strip()]
if __name__=='__main__':
    K=collections.Counter(); ex={}
    for o in A+T:
        n=C[o['fields']['parent']]['name']; s,V=norma(limpa(o['fields']['desc']),n)
        for q in map(chave,frases(s)): K[q]+=1; ex.setdefault(q,(n,o['fields']['name']))
    print(len(K),sum(map(len,K))); json.dump(K.most_common(),open('frases.json','w'),ensure_ascii=False)
    nm=collections.Counter(re.sub(r'\s*\(.*?\)','',o['fields']['name']).strip() for o in A+T); print(len(nm)); json.dump(nm.most_common(),open('nomes.json','w'),ensure_ascii=False)
