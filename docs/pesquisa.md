# Pesquisa: o que um mapa de campanha precisa ter

Feita em 27/12/2026, antes de construir o site.

## Funções

| Função | Quem tem | Aqui |
|---|---|---|
| Pontos clicáveis ligados a notas | World Anvil, LegendKeeper, Campfire | Sim: clique no mapa, escolha o símbolo, abre o caderno |
| Áreas com nome (reinos, regiões) | World Anvil, LegendKeeper, Azgaar | Sim: Domínio (reino, monstro, perigo) |
| Caminhos e estradas | World Anvil, LegendKeeper, Azgaar | Sim: estrada, trilha, rota marítima |
| Ligar e desligar camadas | Todos | Sim: 14 camadas |
| Mostrar coisas conforme o zoom | LegendKeeper | Sim: automático por tipo, com ajuste em cada lugar |
| Escala, medida e tempo de viagem | LegendKeeper, Azgaar, Campfire | Sim: quilômetros reais e dias a pé ou de navio |
| Busca | LegendKeeper, World Anvil | Sim: lugares, NPCs, domínios e nomes naturais |
| Nomes editáveis no mapa | LegendKeeper, Azgaar | Sim: clique em qualquer nome natural |
| Baixar e abrir cópia | Azgaar, LegendKeeper | Sim: arquivo .json |
| Mapa dentro do mapa (cidade por dentro) | World Anvil, LegendKeeper | Ainda não |
| Visão dos jogadores, sem segredos | World Anvil, LegendKeeper | Ainda não |
| Culturas, religiões, população | Azgaar | Ainda não |

## Camadas que os geradores usam

O Azgaar separa o mapa físico (altitude, biomas, rios, relevo) do político (estados, províncias, fronteiras, rotas, marcadores). O site segue essa divisão: **Natureza** e **Mundo**.

## Desenho

- **Montanhas:** o truque descrito por John Nelson (Esri) é trocar a altitude por símbolos de montanha, com tamanho conforme a altura e espaçamento irregular. Aqui, cada símbolo fica sobre um pico real e o tamanho sai da altura e do desnível.
- **De perto:** hachuras no sentido da descida do terreno, como nos mapas dos séculos XVIII e XIX.
- **Costa:** sombra no mar que clareia para longe da terra.
- **Floresta:** massa de copas com troncos só na borda de baixo.
- **Nomes:** hierarquia por tamanho, clarão de papel atrás das letras, nomes de serra inclinados com a serra, nunca um sobre o outro.
- **Vegetação sem gente:** o Japão é quase todo mata. Coníferas no frio e no alto, faias no norte, mata sempre-verde no sul e na costa.

## Fontes

- World Anvil, mapas interativos: https://www.worldanvil.com/learn/map-making/maps
- LegendKeeper, ferramenta de mapas: https://www.legendkeeper.com/changelog/legendkeeper-0-18-0-0/
- Campfire, mapas: https://campfirewriting.com/interactive-maps
- Azgaar, histórico de versões: https://github.com/Azgaar/Fantasy-Map-Generator
- Esri, mapas de fantasia (parte 1): https://www.esri.com/arcgis-blog/products/arcgis-online/analytics/fantasy-maps-pt-1-mountainification/
- Zonas de vegetação do Japão, Centro de Biodiversidade: https://www.biodic.go.jp/reports/2-2/aa029.html
- Pincéis de K. M. Alexander (CC0): https://www.kmalexander.com/free-stuff/fantasy-map-brushes/
