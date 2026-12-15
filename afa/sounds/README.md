# Efeitos sonoros — Anime Fighting Arena

45 arquivos WAV originais sintetizados, mono PCM 16-bit, 44.100 Hz. Não há vozes, músicas nem áudio extraído dos animes.

O módulo `sound_engine.py` usa o mixer do Pygame e reage aos eventos de combate e de menu. A classificação dos golpes é feita por famílias sonoras, com base no nome e nos atributos dos projéteis. Impactos têm três variações por intensidade. O carregamento de Ki usa um canal separado por lutador, encerrado ao interromper a carga, pausar ou trocar de cena.

O volume é ajustável em Configurações > Volume (0–100%). Se o dispositivo de áudio não estiver disponível, o jogo continua funcionando sem sons. Nenhuma biblioteca nova é necessária para executar o jogo.
