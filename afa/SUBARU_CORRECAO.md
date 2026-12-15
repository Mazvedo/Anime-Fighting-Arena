# Correção Subaru
- Disparo das assistências detecta a passagem pelo quadro de invocação, mesmo quando a animação avança dois quadros de uma vez.
- VFX de Re:Zero passam diretamente ao renderizador dedicado, com coordenadas e raios inteiros. Caso uma operação gráfica falhe, um efeito simples substitui apenas o desenho e o erro é registrado; a lógica de combate permanece intacta.
- O efeito de retorno termina também em batalhas de equipe.
- O arquivo erro_jogo.log registra erros gráficos e exceções fatais para diagnóstico.
- Mantidos os sprites, o moveset, a chance de 10% de reviver, o KI e as regras de supremos da versão anterior.
- Testes: 26 aprovados em ambiente de simulação com camada compatível com Pygame, incluindo 94 execuções de comandos do Subaru. O fechamento relatado não foi reproduzido e o Pygame nativo ainda precisa ser validado.
