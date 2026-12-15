# Endeavor — Hellflame

Novo personagem selecionável em My Hero Academia, sobre a base Mirio Moicano. Sprite articulado lateral com uniforme azul-marinho, ombreiras prateadas, manoplas segmentadas, painéis laranja e cabelo/barba de fogo animados. 47 comandos e aliases, incluindo J/K com combos distintos, ataques aéreos e agachados, entrada e corrida próprias.

- I: Hell Spider (6 acertos previstos); O: Jet Burn (5); D+I: avanço Jet Burn (7); D+O: lança flamejante (7).
- L: onda de fogo (14); I+L: Prominence Burn laranja (24); O+L: Prominence Burn azul (32); U+L: inferno de fogo (20).
- Efeitos de preparação, partículas, chamas em camadas e dissipação; escurecimento do cenário nos supremos. Mantém regras globais de KI.

Inspirado no vídeo de 88,4 segundos: investidas, golpes ascendentes, rajadas laranjas e final azul-branco. Distribuição de teclas, nomes e contagens são escolhas de implementação arcade; não são uma reprodução quadro a quadro.

Validação: sintaxe dos módulos, simulação de 11 especiais/supremos em ambas as direções, 644 quadros do sprite e 80 amostras de efeitos com camada de desenho compatível. Pygame nativo não disponível para teste interativo.
Exportar sprite e efeitos no Pygame: `python exportar_endeavor.py`. Testes: `python -m unittest discover -s tests -p test_endeavor.py`.
