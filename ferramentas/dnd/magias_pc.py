import json,re,sys
P='/home/claude/leitura/open5e/data/v2/wizards-of-the-coast/srd-2024/'; from dnd import met,T_
S={s['fields']['name']:s['fields'] for s in json.load(open(P+'Spell.json'))}
PT=dict((a,(b,c)) for a,b,c in [l.rstrip('\n').split('|') for l in open('magias_pc.txt',encoding='utf-8') if l.strip()])
for a in PT: assert a in S,a
# as listas de cada classe, na ordem em que um NPC de combate as escolheria. A primeira linha são os truques
L={'bardo':"""Vicious Mockery;Mage Hand;Minor Illusion;Starry Wisp
Healing Word;Dissonant Whispers;Faerie Fire;Charm Person;Thunderwave;Heroism;Disguise Self
Invisibility;Hold Person;Suggestion;Shatter;Silence;Heat Metal;Enhance Ability
Hypnotic Pattern;Dispel Magic;Fear;Mass Healing Word;Major Image;Bestow Curse
Greater Invisibility;Dimension Door;Polymorph;Confusion;Phantasmal Killer
Hold Monster;Dominate Person;Greater Restoration;Mislead;Mass Cure Wounds
Irresistible Dance;Mass Suggestion;True Seeing
Forcecage;Teleport;Etherealness
Power Word Stun;Glibness;Dominate Monster
Power Word Kill;Foresight""",
'clerigo':"""Sacred Flame;Guidance;Thaumaturgy;Light;Spare the Dying
Healing Word;Guiding Bolt;Shield of Faith;Command;Sanctuary;Detect Magic;Protection from Evil and Good
Spiritual Weapon;Hold Person;Silence;Zone of Truth;Augury;Calm Emotions
Spirit Guardians;Dispel Magic;Beacon of Hope;Speak with Dead;Bestow Curse;Remove Curse
Banishment;Guardian of Faith;Freedom of Movement;Divination
Flame Strike;Insect Plague;Scrying;Commune;Raise Dead
Heal;Harm;Blade Barrier;Heroes' Feast
Fire Storm;Divine Word;Plane Shift;Resurrection
Holy Aura;Antimagic Field;Earthquake
Mass Heal;Gate""",
'druida':"""Produce Flame;Shillelagh;Druidcraft;Guidance
Healing Word;Entangle;Faerie Fire;Goodberry;Thunderwave;Cure Wounds;Speak with Animals
Moonbeam;Spike Growth;Pass without Trace;Flaming Sphere;Heat Metal;Lesser Restoration;Hold Person
Call Lightning;Conjure Animals;Sleet Storm;Dispel Magic;Plant Growth;Wind Wall
Polymorph;Ice Storm;Wall of Fire;Conjure Woodland Beings;Blight;Giant Insect
Insect Plague;Conjure Elemental;Greater Restoration;Wall of Stone;Cone of Cold
Heal;Sunbeam;Wall of Thorns;Conjure Fey
Fire Storm;Reverse Gravity;Regenerate
Sunburst;Earthquake;Control Weather
Storm of Vengeance;Foresight""",
'feiticeiro':"""Fire Bolt;Mage Hand;Minor Illusion;Prestidigitation;Light;Message
Shield;Magic Missile;Burning Hands;Detect Magic;Charm Person;Feather Fall
Misty Step;Scorching Ray;Mirror Image;Invisibility;Suggestion;Web
Fireball;Counterspell;Haste;Dispel Magic;Hypnotic Pattern;Lightning Bolt
Wall of Fire;Greater Invisibility;Dimension Door;Banishment;Polymorph
Cone of Cold;Hold Monster;Telekinesis;Dominate Person;Cloudkill
Chain Lightning;Disintegrate;Globe of Invulnerability;Mass Suggestion
Delayed Blast Fireball;Teleport;Reverse Gravity;Fire Storm
Sunburst;Dominate Monster;Incendiary Cloud
Meteor Swarm;Time Stop""",
'mago':"""Fire Bolt;Mage Hand;Prestidigitation;Minor Illusion;Light
Shield;Mage Armor;Magic Missile;Detect Magic;Feather Fall;Find Familiar;Thunderwave;Identify
Misty Step;Web;Mirror Image;Invisibility;Scorching Ray;Hold Person;See Invisibility
Fireball;Counterspell;Fly;Dispel Magic;Lightning Bolt;Haste;Slow
Dimension Door;Wall of Fire;Banishment;Greater Invisibility;Ice Storm;Polymorph;Arcane Eye
Wall of Force;Cone of Cold;Telekinesis;Scrying;Teleportation Circle;Hold Monster
Disintegrate;Chain Lightning;Globe of Invulnerability;True Seeing
Forcecage;Teleport;Finger of Death;Prismatic Spray
Maze;Antimagic Field;Mind Blank;Power Word Stun
Time Stop;Meteor Swarm;Wish""",
'paladino':"""
Bless;Cure Wounds;Heroism;Searing Smite;Command;Detect Magic;Divine Favor
Lesser Restoration;Magic Weapon;Shining Smite;Warding Bond
Revivify;Remove Curse;Magic Circle;Daylight
Banishment;Death Ward;Aura of Life;Locate Creature
Greater Restoration;Dispel Evil and Good;Raise Dead""",
'patrulheiro':"""
Cure Wounds;Ensnaring Strike;Goodberry;Entangle;Longstrider;Fog Cloud;Speak with Animals
Pass without Trace;Spike Growth;Silence;Lesser Restoration;Barkskin
Conjure Animals;Plant Growth;Wind Wall;Dispel Magic;Protection from Energy
Freedom of Movement;Conjure Woodland Beings;Stoneskin;Locate Creature
Tree Stride;Commune with Nature""",
'bruxo':"""Eldritch Blast;Mage Hand;Minor Illusion;Chill Touch
Hex;Hellish Rebuke;Charm Person;Protection from Evil and Good;Bane
Misty Step;Mirror Image;Hold Person;Invisibility;Darkness;Spider Climb
Counterspell;Hypnotic Pattern;Fly;Fear;Dispel Magic;Vampiric Touch;Major Image
Banishment;Dimension Door;Blight;Charm Monster
Hold Monster;Scrying;Dream;Mislead;Contact Other Plane
Circle of Death;Eyebite;True Seeing
Finger of Death;Forcecage;Plane Shift
Dominate Monster;Power Word Stun;Glibness
Foresight;Power Word Kill"""}
SUB={'clerigo':{3:'Aid;Bless;Cure Wounds;Lesser Restoration',5:'Mass Healing Word;Revivify',7:'Aura of Life;Death Ward',9:'Greater Restoration;Mass Cure Wounds'},'druida':{3:'Misty Step;Shocking Grasp;Sleep',5:'Lightning Bolt',7:'Freedom of Movement',9:'Tree Stride'},'paladino':{2:'Divine Smite',3:'Protection from Evil and Good;Shield of Faith',5:'Find Steed;Aid;Zone of Truth',9:'Beacon of Hope;Dispel Magic',13:'Freedom of Movement;Guardian of Faith',17:'Commune;Flame Strike'},'feiticeiro':{3:"Alter Self;Chromatic Orb;Command;Dragon's Breath",5:'Fear;Fly',7:'Arcane Eye;Charm Monster',9:'Legend Lore;Summon Dragon'},'bruxo':{3:'Burning Hands;Command;Scorching Ray;Suggestion',5:'Fireball;Stinking Cloud',7:'Fire Shield;Wall of Fire',9:'Geas;Insect Plague'},'patrulheiro':{1:"Hunter's Mark"}}
EN={'bardo':'bard','clerigo':'cleric','druida':'druid','feiticeiro':'sorcerer','mago':'wizard','paladino':'paladin','patrulheiro':'ranger','bruxo':'warlock'}
usadas=set(); ok=True
for c,t in L.items():
    L[c]=[[x for x in l.split(';') if x] for l in t.split('\n')]
    for n,l in enumerate(L[c]):
        for x in l:
            usadas.add(x)
            if x not in S or S[x]['level']!=n or 'srd-2024_'+EN[c] not in S[x]['classes']: print('ERRO',c,n,x,S.get(x,{}).get('level')); ok=False
            if x not in PT: print('sem nome',x); ok=False
for c,d in SUB.items():
    for n in d:
        d[n]=d[n].split(';')
        for x in d[n]:
            usadas.add(x)
            if x not in PT: print('sem nome',x); ok=False
CT={'action':'ação','bonus-action':'ação bônus','reaction':'reação','1minute':'1 minuto','10minutes':'10 minutos','1hour':'1 hora'}
SV=dict(strength='For',dexterity='Des',constitution='Con',intelligence='Int',wisdom='Sab',charisma='Car')
def alcance(r):
    if r in('Self','Touch','Sight','Special','Unlimited'): return {'Self':'em si','Touch':'toque','Sight':'até onde vê','Special':'especial','Unlimited':'sem limite'}[r]
    m=re.match(r'(\d+) (feet|mile)',r); return met(m[1])+' m' if m[2]=='feet' else ('1,6 km' if m[1]=='1' else '800 km')
M={}
for x in sorted(PT):
    s=S[x]; e=PT[x]; d=' '.join([(s.get('damage_roll') or '')]).strip(); tp=[T_[t.capitalize()] for t in (s.get('damage_types') or [])]
    M[e[0]]=[s['level'],CT[s['casting_time']],alcance(s['range_text']),1 if s['concentration'] else 0,SV.get(s['saving_throw_ability'],''),1 if s['attack_roll'] else 0,d+(' '+(tp[0] if len(tp)==1 else '') if d else ''),e[1]]
pt=lambda l:[PT[x][0] for x in l]
sai={'listas':{c:[pt(l) for l in t] for c,t in L.items()},'sub':{c:{n:pt(l) for n,l in d.items()} for c,d in SUB.items()},'magias':{k:v for k,v in M.items()}}
M['Teleporte'][6]=''; M['Chuva de Meteoros'][6]='20d6 Ígneo e 20d6 Contundente'
for k in M: M[k][6]=M[k][6].strip()
s=json.dumps(sai,ensure_ascii=False,separators=(',',':')); open(sys.argv[1],'w',encoding='utf-8').write(s); print(ok,len(M),len(s)); print([x for x in PT if x not in usadas])
for x in ['Bola de Fogo','Raio de Fogo','Curar Ferimentos','Rajada Mística','Destruição Divina','Chuva de Meteoros','Orbe Cromático','Doença Plena','Contramágica','Teleporte']: print(x,M.get(x))
