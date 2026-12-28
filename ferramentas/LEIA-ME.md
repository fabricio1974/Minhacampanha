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
