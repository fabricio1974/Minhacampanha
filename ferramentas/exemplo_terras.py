# áreas de uso da terra do mundo de exemplo: (id, tipo, nome, centro, meia largura e altura em km, giro, frase, notas)
import json,math,random
T=[('arroz-kagerou','arrozal','Arrozais do Xogum',(139.50,35.93),19,11,-25,'Cada talhão tem o nome de um devedor.','Alimenta [[Kagerou]]. Quem colhe entrega três sacas em cada cinco a [[Tadaoki Hibana]].'),
('corte-bigornas','corte','O Roçado das Forjas',(139.13,35.72),9,7,10,'Dois mil tocos e nenhum passarinho.','A lenha daqui mantém acesas as forjas da [[Rua das Bigornas]]. Os lenhadores não ficam depois do pôr do sol.'),
('amoreiral','pomar','Amoreiral de Tane',(139.10,36.25),9,6,20,'As folhas alimentam os bichos-da-seda.','[[Vó Tane]] conhece cada árvore pelo nome.'),
('trigo-shirogane','roca','Trigais de Shirogane',(140.98,38.42),15,10,60,'Trigo baixo, plantado antes da neve.','Sustenta [[Shirogane]] no inverno.'),
('pasto-kurogane','pasto','Pastos de Kurogane',(141.12,39.83),13,9,75,'Cavalos pretos até onde a vista alcança.','Os cavalos do [[Domínio da Geada]] nascem aqui.'),
('terracos-kumo','arrozal','Mil Degraus de Kumoyama',(137.30,36.20),10,7,35,'Um terraço para cada família que subiu.','Quem desiste da subida perde o seu degrau.'),
('cha-sul','cha','Chá da Encosta do Fuji',(138.62,35.27),10,7,30,'Tem gosto de fumaça.','Servido na [[Casa de Chá do Vento Parado]].'),
('arroz-espelho','arrozal','Arrozais do Lago Espelho',(136.17,35.03),12,8,40,'À noite, cada tabuleiro guarda uma lua.','A água vem do lago. [[Mizukagami]] decide quem recebe primeiro.'),
('salina-akashima','salina','Salinas de Akashima',(133.985,34.60),8,4,12,'Branco de doer os olhos ao meio-dia.','Metade do sal some antes de chegar a [[Akashima]].'),
('mina-dragao','mina','Cava do Dragão Cego',(138.33,38.06),6,5,30,'Cada degrau levou dez anos.','Desce até a [[Mina do Dragão Cego]].'),
('pasto-aso','pasto','Pastos da Caldeira',(131.12,33.00),12,9,10,'O gado pasta em cima de um vulcão.','[[General Mikan]] cobra pedágio do rebanho.'),
('queimada-teias','queimada','A Queimada',(135.98,33.98),9,8,50,'Tentaram expulsar as aranhas com fogo.','Fica na beira da [[Mata das Jorougumo]]. Nada voltou a nascer.'),
('pasto-ezo','pasto','Campos da Grande Fogueira',(141.62,43.02),20,13,15,'Bisões, renas e três clãs que não se falam.','')]
def forma(c,rx,ry,g,s):
    r=random.Random(s);n=11;P=[]
    for i in range(n):
        a=2*math.pi*i/n;k=r.uniform(.78,1.16);x=rx*k*math.cos(a);y=ry*k*math.sin(a);t=math.radians(g);X=x*math.cos(t)-y*math.sin(t);Y=x*math.sin(t)+y*math.cos(t);P.append([round(c[0]+X/(111.32*math.cos(math.radians(c[1]))),4),round(c[1]+Y/111.32,4)])
    return P
if __name__=='__main__':
    A='/home/claude/minhacampanha/data/exemplo.json';ex=json.load(open(A));ex['terras']=[dict(id='ex-t-'+i,tipo=t,nome=n,pts=forma(c,rx,ry,g,i),resumo=f,notas=nt,ganchos=[],exemplo=True) for i,t,n,c,rx,ry,g,f,nt in T]
    json.dump(ex,open(A,'w'),ensure_ascii=False,separators=(',',':'));print(len(ex['terras']),'terras')
