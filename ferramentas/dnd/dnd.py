# Monta data/dnd/monstros.json: as fichas do SRD 5.2 (CC-BY-4.0) em português, com metros e habitats. Lê a cópia do Open5e
import json,re,sys
from norma import *
from regras import R
from nomes_pt import NOMES
REG=sorted([l.split('=>',1) for l in R.strip('\n').split('\n') if '=>' in l and not l.startswith(' attack')],key=lambda p:-len(p[0]))
MISTO=[l.split('=>',1) for l in R.strip('\n').split('\n') if '=>' in l and not l.startswith(' attack')]
falta=json.load(open('falta.json')); MANUAL={falta[int(l.split('|',1)[0])][0]:l.split('|',1)[1].strip() for l in open('frases_pt.txt',encoding='utf-8') if '|' in l}
MG=dict(x.split('|') for x in open('magias.txt',encoding='utf-8').read().strip().split(';')); MGS=sorted(MG,key=len,reverse=True)
MON={a:(b,h) for l in open('monstros_pt.txt',encoding='utf-8') for a,b,h in [x.split('|') for x in l.strip().split(';')]}
T_={'Acid':'Ácido','Bludgeoning':'Contundente','Cold':'Gélido','Fire':'Ígneo','Force':'de Força','Lightning':'Elétrico','Necrotic':'Necrótico','Piercing':'Perfurante','Poison':'Venenoso','Psychic':'Psíquico','Radiant':'Radiante','Slashing':'Cortante','Thunder':'Trovejante'}
C_=dict(zip(COND,'Cego Enfeitiçado Surdo Exausto Amedrontado Agarrado Incapacitado Invisível Paralisado Petrificado Envenenado Caído Impedido Atordoado Inconsciente'.split()))
AT_=dict(zip(ATR,'Força Destreza Constituição Inteligência Sabedoria Carisma'.split())); Z_=dict(zip(TAM,'Miúda Pequena Média Grande Enorme Imensa'.split()))
def met(p):
    v=int(re.sub(r'\D','',p))*.3; return (str(round(v,1)).rstrip('0').rstrip('.') if v%1 else str(int(v))).replace('.',',')
def val(k,t):
    if k=='d': return t.replace('+',' + ').replace('-',' - ').replace('  ',' ').replace('  ',' ')
    if k=='t': return T_[t]
    if k=='c': return C_[t]
    if k=='at': return AT_[t]
    if k=='z': return Z_[t]
    if k=='m': return met(re.match(r'\d+',t).group())+' m'
    if k=='mm': a,b=re.match(r'(\d+)/(\d+)',t).groups(); return f'{met(a)}/{met(b)} m'
    return t.replace(',','.') if k=='n' else t
ACAO=sorted(NOMES,key=len,reverse=True); NUM={'one':'um','two':'dois','three':'três','four':'quatro','five':'cinco','six':'seis'}
def acoes(s):
    s=s.replace(', in any combination',' na combinação que quiser').replace(' in any combination',' na combinação que quiser'); feito=[]
    s=s.replace('its Fly Speed','its FLY SPEED').replace('It can replace any attack with a use of ','Pode trocar qualquer ataque por ').replace('can fly up to half its FLY SPEED','pode voar até metade do Deslocamento de voo')
    for a in ACAO:
        if len(a)<3: continue
        def f(m): feito.append(NOMES[a]); return f'\x02{len(feito)-1}\x02'
        s=re.sub(r'\b'+re.escape(a)+r'\b',f,s)
    for a in MGS: s=re.sub(r'\b'+re.escape(a)+r'\b',lambda m:(feito.append(MG[a]),f'\x02{len(feito)-1}\x02')[1],s)
    s=re.sub(r'\bmakes (one|two|three|four|five|six) attacks, using ',lambda m:f'faz {NUM[m[1]]} ataques com ',s); s=re.sub(r'\bmakes (one|two|three|four|five|six) ',lambda m:f'faz {NUM[m[1]]} ataque{"s" if m[1]!="one" else ""} de ',s); s=re.sub(r'\b(one|two|three|four|five|six) (?=\x02)',lambda m:f'{NUM[m[1]]} de ',s)
    s=re.sub(r' attacks?\b','',s)
    for a,b in [('can move up to half its Speed','pode andar até metade do Deslocamento'),('moves up to half its Speed','anda até metade do Deslocamento'),(' on itself',' em si mesmo'),('without provoking Opportunity','sem provocar Ataques de Oportunidade'),('Attacks,',','),('can fly up to half its Fly Speed','pode voar até metade do Deslocamento de voo'),('It can replace any with a use of ','Pode trocar qualquer ataque por ')]: s=s.replace(a,b)
    for a,b in [('The NOME','O monstro'),('The hag','A bruxa'),('It can replace one attack with a use of (A) ','Pode trocar um ataque por (A) '),('It can replace one attack with a use of ','Pode trocar um ataque por '),('It can replace one with a use of (A) ','Pode trocar um ataque por (A) '),('It can replace one with a use of ','Pode trocar um ataque por '),('It can replace one with a ','Pode trocar um ataque por '),('It can replace the ','Pode trocar o ataque de '),(' with a use of ',' por '),(' or (B) ',' ou (B) '),(' to cast ',' para lançar '),(', and it can use ',', e pode usar '),(' and can use ',' e pode usar '),(', and it uses ',' e usa '),(' and uses ',' e usa '),(', uses ',', usa '),(' uses ',' usa '),(', or it ',', ou '),(', and it ',', e '),(', and ',' e '),(' and ',' e '),(', or ',' ou '),(' or ',' ou '),(' if available',', se puder'),('(level ','(no nível '),(' version)',')')]: s=s.replace(a,b)
    return re.sub(r'\x02(\d+)\x02',lambda m:feito[int(m[1])],s)
CONJ=re.compile(r"^(The NOME|The hag) casts one of the following spells")
def frase(p):
    if p.startswith('If the target is a ⟨z⟩ or smaller') and p.endswith('one Bite attack against it.'): return 'Se o alvo for uma criatura ⟨z⟩ ou menor e o monstro andou ⟨m⟩ ou mais em linha reta até ele logo antes de acertar, o alvo fica ⟨c⟩ e o monstro pode fazer um ataque de Mordida contra ele.'
    if p.startswith('Calm Emotions'): return 'Acalmar Emoções, Dissipar o Bem e o Mal, Constrição de Plantas, Passos sem Rastro, Palavra de Recordação'
    """p: padrão com ⟨tipo⟩. Devolve o português com os mesmos marcadores"""
    if p in MANUAL: return MANUAL[p].replace('<','⟨').replace('>','⟩')
    m=CONJ.match(p)
    if m:
        s=('A bruxa' if 'hag' in m[1] else 'O monstro')+' conjura uma das magias abaixo'; s+=', sem componentes somáticos nem materiais' if 'no Somatic' in p else ', sem componentes materiais' if 'no Material' in p else ', sem componentes' if 'no spell comp' in p else ''; s+=', usando ⟨at⟩'
        return s+(' (CD ⟨n⟩, ⟨b⟩ para acertar com magias):' if '⟨b⟩' in p else ' (CD ⟨n⟩):' if '⟨n⟩' in p else ':')
    t=re.sub(r'\s*\((?:level ⟨n⟩ version|included.*?|self.*?)\)','',re.sub(r'^- [^:]*:','',p)).strip(' .')
    if t and all(x.strip(' .') in MG for x in re.split(r',(?: and| or)? | or | and ',re.sub(r'⟨t⟩','X',t)) ) : pass
    if re.search(r'\bmakes (one|two|three|four|five|six)\b|^It can replace|uses Spellcasting to cast',p) and '⟨m⟩' not in p: return acoes(p)
    s=p
    for a,b in REG:
        if a in s: s=s.replace(a,b)
    for a,b in MISTO:
        if a in s: s=s.replace(a,b)
    if re.search(r'\bmakes one\b|faz um ataque de',s): s=acoes(s.replace('faz um ataque de','makes one'))
    for a,b in [("The NOME's",'Do monstro'),("the NOME's",'do monstro'),('The NOME','O monstro'),('the NOME','o monstro'),('The target','O alvo'),('the target','o alvo'),(', and it can ',', e pode '),(', and it ',', e '),(', and ',' e '),(' and o alvo',' e o alvo'),(' and o monstro',' e o monstro'),(' and ',' e '),(', or ',', ou '),(' or ',' ou '),('a o dano','ao dano'),('de o dano','do dano'),(' takes ⟨d⟩',' sofre ⟨d⟩'),(' takes ⟨n⟩',' sofre ⟨n⟩'),(' e e ',' e ')]: s=s.replace(a,b)
    s=s.replace(' it is cursed',' ele é amaldiçoado').replace(' conjures ',' conjura ').replace(' casts ',' conjura ')
    return s[0].upper()+s[1:] if s else s
FUR=[]
def verte(txt,nome):
    s,V=norma(limpa(txt),nome); out=[]
    for q in frases(s):
        ks=re.findall(r'⟨(\w+):(\d+)⟩',q); fila={}
        for k,i in ks: fila.setdefault(k,[]).append(val(k,V[int(i)]))
        p=chave(q); ma=[x.strip(' .') for x in re.split(r',(?: and| or)? | or | and ',re.sub(r'\((?:.*?)\)','',re.sub(r'^- [^:]*: ?','',limpa_magia(q,V))))]
        if ma and all(x in MG for x in ma if x) and any(ma): t=lista(limpa_magia(q,V))
        else:
            t=frase(p); usados={}
            def poe(m):
                k=m[1]; i=usados.get(k,0); usados[k]=i+1; L=fila.get(k,[]); return L[i] if i<len(L) else (L[-1] if L else '?')
            t=re.sub(r'⟨(\w+)⟩',poe,t)
            if re.search(r"\b(the|The|of|is|its|with|if|If|creature|can|that|while|until|damage|attack|on|Speed|target)\b",t): FUR.append((p,t))
        out.append(t)
    t=' '.join(out); t=re.sub(r' - (?=À vontade|\d+/dia|Convite|Água corrente|Estaca|Luz do sol)','\n• ',t); t=re.sub(r'(^|\n)- ','\\1• ',t); t=re.sub(r' - (?=\d+-\d+:|\d+:|\*(?:Primeiro|Segundo|Terceiro) rugido)','\n• ',t); t=re.sub(r'\n• À vontade:\n• 1/dia cada: Sonho.*$','',t); t=re.sub(r'(?<!\*)(Salvaguarda de \w+): CD',r'*\1:* CD',t); t=t.replace('ficam Caído','ficam Caídas').replace('a até 3 m, Caído','a até 3 m, Caídos').replace('3 m dele e ficam Caídas','3 m dele e ficam Caídos').replace('ou menor Agarrado pelo','ou menor Agarrada pelo'); t=ajusta(t); t=t.replace('Falha: ','*Falha:* ').replace('Sucesso: ','*Sucesso:* '); t=re.sub(r'\b(Primeira falha|Segunda falha|Falha ou sucesso|Gatilho|Resposta|Falha por \d+ ou mais):',r'*\1:*',t); t=re.sub(r'^(Ataque corpo a corpo ou à distância|Ataque corpo a corpo|Ataque à distância|Salvaguarda de \w+):',r'*\1:*',t); t=re.sub(r'((?:^|[.] )\*Sucesso:\* )metade',r'\1metade',t); return t.replace(' ,',',').replace('..','.').replace(' .','.')
ADJ='Ceg|Enfeitiçad|Surd|Exaust|Amedrontad|Agarrad|Incapacitad|Paralisad|Petrificad|Envenenad|Caíd|Impedid|Atordoad'
XTRA=[('Detect Evil e Good','Detectar o Bem e o Mal'),('Create Food e Water','Criar Alimentos'),('Shapechange','Mudar de Forma'),('Tongues','Idiomas'),('Commune','Comunhão'),('Resurrection','Ressurreição'),('Thaumaturgy','Taumaturgia'),('Druidcraft','Arte Druídica'),('Scrying','Vidência'),('spell save CD','CD'),('splits into two new Ochre Jellies','se divide em duas Geleias Ocres novas'),('splits into two new Black Puddings','se divide em dois Pudins Negros novos'),('from all four tentacles','pelos quatro tentáculos'),('from all eight tentacles','pelos oito tentáculos'),(' from both talonse fica',' pelas duas garras e fica'),(' from both talons',' pelas duas garras'),('Magical darkness fills a 4,5 m Emanation originating from o monstro','Escuridão mágica enche uma Emanação de 4,5 m em volta do monstro'),('está sempre ?','está sempre Invisível'),('1,5 m Hit: 1 de','1,5 m. 1 de'),('O alvo does nothing','O alvo não faz nada'),('Dream','Sonho'),("While underwater, ","Debaixo d'água, "),('O monstro senses magic a até 36 m de si','O monstro sente magia a até 36 m, como na magia Detectar Magia'),('Subsequent Failures:','*Falhas seguintes:*'),('correntese fica','correntes e fica'),('uses Lightning Strike','usa Raio'),('O monstro then anda','O monstro então anda'),('While ablaze, ','Enquanto está em chamas, '),('o monstro withers away','o membro murcha e some'),('uses Antennae','usa Antenas'),('o monstro pulls o alvo 1,5 m straight toward itself','o monstro puxa o alvo 1,5 m para perto'),('uses Dreadful Glare','usa Olhar Terrível'),('conjura Fireball (no nível 5) twice','conjura Bola de Fogo (no nível 5) duas vezes'),('It otherwise sofre','Senão, sofre'),('demons succeed automatically','demônios passam sem rolar'),('Primeiro rugido:','*Primeiro rugido.*'),('Second Roar:','*Segundo rugido.*'),('Third Roar:','*Terceiro rugido.*')]
def ajusta(t):
    for a,b in XTRA: t=t.replace(a,b)
    t=t.replace(' e e ',' e ').replace('Protection from Evil e Good','Protection from Evil and Good').replace('Dispel Evil e Good','Dispel Evil and Good').replace('2 polegada de espessura','5 cm de espessura').replace(')e ',') e ').replace('usa either ','usa ').replace('1 milha','1,6 km').replace('nível de Exausto','nível de Exaustão').replace('Deslocamento, e faz','Deslocamento e faz')
    for a in MGS:
        if ' ' in a or a in ('Fear','Slow','Sleep','Shatter','Command','Bless','Invisibility','Darkness','Web'): t=re.sub(r'\b'+re.escape(a)+r'\b',MG[a],t)
    for _ in range(3):
        t=re.sub(r'(\bcriatura (?:a até [\d,]+ m )?(?:que (?:aceite ou que )?esteja )?(?:(?:%s)a(?:, | ou | e ))*)(%s)o\b'%(ADJ,ADJ),r'\1\2a',t)
        t=re.sub(r'(\b(?:Humanoide|humanoide|morcego|urso|javali|rato|tigre|lobo|inseto|corvo|objeto|aliado|monstro)(?: (?:Miúdo|Pequeno|Médio|Grande|Enorme)(?: ou|,))? )(Miúd|Pequen|Médi|Imens)a\b',r'\1\2o',t)
    t=re.sub(r'(?<=alvo for )(Miúd|Pequen|Médi|Imens)a\b',r'\1o',t)
    return t
def limpa_magia(q,V): return re.sub(r'⟨(\w+):(\d+)⟩',lambda m:V[int(m[2])],q)
def lista(s):
    for a in MGS: s=re.sub(r'\b'+re.escape(a)+r'\b',MG[a],s)
    for a,b in [('- At Will:','- À vontade:'),('/Day Each:','/dia cada:'),('/Day:','/dia:'),(', and ',' e '),(', or ',' ou '),(' or ',' ou '),('version)',')'),('(level ','(nível '),(' )',')'),('(self only)','(só em si)'),('included in Armor Class','já na CA')]: s=s.replace(a,b)
    return s

XP={0:10,.125:25,.25:50,.5:100,1:200,2:450,3:700,4:1100,5:1800,6:2300,7:2900,8:3900,9:5000,10:5900,11:7200,12:8400,13:10000,14:11500,15:13000,16:15000,17:18000,18:20000,19:22000,20:25000,21:33000,22:41000,23:50000,24:62000,25:75000,26:90000,27:105000,28:120000,29:135000,30:155000}
LI={'Deep Speech':'Dialeto Subterrâneo Profundo','Common':'Comum','Draconic':'Dracônico','Primordial':'Primordial','Infernal':'Infernal','Abyssal':'Abissal','Celestial':'Celestial','Elvish':'Élfico','Sylvan':'Silvestre','Goblin':'Goblin','Giant':'Gigante','Undercommon':'Subcomum','Druidic':'Druídico',"Thieves' cant":'Gíria de Ladrões','Gnoll':'Gnoll','Otyugh':'Otyugh','Sahuagin':'Sahuagin','Worg':'Worg','All':'Todos'}
def idiomas(s):
    if not s: return ''
    s=re.sub(r"[Uu]nderstands (.*?) but can't speak(?: them)?",lambda m:'entende '+m[1]+', mas não fala',s); s=re.sub(r'telepathy (\d+) ft\.',lambda m:f'telepatia {met(m[1])} m',s)
    for a,b in [("Common (can't speak in bear form)",'Comum (não fala na forma de urso)'),("Common (can't speak in boar form)",'Comum (não fala na forma de javali)'),("Common (can't speak in rat form)",'Comum (não fala na forma de rato)'),("Common (can't speak in tiger form)",'Comum (não fala na forma de tigre)'),("Common (can't speak in wolf form)",'Comum (não fala na forma de lobo)'),('commands given in any language','ordens em qualquer idioma'),(' plus one other language',' e mais um idioma'),(' plus two other languages',' e mais dois idiomas'),(' plus three other languages',' e mais três idiomas'),(' plus five other languages',' e mais cinco idiomas'),(' and any three languages',' e mais três idiomas'),("(works only with creatures that understand Abyssal)",'(só com quem entende Abissal)'),("(doesn't allow the receiving creature to respond telepathically)",'(quem recebe não responde)'),(', And ',' e '),(' and ',' e ')]: s=s.replace(a,b)
    for a in sorted(LI,key=len,reverse=True): s=re.sub(r'\b'+re.escape(a)+r'\b',LI[a],s)
    return s[0].upper()+s[1:]
D_=lambda s: ', '.join(T_[x.strip().capitalize()] for x in s.split(',')) if s else ''
CN=lambda s: ', '.join(C_[x.strip().capitalize()] for x in s.split(',')) if s else ''
TIPO=dict(aberration='Aberração',beast='Fera',celestial='Celestial',construct='Constructo',dragon='Dragão',elemental='Elemental',fey='Feérico',fiend='Ínfero',giant='Gigante',humanoid='Humanoide',monstrosity='Monstruosidade',ooze='Gosma',plant='Planta',undead='Morto-vivo')
TEND={'lawful evil':'Leal e mau','chaotic evil':'Caótico e mau','chaotic good':'Caótico e bom','lawful good':'Leal e bom','neutral':'Neutro','unaligned':'Sem tendência','lawful neutral':'Leal e neutro','neutral evil':'Neutro e mau','neutral good':'Neutro e bom','chaotic neutral':'Caótico e neutro'}
PERI=dict(acrobatics='Acrobacia',animal_handling='Lidar com Animais',arcana='Arcanismo',athletics='Atletismo',deception='Enganação',history='História',insight='Intuição',intimidation='Intimidação',investigation='Investigação',medicine='Medicina',nature='Natureza',perception='Percepção',performance='Atuação',persuasion='Persuasão',religion='Religião',sleight_of_hand='Prestidigitação',stealth='Furtividade',survival='Sobrevivência')
VUL={'Skeleton':'bludgeoning','Warhorse Skeleton':'bludgeoning','Minotaur Skeleton':'bludgeoning','Awakened Shrub':'fire','Awakened Tree':'fire','Treant':'fire','Mummy':'fire','Mummy Lord':'fire','Ice Mephit':'bludgeoning, fire','Dust Mephit':'fire','Earth Elemental':'thunder','Shadow':'radiant'}
USO={'RECHARGE_ON_ROLL':lambda n:f'Recarga {n}' if n==6 else f'Recarga {n}–6','RECHARGE':lambda n:'Recarga: Descanso Curto ou Longo' if not n else f'Recarga {n}' if n==6 else f'Recarga {n}–6','PER_DAY':lambda n:f'{n}/dia'}
def nomeA(o):
    f=o['fields']; n=re.sub(r'\s*\(.*?\)','',f['name']).strip(); p=re.search(r'\((.*?)\)',f['name']); x=NOMES.get(n,n)
    if f.get('uses_type'): x+=f' ({USO[f["uses_type"]](f["uses_param"])})'
    elif p: q=p[1]; q=re.sub(r'(\d)/Day, or (\d)/Day in Lair',r'\1/dia, ou \2/dia no covil',q).replace('/Day','/dia').replace('Recharge after a Short or Long Rest','Recarga: Descanso Curto ou Longo').replace('Recharge ','Recarga ').replace('Tiger or Hybrid Form Only','só na forma de tigre ou híbrida').replace('Object Form Only','só na forma de objeto'); x+=f' ({q})'
    return x
if __name__=='__main__':
    por={}; [por.setdefault(o['fields']['parent'],[[],[]])[0].append(o) for o in A]; [por.setdefault(o['fields']['parent'],[[],[]])[1].append(o) for o in T]; L=[]
    for pk,c in C.items():
        n=c['name']; pt,h=MON[n]; cr=float(c['challenge_rating']); ac,tr=por.get(pk,[[],[]]); conv=lambda l:[[nomeA(o),verte(o['fields']['desc'],n)] for o in sorted(l,key=lambda o:o['fields'].get('order_in_statblock') or 0)]; por_t=lambda t:[o for o in ac if o['fields']['action_type']==t]
        dado=int(re.search(r'd(\d+)',c['hit_dice'])[1]); tam={4:'Miúdo',6:'Pequeno',8:'Médio',10:'Grande',12:'Enorme',20:'Imenso'}[dado]; bp=2+max(0,int((cr-1)//4)) if cr>=1 else 2
        desl=[f'{met(str(c["walk"] or 0))} m']+[f'{r} {met(str(c[k]))} m' for k,r in [('burrow','escavação'),('climb','escalada'),('fly','voo'),('swim','natação')] if c[k]]
        if c['hover']: desl=[d+' (paira)' if d.startswith('voo') else d for d in desl]
        sent=[f'{r} {met(str(c[k]))} m' for k,r in [('blindsight_range','Percepção às Cegas'),('darkvision_range','Visão no Escuro'),('tremorsense_range','Sismiconsciência'),('truesight_range','Visão da Verdade')] if c[k]]; AT=[c['ability_score_'+a.lower()] for a in ATR]; SV=[c['saving_throw_'+a.lower()] for a in ATR]; mod=[(a-10)//2 for a in AT]
        m=dict(id=pk.replace('srd-2024_',''),n=pt,en=n,t=TIPO[c['type']],tam=tam,al=TEND[c['alignment']],ca=c['armor_class'],pv=c['hit_points'],d=c['hit_dice'].replace(' ',''),i=c['initiative_bonus'],ds=', '.join(desl),at=AT,sv=[s if s is not None and s!=mod[k] else None for k,s in enumerate(SV)],pe=', '.join(f'{PERI[k]} +{c["skill_bonus_"+k]}' for k in PERI if c['skill_bonus_'+k] is not None),vu=D_(VUL.get(n,'')),re=D_(c['damage_resistances_display']),im=D_(c['damage_immunities_display']),ic=CN(c['condition_immunities_display']),se=', '.join(sent),pp=c['passive_perception'],li=idiomas(c['languages_desc']),nd=cr if cr%1 else int(cr),xp=0 if cr==0 and not por_t('ACTION') else XP[cr],bp=bp,h=h,tr=conv(tr),ac=conv(por_t('ACTION')),ab=conv(por_t('BONUS_ACTION')),rc=conv(por_t('REACTION')),le=conv(por_t('LEGENDARY_ACTION')))
        L.append({k:v for k,v in m.items() if v not in ('',[],None) and not (k=='sv' and not any(x is not None for x in v))})
    L.sort(key=lambda m:m['n']); s=json.dumps(L,ensure_ascii=False,separators=(',',':')); open(sys.argv[1] if len(sys.argv)>1 else 'monstros.json','w',encoding='utf-8').write(s); print(len(L),len(s),'fugiram',len({p for p,_ in FUR}))
