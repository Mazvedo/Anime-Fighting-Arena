# Eren: três formas e Estrondo

- Um único personagem selecionável. U + L (3 barras de KI) evolui de humano para Titã de Ataque, e novamente para Fundador. As evoluções não restauram a vida; o cronômetro fica pausado por 144 ticks durante cada transição. O próximo round começa na forma humana.
- Humano e Titã de Ataque têm 47 comandos cada, incluindo aliases e combos. Os conjuntos foram diferenciados: mobilidade e clarões dourados na forma humana; impactos sísmicos, golpes pesados e cristalização no Titã de Ataque.
- Fundador: apenas L (Estrondo, sem custo adicional). A marcha começa uma única vez e novos titãs colossais entram no cenário a cada 78 ticks, atravessando-o na direção inicial do Fundador. O contato causa dano pelas regras normais do combate. Os titãs continuam andando mesmo após o contato.
- O Fundador não anda, salta, dá dash, carrega KI manualmente nem executa outros golpes. A posição é restaurada após a resolução de colisões e empurrões. Pode receber dano. A marcha termina por KO do Fundador, fim do round ou ausência de adversários vivos. Em equipes, continua enquanto houver adversários vivos.
- Arte procedural estilizada e não gráfica. Mantidas as correções anteriores do Yamamoto.
- Testes automatizados: 8 de Eren, 4 de Hitsugaya e 4 de deuses da destruição. Renderização de amostras usando camada compatível com Pygame; execução gráfica nativa ainda não testada.
