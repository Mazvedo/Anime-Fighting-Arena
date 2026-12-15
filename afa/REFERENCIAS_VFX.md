# Golpes em pixel art

A camada anime_vfx.py complementa as animações do projeto. A seleção considera o nome da técnica e, em seguida, a família visual do personagem e a cor definida pelo jogo. Golpes rápidos usam rastros menores. Os projéteis usam as coordenadas da própria área de contato. As dimensões das partículas são decorativas.

## Pesquisa de técnicas

Descrições públicas consultadas para comparar poderes e nomes com os arquivos em characters/. As cores, formas, durações e trajetórias são interpretações para este jogo. As páginas também tratam do mangá. Não houve análise dos episódios quadro a quadro.

- [Naruto](https://en.wikipedia.org/wiki/Naruto_Uzumaki) — esfera de chakra e variação com vento. Órbitas cruzadas no Rasengan e quatro pontas no Rasenshuriken.
- [Sasuke](https://en.wikipedia.org/wiki/Sasuke_Uchiha) e [Killua](https://en.wikipedia.org/wiki/Killua_Zoldyck) — eletricidade representada por ramificações irregulares.
- [Tanjiro](https://en.wikipedia.org/wiki/Tanjiro_Kamado) — arcos com espuma na Respiração da Água e chamas no Hinokami Kagura.
- [Izuku](https://en.wikipedia.org/wiki/Izuku_Midoriya) — filamentos de energia negra no Blackwhip.
- [Gojo](https://en.wikipedia.org/wiki/Satoru_Gojo) — núcleo violeta com satélites azul e vermelho.
- [Goku](https://en.wikipedia.org/wiki/Goku) e [Vegeta](https://en.wikipedia.org/wiki/Vegeta) — feixes com anéis e linhas de velocidade, diferenciados por técnica.
- [Ichigo](https://en.wikipedia.org/wiki/Ichigo_Kurosaki) — crescente de energia no Getsuga.
- [Jotaro](https://en.wikipedia.org/wiki/Jotaro_Kujo) e [Luffy](https://en.wikipedia.org/wiki/Monkey_D._Luffy) — múltiplos rastros nas sequências rápidas.

Para os demais, o desenho parte das descrições, paletas e efeitos existentes no projeto. Variações e skins podem compartilhar efeitos.

## Verificação

Execute `python verificar_vfx.py` na pasta afa. O teste percorre as entradas jogáveis e renderiza amostras de preparação, execução e projéteis em memória. Inclui variantes e nomes alternativos. Não simula todas as combinações de adversários.
