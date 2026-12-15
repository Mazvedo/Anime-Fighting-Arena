# Ken Kaneki — Tokyo Ghoul

Personagem novo, com uma única entrada na seleção. Três kits internos de 47 comandos (incluindo aliases/combos). Inspirados na referência de 4min25s: roupa preta e calça clara, roupa escura de kagune, aparência escura de cabelo preto no fim. O terceiro estágio é uma interpretação visual da referência, não uma reprodução literal do MUGEN.

- U + L no chão: evolui para a próxima forma, custa 3 barras de KI. 90 ticks (1,5 s), pausa de combate igual às outras evoluções. Vida não é restaurada; o cronômetro não reinicia. A última forma usa U + L como supremo. No ar, a combinação é um golpe, não uma evolução.
- A forma volta à inicial no novo round.
- Sprite próprio com quatro fitas de kagune animadas, máscara, cabelo e roupas diferentes. Animações de entrada, ataques, passos e transformações.
- Efeitos em arcos, espirais, partículas e clarões, com projeções de energia fictícias; efeitos escarlates e violetas, escurecimento nos supremos.
- Preserva a base David_Refeito enviada pelo usuário e as regras globais de combate/KI.
- `python exportar_kaneki.py` exporta sprites e folhas PNG de todas as formas.

Verificação: 181 IDs jogáveis carregados, 4 testes de lógica (incluindo duelo/equipes e 21 comandos principais causando dano), 1128 amostras de golpes e 10 de transformação renderizadas em camada compatível com Pygame. Falta validar com SDL/Pygame nativo. O vídeo é referência, não foi copiado quadro a quadro.
