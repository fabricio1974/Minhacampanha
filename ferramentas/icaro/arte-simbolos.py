# símbolos do mapa (mundos/icaro/assets/marcos) a partir das figuras de arte-figuras.py, no trato de ../simbolos2d.py
import os
SO_FIGURAS=True;ARTE=os.path.dirname(os.path.abspath(__file__));exec(open(os.path.join(ARTE,'arte-figuras.py')).read())
S2=open(os.path.join(ARTE,'..','simbolos2d.py')).read();exec(S2[S2.index('def cola('):S2.index('def jinmaku')].replace('/home/claude/minhacampanha/assets',OUT));C2=S2[S2.index('def cratera'):S2.index("h=G['h'];M=")];exec(C2);os.makedirs(OUT+'/marcos',exist_ok=True)
h=G['h'];M={'capital':[(G['K'][0],180,270,1.05)],'cidade':[(h[1],122,252,.86),(h[1],238,250,.94),(G['P'][0],180,256,1.0),(h[3],140,276,.78),(h[2],222,282,.84)],'vila':[(h[1],190,236,1.02),(h[2],136,262,1.0),(h[0],226,274,1.0)],'porto':[(G['N'][0],180,270,1.1)],'fortaleza':[(G['F'][0],180,270,1.05)],'mansao':[(h[0],116,264,.86),(torreSo(),204,262,.80),(h[3],196,274,1.06)],'templo':[(G['T'][0],180,270,1.1)],'santuario':[(G['I'][0],180,270,1.05)],'torre':[(G['W'][0],180,270,1.05)],'ponte':[(G['B'][0],180,250,1.15)],
 'acampamento':[(G['A'][0],180,270,1.12)],'arvore':[(G['S'][0],180,270,1.1)],'ruina':[(G['R'][0],180,270,1.1)],'masmorra':[(G['M'][0],180,270,1.1)],'covil':[(G['O'][0],180,270,1.1)],'cratera':[(cratera(),180,250,1.1)],'batalha':[(engrossa(G['E'][0]),180,270,1.1)],'cemiterio':[(G['G'][0],180,270,1.1)],'marco':[(G['L'][0],180,270,1.05)],
 'farol':[(G['D'][0],180,270,1.08)],'gruta':[(G['V'][0],180,270,1.1)],'navio':[(G['U'][0],180,270,1.1)]}
W=8;o=Image.new('RGB',(W*170,3*190),(228,205,155))
for i,(k,v) in enumerate(sorted(M.items())):
    r=salva(k,cena(v));q=r.copy();q.thumbnail((150,150));o.paste(q,(i%W*170+10,i//W*190+5),q);q=r.copy();q.thumbnail((44,44),Image.LANCZOS);o.paste(q,(i%W*170+120,i//W*190+140),q)
o.save(PROVA+'/marcos.png')
