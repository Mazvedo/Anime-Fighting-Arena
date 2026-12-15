# Edo Tensei — aliados CPU
- L+I/I+L (e variações aéreas): invoca Hashirama e Tobirama reais, usando seus movesets, atributos de movimento, IA e sprites do elenco. O custo de 3 barras foi mantido.
- Cada invocado tem 1 HP e começa com 2 barras de Ki. Um acerto não bloqueado o elimina com fumaça; a defesa continua normal. A invocação em si não causa dano direto.
- Não há dano amigo. Não há duração fixa: os invocados permanecem até um acerto, derrota do invocador ou fim do round. Uma nova invocação repõe apenas os aliados perdidos.
- Invocados não contam como membros principais para vitória, HUD ou treinamento. Não há barra de vida separada; o nome identifica a CPU.
- Os caixões continuam como efeito de entrada; os personagens de efeito antigos não são desenhados.
- Testes automatizados com adaptador gráfico; Pygame nativo não disponível. Testes legados test_logic.py (limiar de dano anterior ao balanceamento) e test_mode_transitions.py (mock sem atributo teams) já falhavam igualmente na versão original.
