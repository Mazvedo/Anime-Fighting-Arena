# Tanjiro — atualização de animações e VFX

- Clarão de contato laranja/branco, faíscas e ondas no ponto de colisão, com variação de água/fogo. O efeito é emitido somente quando o golpe acerta, não ao errar ou ser defendido.
- Animações de espada com preparação, movimento interpolado, passagem da lâmina, retorno e trilha baseada na posição da lâmina. J e K usam sete poses de combo próprias.
- Efeitos de água e fogo diferenciados, com investidas de luz e arcos inspirados no vídeo de referência.

## Novos comandos (no ar, segure S)
- S + J — Pétala de água
- S + K — Arco de retorno
- S + I — Moinho de água
- S + O — Chama descendente
- S + L — Rastro solar descendente

Os controles originais foram preservados. As adições são adaptações procedurais do visual do vídeo, não cópias exatas dos sprites originais.

## Verificação
A lógica de contato e as poses foram verificadas em 94 simulações para ambos os lados. O ambiente de edição não dispõe de Pygame, portanto a renderização final em janela não foi verificada.
