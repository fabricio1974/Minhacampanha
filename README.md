# Minha Campanha

Mapa interativo para planejar a campanha: o Japão real, três mil anos depois do fim, desenhado a nanquim sobre pergaminho.

## Usar

- **Clique no mapa** para criar um lugar. Escolha o símbolo e o caderno abre com Notas, NPCs, Locais, Ganchos e Segredos.
- **Domínio** desenha um reino, um território de monstro ou uma zona de perigo.
- **Rota** desenha estradas. **Medir** dá quilômetros e dias de viagem.
- **Clique num nome natural** (rio, serra, mar) para renomear ou ocultar.
- O botão da montanha inclina o mapa e ergue o relevo. Arraste com o botão direito para girar.

A campanha fica guardada no navegador. Em **Arquivo**, baixe uma cópia para levar a outro aparelho.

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
| `js/app.js` | Mapa, ferramentas, caderno, busca |
| `js/pintor.js` | Desenha cada pedaço do mapa (roda em segundo plano) |
| `js/dados.js` | Guarda, baixa e abre a campanha |
| `js/tipos.js` | Tipos de lugar, domínio e rota: mude aqui para criar novos |
| `js/nomes.js` | Nomes naturais |
| `data/` | Costa, rios, montanhas, relevo e vegetação, por nível de zoom |
| `assets/` | Papel, símbolos e letras |
| `ferramentas/` | Programas em Python e C que geraram `data/` e `assets/` |
| `docs/pesquisa.md` | A pesquisa que guiou o site |

## Créditos

- Relevo: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen; SRTM, GMTED2010, ETOPO1 e outras fontes).
- Costa: © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL). Aterros e portos modernos foram retirados.
- Símbolos: [K. M. Alexander](https://www.kmalexander.com/free-stuff/fantasy-map-brushes/), CC0. Os castelos vêm de um mapa japonês do século XVII.
- Papel: [ambientCG](https://ambientcg.com), CC0.
- Letras: Cartografa (Uncial Antiqua modificada, com k, P, t e g redesenhados) e Alegreya, licença OFL.
- Mapa: [MapLibre GL JS](https://maplibre.org), BSD.

Rios e lagos foram calculados a partir do relevo. As florestas e brejos são uma estimativa da vegetação natural pelo clima e pela altitude, não um levantamento.
