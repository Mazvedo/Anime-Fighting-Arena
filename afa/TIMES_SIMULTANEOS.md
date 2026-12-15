# Times simultâneos
Jogar > Jogo Local / Contra CPU / CPU x CPU > Individual ou Times.
Selecione dois personagens diferentes para dupla ou confirme duas vezes o mesmo para solo.
Os membros entram juntos. Cada um tem vida, Ki e golpes próprios. A equipe perde quando todos seus membros são derrotados. No tempo, compara-se a fração de vida total restante.
Local: P1 e P2 controlam o primeiro membro vivo de suas equipes; os companheiros são CPUs. Contra CPU: P1 controla seu primeiro membro vivo, os demais são CPUs. CPU x CPU: todos são CPUs. Não há dano aliado nas colisões de combate.
O motor seleciona um inimigo por acerto e por projétil; prioriza inimigos que intersectam a hitbox. As técnicas específicas mantêm a lógica original, com alvo inimigo. Não há quatro controles humanos independentes.
Testes de simulação realizados sem Pygame; teste visual ainda necessário. O teste antigo test_continuous_beam_ultimates de test_logic.py falha igualmente na versão anterior (HP 10490), não alterado nesta atualização.
