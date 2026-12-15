# Arena Ascendente — trilha original do Anime Fighting Arena

Composição instrumental original, sintetizada por código, sem samples de músicas existentes ou vozes. 144 BPM, ré menor, 48 compassos, 80 segundos. Bateria eletrônica, baixo, sintetizadores, riff e melodia. OGG estéreo 44,1 kHz; reprodução contínua pelo pygame.mixer.music. A música é independente dos 45 efeitos sonoros. Em Configurações, ajuste Música de 0 a 100%; o ajuste dos efeitos foi preservado. A trilha diminui de volume no menu e na pausa e volta ao volume de combate automaticamente. Não reinicia ao trocar de tela.

## Correção KeyError: ''

O balanceamento agora atribui explicitamente a cada cópia de AttackData seu identificador no dicionário, corrigindo os slots vazios de Tobirama e Hiruzen e seus aliases. Não foram alterados valores de vida, dano, custos, poses ou VFX. Testes: todos os 5.148 comandos dos 125 personagens/variantes; 376 quadros dos dois Hokages através do adaptador gráfico; 68 sequências de combate; seis testes dos efeitos e seis de skins; testes de música com mixer simulado. A reprodução em dispositivo real e a interface com Pygame nativo não foram verificadas neste ambiente.
