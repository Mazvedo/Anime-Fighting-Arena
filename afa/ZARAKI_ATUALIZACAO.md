# Kenpachi Zaraki

Novo personagem selecionável. Base: Aberturas sem títulos. Referência visual: vídeo Mugen char Zaraki Kenpachi, Stardust Style e duas imagens fornecidas. Arte procedural original em perfil, sem imagens geradas por IA nem sprites extraídos do vídeo.

Intro: Yachiru salta ao lado de Zaraki, que abre a mão livre, movimenta a espada e retorna à postura inicial. Yachiru é apenas uma participação visual. Duração 2,8 s, sem título personalizado.

Golpes: cortes em meia-lua dourada, ondas de reiatsu, investida de seis acertos, sequência de dez acertos e erupção de onze acertos. O sistema de KI e controles existentes foi preservado. As formas aéreas e agachadas são adaptações para os comandos do jogo. O vídeo serviu de referência, não de reprodução quadro a quadro.

Exportação: `python exportar_zaraki.py zaraki_pngs` (Pygame instalado). As duas spritesheets de ataques possuem 22 linhas cada e nove quadros por golpe; o mapa indica nomes e âncoras. As aliases compartilham animações. Teste de lógica: 21 golpes terrestres em alvo próximo, todos atingiram a contagem prevista; 65 clipes carregados; testes de intro aprovados. Prévia e PNGs renderizados por camada compatível com Pygame, sem teste da janela nativa neste ambiente.
