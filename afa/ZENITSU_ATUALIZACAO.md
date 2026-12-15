# Zenitsu Agatsuma
- Personagem jogável no elenco Demon Slayer: sprite procedural próprio, cabelo loiro, haori laranja com triângulos, uniforme escuro e katana dourada.
- 47 slots de ataque, incluindo variações aéreas, combos normais e comandos combinados. Efeitos elétricos, rastros de movimento e flashes de contato.
- I: Trovão e Relâmpago; O: Seis Dobras; L: Oito Dobras; D+I: Velocidade Divina; D+L: Deus do Trovão Flamejante.
- Seleção aleatória na primeira célula da grade central. A escolha continua sorteando apenas personagens jogáveis; após confirmar, o painel mostra o resultado.
- Testes: 94 simulações Zenitsu, 532 impactos registrados; 86 posições distintas da grade; regressão Tanjiro. A janela gráfica não pôde ser executada neste ambiente (pygame ausente). Animações e efeitos são recriações, não extrações idênticas do vídeo.

## V2 — Investidas de trovão
- Descargas azuis e amarelas, núcleo branco, rastros horizontais persistentes, clarão azul e cruzes douradas no contato.
- Investidas em três ticks, com colisão de percurso e alternância de lado; o alcance é limitado e um adversário fora da altura correta não recebe dano.
- I: 2 passagens; O: 6; L: 8; D+I: 2 passagens rápidas; D+O: 7; D+L: sequência de 22; I+L: finalização cinematográfica de 2 passagens. No ar, variações próprias. Os limites da arena continuam valendo.
- Pose de preparação baixa, saída em alta velocidade, pose final, retorno à guarda e cenário escurecido com linhas douradas na finalização cinematográfica.
- Validação: 32 simulações de travessias, teste de erro por altura, 94 simulações de Tanjiro e compilação Python. A renderização gráfica não foi executada (Pygame indisponível); o vídeo foi usado como referência para recriação, não como fonte de quadros de sprite.
