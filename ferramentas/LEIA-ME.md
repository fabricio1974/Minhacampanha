# Como o mapa foi gerado

Só é preciso mexer aqui para refazer o relevo, a costa, os rios ou os símbolos. Para usar o site, ignore esta pasta.

Os programas ficaram como foram usados, com caminhos fixos em `/home/claude/work` (trabalho) e `/home/claude/minhacampanha` (site). Para rodar em outro lugar, troque esses caminhos.

1. `fetch.py`, `z10list.py`, `fetchl.py`: baixam o relevo (Terrain Tiles).
2. `grid.py`: junta o relevo em grades. `lakes.py`: acha os lagos.
3. `coast.py` e `sobras.py`: costa do OpenStreetMap, sem portos nem aterros.
4. `hydro.c` (compilar com `gcc -O3 -shared -fPIC -o hydro.so hydro.c -lm`) e `rivers.py`: rios.
5. `nature.py` e `volcoes.py`: picos e vulcões. `eco.py`: florestas e brejos.
6. `raster_tiles.py`, `eco_tiles.py`, `raster9.py`, `vec.py`, `index.py`: gravam `data/`.
7. `atlas.py`, `icons.py`, `tex.py`, `cartela.py`, `font.py`: gravam `assets/`.

8. `carve.c` (compilar com `gcc -O3 -shared -fPIC -o carve.so carve.c -lm`) e `vales.py`: relevo do 3D, com os vales escavados ao longo dos rios. `alto.py`: terreno suavizado que a câmera acompanha.
9. `arvores3d.py`: árvores, casas, castelos e fumaça da vista de perto.
10. `exemplo_base.py` e `exemplos_rotas.py`: o mundo de exemplo, com as estradas traçadas pelo caminho mais fácil no relevo.

`tudo.sh` roda os passos 4 a 6. `medidor.py` confere se todo afluente encosta no rio maior.

Python: numpy, scipy, opencv, shapely, scikit-image, mercantile, pyogrio, cairocffi, Pillow, fonttools.
- `orgs_ex.py`: as organizações do mundo de exemplo, com retratos e figurantes. Roda depois de `acervo.py`.
- `acervo.py`: recorta e leva ao mundo de exemplo as imagens escolhidas do acervo (lê os originais de `drive/`, que não ficam aqui).
- `assar.js`: grava em `data/tinta/` os ladrilhos prontos do mapa de longe (níveis 3 a 7). Rode de novo, com `TINTA_V` maior em `js/pintor.js`, sempre que o desenho do mapa mudar.
  Mudou um bioma ou uma lavoura do mundo de exemplo? Rode com `EXEMPLO=1`: ele grava em `data/tinta/exemplo/` só os ladrilhos que as terras do exemplo tocam, com a marca de cada um em `data/tinta/exemplo.json`.
  Para outro perfil: `MUNDO=mundos/icaro node assar.js "http://localhost:8000/?perfil=icaro"`.
- `icaro/`: tudo do perfil do Ícaro. O terreno está em `LEIA-ME-terreno.md`; `arte-*` faz os desenhos; `saber.py` monta o que ele sabe, `juntar.py` traça estradas e rotas por cima (rode os dois, nessa ordem) e `saber_confere.py` acha ligação solta e imagem faltando. Mudou o `mundo.json` depois de publicado? Aumente o `v`.
- `exemplo_v6.py`, `exemplo_v7.py` e `exemplo_v8.py`: as últimas versões do mundo de exemplo (cidades novas e biomas; monstros fixados, força das organizações e o grupo; troca do que entregava o lugar). Mudou um texto do exemplo? Aumente `VERSAO_EX` em `js/dados.js`.
- `dnd/`: faz `data/dnd/` a partir do SRD 5.2 (cópia do projeto Open5e, caminho em `norma.py`). `dnd.py` traduz os monstros por frases-modelo (`frases_pt.txt`, `regras.py`, `nomes_pt.py`, `monstros_pt.txt`, que também diz onde cada um vive); `magias_pc.py` monta as listas de magia das classes. No fim, `dnd.py` diz quantas frases ficaram sem tradução.

## Pacotes do terreno

`pacotes.py` junta os arquivos soltos de `data/{d,e,h,v}` (níveis 8 a 10) em `data/p`, com a altitude arredondada onde não se nota. Rode sempre que esses arquivos mudarem. Os soltos continuam no repositório: servem de reserva e para refazer os pacotes.

O jsDelivr entrega os pacotes mais depressa que o GitHub Pages, mas não atende repositório com mais de 50 MB. Por isso há dois ramos só com dados: `terreno` (cópia de `data/p`) e `tinta` (cópia de `data/tinta`). Mudou uma das pastas: refaça o ramo dela, envie e rode `pacotes.py ramos <sha do terreno> <sha da tinta>`. Se o jsDelivr falhar, o site usa a cópia dele mesmo.

## Desenhos (`desenhos/`)

- `icones.py`: gravuras antigas viram os símbolos dos lugares.
- `xilo.py`: pinheiros-negros e salgueiros das xilogravuras de Moronobu, com contorno e aguada.
- `cena.html` e `tira.js` fotografam os modelos 3D; `pena.py` contorna e pinta.
- `atlas_novo.py`: põe tudo em `assets/arvores.webp`, a partir de `arvores-base.webp` (o que sai de `arvores3d.py`).

## Construções (`js/modelos.js`)

Cada modelo é uma função. As casas são elásticas: `f(a, b)` é uma fração da frente ou do fundo mais uma sobra em passos, e `z(a, b, c)` é uma fração da parede, do telhado e uma sobra. Assim a mesma casa serve a qualquer terreno. Torres, templos e castelos são feitos em passos e recebem uma escala.

- Para criar uma casa: escreva a função em `js/modelos.js` e ponha o nome, o peso e as cores na lista do povo em `js/vestir.js`.
- Mudou uma torre, um templo ou um castelo? Rode `node ferramentas/alturas.mjs`, que mede os modelos para as sombras, e aumente `FEITIO.chao` em `js/pintor.js`.
- Mudou qualquer modelo? Rode também `node ferramentas/faces.mjs` (uns 20 segundos). Se esquecer, o modelo mudado continua aparecendo inteiro, só um pouco mais lento, a não ser que tenha o mesmo número de faces.
- `simbolos3d.mjs` e `colar_simbolos.py`: os símbolos do mapa de longe, fotografados dos mesmos modelos e colados em `assets/arvores.webp`. Com `PERFIL=icaro` nos dois, os do Ícaro.

Os pacotes de origem não estão no repositório. Baixe-os nos endereços dos créditos do `README.md`.

## Lavouras, pastos e mina (`js/malha.js`, `js/cava.js`)

- O campo é montado em quadras de 512 px do nível 11 (uns 16 km), uma vez por trabalhador, e o resultado serve a todos os níveis de zoom e às figuras (gado, casas, salgueiros). O selo da quadra (`seloQuadra`) junta o uso da terra, as estradas, as cidades e o relevo dela, e entra no nome do ladrilho guardado.
- Mudou o jeito de lavrar, cercar ou pintar a mina? Suba `FEITIO.mundo` em `js/pintor.js`. Mudou a altura da mina? Suba também `FEITIO.chao`.
- O perfil do Ícaro (`estilo: 'grego'`) continua com o desenho antigo de `js/terra.js` (`lavrar` e `cavar`).
- O mapa de longe não usa nada disto: os ladrilhos assados continuam valendo.
