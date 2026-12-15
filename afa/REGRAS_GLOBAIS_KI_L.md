# Regras globais de combate

- Todos os slots que incluem `ult` (L, direcionais, aéreos e combinações) têm resistência a interrupções durante a execução, incluindo preparação e recuperação. Não podem ser cancelados em outro golpe. Continuam recebendo dano; um KO encerra o golpe. A aterrissagem não encerra antecipadamente um L aéreo. Parada temporal ainda pausa a ação, mas não elimina um L em andamento.
- Defesa desabilitada durante hitstun e por mais 9 quadros úteis de recuperação no chão (0,15 s). Bloqueios bem-sucedidos continuam podendo ser encadeados. A regra é compartilhada por jogadores e CPU.
- Cada barra tem 25 pontos: 90 quadros úteis de carga manual (1,5 s) ou 180 de regeneração passiva (3 s), a 60 Hz. A regeneração passiva mantém as condições anteriores: no chão ou salto, fora de hitstop, sem somar à carga manual. Limite de quatro barras. Custos inalterados.
- Dano causado: 5% do dano em pontos de KI, máximo de 3 pontos por concessão (antes 2,5% e 1,5 ponto). Intervalo compartilhado de 15 quadros, para evitar ganho excessivo em ataques de múltiplos acertos. Ganho por receber dano permanece igual.

Testes de lógica: `python -m unittest discover -s tests -p test_global_super_rules.py` e `python -m unittest discover -s tests -p test_ki_system.py`.
