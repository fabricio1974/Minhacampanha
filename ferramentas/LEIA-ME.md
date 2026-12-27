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

`tudo.sh` roda os passos 4 a 6. `medidor.py` confere se todo afluente encosta no rio maior.

Python: numpy, scipy, opencv, shapely, scikit-image, mercantile, pyogrio, cairocffi, Pillow, fonttools.
