# Revisão dos combos J/K

Base: versão Power (199 IDs jogáveis, incluindo skins; 29 arenas).

- J: quatro etapas. K: três etapas. Cada toque encadeia uma etapa; segurar não repete.
- A transição usa a pose atual da etapa anterior; interpolação suave e retorno à postura de descanso.
- Foram preservadas as coreografias nativas existentes, revisados perfis genéricos e refeitos 18 conjuntos de coreografia destacados no combo_flow.py.
- Combos são gratuitos em KI. Finais têm reações variadas; K termina com elevação arcade.
- Skins que compartilham a base conservam o mesmo kit.
- Os especiais, os supremos e os golpes direcionais não foram redesenhados.

Validação lógica: 796 cadeias completas (J/K, ambos os sentidos, 199 IDs), 31.082 amostras numéricas de pose e 16 testes de toque único. Não foi possível executar Pygame/SDL nativo neste ambiente; a aparência e o desempenho de cada animação ainda precisam de conferência no jogo.

Teste: python tests/test_normal_combos.py
