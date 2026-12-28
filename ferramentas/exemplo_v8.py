# Versão 8 do mundo de exemplo: um nome e duas músicas que entregavam de que lugar do mundo é o mapa. Roda por cima do exemplo.json, quantas vezes quiser
import json,os
A=os.path.join(os.path.dirname(__file__),'..','data','exemplo.json'); m=json.load(open(A,encoding='utf-8')); L={l['id']:l for l in m['lugares']}; S=set(m['antes'])
# impressão do texto antigo, para o site trocar só o que o Mestre não mexeu
def cifra(s):
    h=2166136261; b=s.encode('utf-16-le')
    for i in range(0,len(b),2): h=((h^(b[i]|b[i+1]<<8))*16777619)&0xffffffff
    d='';n=h
    while n: d='0123456789abcdefghijklmnopqrstuvwxyz'[n%36]+d;n//=36
    return d or '0'
def troca(o,caminho,**novo):
    for k,v in novo.items():
        if o.get(k)!=v:
            if isinstance(o.get(k),str): S.add(cifra(f'{caminho}/{k}/{o[k]}'))
            o[k]=v
troca(next(n for n in L['ex-kumoyama']['npcs'] if n['id']=='ex-kumoyama-n0'),'lugares/ex-kumoyama/npcs/ex-kumoyama-n0',nome='Odran')
t=L['ex-kagerou']['trilha']
troca(t['calma'][0],'lugares/ex-kagerou/trilha/calma/ex-m0',yt='qQ0HZpR1giQ',nome='Tradicional (medieval) — “Saltarello” (alaúde, castelo de Narva)')
troca(t['combate'][0],'lugares/ex-kagerou/trilha/combate/ex-m1',yt='iZgqUUId6lY',nome='oldworldmusics — “Siege of the Burning Castle” (cerco, batalha medieval épica)')
m['antes']=sorted(S); m['versao']=8; json.dump(m,open(A,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print('ok',len(S))
