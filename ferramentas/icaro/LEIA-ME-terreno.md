# Terreno do perfil Ícaro

Fontes: relevo aberto "terrarium" (elevation-tiles-prod) e Overture Maps (costa, águas, matas). Trabalhar numa pasta à parte, com `dem/`, `ov/`, `coast/` e `grid/` ao lado dos scripts; a saída vai para `mundos/icaro/data` (o `OUT` de cada script).

Ordem para refazer tudo:

1. `ovt`, `separar`, `terra0`, `fetch`: baixam e separam as fontes.
2. `costa` → `lagos` → `tiles` → `nilo`: linha da costa, lagoas, lista de ladrilhos e braços do Nilo.
3. `grid jp 9 19.0 30.05 32.75 40.45` e `grid asia 8 12.0 26.05 39.98 43.5`; depois `rivers jp` e `rivers asia`.
4. `mata` → `nature` → `eco_ic`: matas, montanhas desenhadas, tipo de vegetação e brejos.
5. `raster_tiles`, `eco_tiles`, `raster9` → `vec` (apagar antes `grid/vidx.json`) → `vales` → `alto` → `index`.
6. `nomes` escreve `nomes.js`; `abertura` escreve `abertura.svg`.

`jp` é a área detalhada (Grécia e costa do Egito, níveis 9 e 10); `asia` é a região inteira (níveis 3 a 8). `ver` desenha a costa num PNG para conferir.
