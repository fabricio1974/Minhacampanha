# Minha Campanha

Mapa interativo para planejar a campanha: o Japão real, três mil anos depois do fim, desenhado a nanquim sobre pergaminho.

## Usar

- **Role para perto** e a câmera desce sozinha: de longe o mapa é plano, perto do chão o relevo se ergue. Arraste com o botão direito para girar e inclinar. A rosa dos ventos volta o norte para cima. Em **Camadas** dá para desligar a descida.
- **Clique no mapa** para criar um lugar. O caderno abre com Notas, NPCs, Locais, Ganchos, Trilha e Segredos.
- **Domínio** desenha um reino, um território de monstro ou uma zona de perigo. **Rota** desenha estradas, trilhas e rotas de navio. **Medir** dá quilômetros e dias de viagem.
- **Cidade** desenha os limites de uma cidade, vila, porto, fortaleza ou ruína, e o site constrói lá dentro: ruas, casas, praças, muralha, castelo, docas e campos, seguindo o rio, a costa, a encosta e as estradas que já existem ali. Na aba **Planta** dá para gerar outra, mudar tamanho, casas, muralha e distritos (nome, uso e posição), ver a planta de cima e guardá-la como imagem. Cada distrito pode ter página própria.
- **Terra** desenha o uso da terra: arrozal, plantação, chá, pomar, pasto, mata plantada, mata derrubada, terra queimada, mina e salina. A mata some ali, o chão muda no mapa e de perto, e os arrozais viram terraços na encosta. Nos ajustes de uma cidade dá para escolher quanta lavoura existe em volta dela.
- **Ligações**: em qualquer texto, digite `[[` e escolha com o que ligar: lugar, NPC, personagem, música, nota, rota, tudo. A aba **Ligações** mostra o que cita e quem é citado, acha nomes escritos sem ligação e cria laços com nome ("deve uma fortuna"). Mudar um nome muda as ligações. `Ctrl+K` vai para qualquer coisa.
- **Quadros** são telas infinitas: dois cliques criam uma carta, as bolinhas das bordas puxam setas, a roda anda, `Ctrl`+roda aproxima. Arraste coisas da campanha da lista "Da campanha".
- **Organizações** ficam ao lado dos quadros: guildas, guardas, assassinos, cultos, famílias. Cada uma tem duas árvores. A de **comando** mostra quem obedece a quem, com postos vagos; a de **família** é genealógica, com casais, filhos e netos. Escolha um cartão para pôr subordinado, chefe, filho, par, pai ou irmão, ou arraste um cartão sobre o outro. **Ao quadro** leva a organização, ou a árvore inteira, para um quadro.
- **Figurantes** são grupos de imagens de gente sem nome (soldados, capangas). **Chamar para a luta** sorteia quantos você pedir, sem repetir figura, e numera cada um. Clique em quem cair. **Janela dos jogadores** abre outra janela só com as figuras e os números, para outro monitor ou para transmitir. Qualquer imagem ampliada também tem o botão **Mostrar aos jogadores**.
- **Teia** mostra todas as ligações de uma vez, com filtros, ou só o que está em volta de uma coisa.
- **Árvores demais?** Em Camadas, "Perto do chão", há o controle da quantidade.
- **Clique num nome natural** (rio, serra, mar) para renomear ou ocultar.
- **Imagens**: arraste para o caderno, cole com Ctrl+V ou use o botão. Vale para lugares, domínios, rotas, locais e NPCs. "Fotografar no mapa" usa a vista 3D como imagem do lugar.
- **YouTube Premium**: o player usa a conta aberta no navegador. Se o navegador bloquear cookies de terceiros, permita `youtube.com` ou use **Abrir no YouTube**.
- **Trilha**: cada lugar e domínio tem faixas de calma e de combate, vindas do catálogo do Music RPG, do YouTube ou de um arquivo seu. Com "Seguir o mapa", a música muda conforme o lugar para onde você olha.
- **Caderno do mundo** (no Índice) guarda notas, NPCs e trilha que valem para a campanha inteira.
- Os reinos e cidades que já vêm no mapa são exemplos. Saem juntos em **Arquivo → Tirar os exemplos**.

## Outra campanha no mesmo site

A fita **Campanhas**, embaixo do título, troca de perfil. Cada um tem o seu mapa, os seus dados e a sua gaveta no navegador: mexer num não toca no outro. Sem nada no endereço, abre a do Japão. O do Ícaro abre em `?perfil=icaro`.

O perfil do **Ícaro** é o caderno de quem joga: da Mani, na Grécia, até a costa do Egito, só com o que o personagem viu ou ouviu. O que ele só ouviu falar aparece mais apagado. Ele fica no navegador e na cópia baixada em **Arquivo**; não vai para o banco. Quando `mundos/icaro/mundo.json` muda no site e o `v` dele aumenta, o caderno recebe o que é novo sem desfazer o que foi escrito à mão.

Para criar outro perfil, copie um dos blocos de `js/perfil.js` e faça a pasta dele em `mundos/`.

## Onde fica guardado

Tudo fica no navegador. Com a **senha do Mestre** (em Arquivo), também vai para o banco e abre em qualquer aparelho. Quem não tem a senha não lê nem grava nada lá. O banco guarda uma versão a cada dez minutos de trabalho, em "Versões anteriores".

O banco é o projeto Supabase `oneshot-cartas`, só nas tabelas com prefixo `campanha_`, no balde privado `campanha` e na função `campanha`. O código está em `docs/banco/`. Esqueceu a senha? No painel do Supabase, apague a linha de `campanha_mestre` e crie outra pelo site; a campanha continua lá.

## Publicar no GitHub Pages

Em *Settings → Pages*, escolha *Deploy from a branch*, ramo `main`, pasta `/ (root)`. O site aparece em `https://fabricio1974.github.io/Minhacampanha/`.

## Testar no computador

```
python -m http.server 8000
```

Depois abra `http://localhost:8000`. Abrir o `index.html` direto, com dois cliques, não funciona: o navegador bloqueia a leitura dos dados.

## Como é feito

| Pasta | O que tem |
|---|---|
| `js/app.js` | Mapa, ferramentas, caderno, busca, imagens, trilha |
| `js/perfil.js` | Os perfis: região, dados, desenhos e gaveta de cada campanha |
| `js/camera.js` | A descida: inclinação e relevo conforme o zoom |
| `js/cena.js` | Árvores, bichos e símbolos em pé, em WebGL |
| `js/cidade.js` | Gerador de cidades, vilas e ruínas: distritos, quadras, casas, muralha, e o desenho visto de cima |
| `js/predios.js` | As casas em 3D, presas ao terreno |
| `js/predios-grego.js` | Torres, casas caiadas, cúpulas e barcos do Mediterrâneo |
| `js/plantas.js` | O que cada tipo de lugar gera por padrão, e os usos dos distritos |
| `js/terra.js` | Uso da terra: talhões, terraços, pastos, minas, de longe e de perto |
| `js/elos.js` | Quem se liga a quem, calculado a partir de tudo o que foi escrito |
| `js/escrita.js` | Campos de texto com `[[ligações]]`, autocompletar e formatação |
| `js/quadro.js` | Os quadros (telas infinitas) |
| `js/teia.js` | A teia, inteira e em miniatura |
| `js/orgs.js` | Organizações, figurantes e a tela da luta |
| `js/arvores.js` | A conta de onde cai cada cartão nas árvores de comando e de família |
| `jogadores.html` | A janela que os jogadores veem |
| `js/util.js` | Peças pequenas usadas por todos |
| `js/letras.js` | Nomes presos ao mapa |
| `js/pintor.js` | Pinta o mapa de longe, o chão de perto, reinos e rotas, e semeia as plantas (roda em segundo plano) |
| `js/oficina.js` | Distribui o trabalho dos pintores e lê a altitude |
| `js/trilha.js` | Tocador e catálogo |
| `js/dados.js` | Guarda no navegador, imagens e cópias |
| `js/banco.js` | Conversa com o banco |
| `js/tipos.js` | Tipos de lugar, domínio, rota e uso da terra: mude aqui para criar novos |
| `js/nomes.js` | Nomes naturais |
| `data/` | Costa, rios, montanhas, relevo e vegetação, por nível de zoom |
| `data/exemplo.json` | O mundo de exemplo |
| `assets/` | Papel, símbolos, letras e as figuras do 3D (`arvores.webp`) |
| `data/tinta/` | O mapa de longe já pintado (feito por `ferramentas/assar.js`), para abrir depressa |
| `ferramentas/` | Programas em Python e C que geraram `data/` e `assets/` |
| `mundos/icaro/` | O perfil do Ícaro: `mundo.json` (o que ele sabe), `nomes.js`, `data/`, `assets/` e `imgs/` |
| `docs/pesquisa.md` | A pesquisa que guiou o site |
| `docs/imagens.md` | De onde veio cada imagem do mundo de exemplo e o que ainda falta |

## Créditos

- Relevo: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen; SRTM, GMTED2010, ETOPO1 e outras fontes).
- Costa: © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL). Aterros e portos modernos foram retirados.
- Costa, rios e uso do solo do perfil do Ícaro: © colaboradores do OpenStreetMap e [Overture Maps Foundation](https://overturemaps.org) (ODbL).
- Imagens do perfil do Ícaro: de vários artistas, com os direitos deles. A lista está em `mundos/icaro/imgs/CREDITOS.md`.
- Montanhas, matas e navios do mapa de longe: [K. M. Alexander](https://www.kmalexander.com/free-stuff/fantasy-map-brushes/), CC0.
- Símbolos dos lugares, árvores, casas, castelos, bichos, rostos, vinhetas e a mesa de madeira: desenhados para este mapa (`ferramentas/arvores3d.py`, `simbolos2d.py`, `vinhetas.py`, `mesa.py`).
- Personagens e parte dos lugares do mundo de exemplo: ilustrações do acervo do Fabrício, de outros artistas, com os direitos deles. A lista está em `docs/imagens.md`. As outras imagens dos lugares são fotos do próprio mapa.
- Papel: [ambientCG](https://ambientcg.com), CC0.
- Letras: Cartografa (Uncial Antiqua modificada, com k, P, t e g redesenhados) e Alegreya, licença OFL.
- Mapa: [MapLibre GL JS](https://maplibre.org), BSD.

Rios e lagos foram calculados a partir do relevo. As florestas e brejos são uma estimativa da vegetação natural pelo clima e pela altitude, não um levantamento.
