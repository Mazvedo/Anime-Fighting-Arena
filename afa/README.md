# ANIME FIGHTING ARENA — Etapa 1

Jogo de luta 2D em Python + Pygame (crossover de animes). Esta entrega é a **Etapa 1**:
estrutura, física, câmera, sistema de combate completo e interface básica.

## Rodar
    pip install -r requirements.txt
    python main.py
Testes da simulação (sem janela): `python tests/test_logic.py`

## Controles
| | P1 | P2 |
|---|---|---|
| Mover / pular / agachar | A D / W / S | setas |
| Ataques leves — combo de 4 toques (lp) | J | Numpad 1 ou `,` |
| Ataques pesados — combo de 3 toques (lk) | K | Numpad 2 ou `.` |
| Ataque forte (hv) | U | Numpad 4 ou `/` |
| Especial (sp) | I | Numpad 5 ou `;` |
| Habilidade (sk) | O | Numpad 6 ou `'` |
| Supremo (ult) | L | Numpad 3 ou Shift direito |

Extras: **J+K** = arremesso (defensor escapa apertando J+K logo após ser agarrado) ·
toque duplo para frente = dash · toque duplo para trás = esquiva (invulnerável nos primeiros frames) ·
segurar "para trás" = bloqueio (agachado bloqueia golpes baixos, em pé bloqueia golpes altos/overhead) ·
Esc = pausa · F1 = hitboxes · F11 = tela cheia.
J/J/J/J e K/K/K encadeiam ataques diferentes no chão sem direção; J pode transicionar para K antes do último golpe. Cada toque executa apenas uma etapa. Os golpes finais têm recuperação própria. Segurar a tecla não encadeia automaticamente.

Golpes têm variações: agachado (`cr_`), no ar (`air_`), para frente + botão (`f_`).

## O que já funciona (Etapa 1)
Simulação em passo fixo de 60 Hz com acumulador de delta time · hitbox/hurtbox/pushbox por golpe ·
golpe de um hit único não repete, multi-hit com intervalo · combos por cancelamento (corrente) com
redução de dano · stun, knockback, lançamento, knockdown e levantar com invulnerabilidade ·
limite de golpes no ar · bloqueio com dano de raspão · arremesso e escape · projéteis com choque
entre si · teletransporte e frames de invulnerabilidade · barras de vida e energia · rounds
(melhor de 3 por padrão), cronômetro, KO, empate por tempo · câmera que segue os dois lutadores ·
versus local · treinamento (boneco configurável, vida/energia ajustáveis) · menus, seleção de
personagem e arena, configurações salvas, tela de resultado.

Personagens jogáveis agora: **Goku** e **Vegeta** (usados como referência do motor). Os outros
10 aparecem na seleção como "em breve". Arenas: só a Terra Rochosa está pronta.

## Estrutura
    main.py game.py scenes.py menus.py     loop, cenas, menus
    player.py combat.py match.py attacks.py  lógica pura (sem pygame)
    sprites.py animation.py effects.py hud.py stages.py ui.py controls.py ai.py
    characters/  base.py (CharacterData + golpes padrão), roster.py, goku.py, vegeta.py
    assets/      spritesheets externos opcionais (ver assets/README.md)
    tests/       testes da simulação

### Adicionar um personagem
1. `characters/<id>.py` com `build()` devolvendo `CharacterData` (golpes por slot, `rig`, poses opcionais).
2. A linha dele já existe em `characters/roster.py` para os 12 iniciais.
Nenhum sistema central muda.

## Limitações conhecidas (honestas)
- Sprites são pixel art **gerada por código** (rig 2D com poses). Servem de base funcional, mas
  não têm o acabamento de jogos profissionais; a Etapa 2 refina por personagem, e qualquer animação
  pode ser trocada por spritesheet desenhado à mão.
- Sem áudio ainda (Etapa 3). Sem CPU ainda (Etapa 4). Suporte USB disponível (ver seção abaixo).
- Goku/Vegeta têm golpes de referência; os conjuntos fiéis e completos vêm na Etapa 2.

### Minato Namikaze
- I: Kunai Hiraishin; O: Hiraishin; L: Rasengan.
- D+I: Rasengan em avanço; D+O: corte instantâneo; D+L: sequência de quatro teletransportes.
- S+I: kunai baixa; S+O: selo; S+L: grande selo.
- No ar: kunai, Hiraishin e Rasengan. I+L/O+L: especiais com manto de chakra vermelho.
- Sprite articulado original, marcas visuais, anéis dourados e orbes de chakra animados.


## Controle USB (Xbox / PlayStation / genérico)
Conecte o controle antes ou durante o jogo. Use **Configurações > Controles USB**
para verificar se foi detectado, escolher P1/P2, trocar os botões e ligar/desligar a vibração.
O primeiro controle assume P1 por padrão; o segundo assume P2. Para jogar teclado P1
contra controle P2, escolha primeiro controle P2. Para jogar contra CPU ou no treinamento,
use primeiro controle P1. O teclado continua funcionando.

| Ação | Xbox | PlayStation |
|---|---|---|
| Mover / pular / agachar | Analógico esquerdo ou direcional | Analógico esquerdo ou direcional |
| J | X | Quadrado |
| K | A | Cruz |
| U | Y | Triângulo |
| I | B | Círculo |
| O | RB | R1 |
| L | RT | R2 |
| Defesa | LB | L1 |
| Dash | LT | L2 |
| Pausa | Start | Options |

Segure a direção e pressione o botão para usar as variações; combinações simultâneas
continuam funcionando (por exemplo, B+RT = I+L). LT sem direção faz dash para frente;
LT segurando para trás faz esquiva. Nos menus, A/X confirma, B volta e Start confirma.
Em controles PlayStation, Cruz/Quadrado confirmam e Círculo volta.
O mapeamento SDL é preferido; controles genéricos não reconhecidos usam um layout
DirectInput aproximado, e podem exigir ajuste dos botões. Vibração depende do driver.

### Ki em quatro barras
- P1: segure Espaço (ou J+U); P2: Ctrl direito (ou os botões equivalentes a J+U). Controle USB: X+Y (Xbox) / Quadrado+Triângulo (PlayStation).
- Começa com 1 barra na primeira rodada; carga manual de 1 barra a cada 2 s, máximo 4. Regeneração passiva de 1 barra a cada 20 s quando livre, sem acumular com a carga manual. Ganho por impacto limitado a 1,50 de Ki ao atacar e 1,00 ao receber dano (barra = 25), com intervalo compartilhado de 15 ticks por lutador. Bloqueio rende ainda menos; técnicas de concentração usam a mesma taxa de carga manual.
- I/O: 1 barra. L: 2. I+L/O+L/U+L: 3. Normais gratuitos. Inclui variações direcionais e aéreas.
- Carregar exige estar livre no chão; não é invencível. Soltar, defender, saltar ou sofrer um golpe interrompe.
- Treino com energia infinita continua disponível.

### Vida em duas camadas

- Cada lutador tem duas barras de mesmo valor: verde e laranja, cada uma com a vida original do personagem.
- A laranja fica atrás da verde e aparece conforme a primeira se esgota. Somente a última barra fica vermelha, a partir de 30% da reserva.
- O Ki continua abaixo da vida. O nocaute ocorre ao esgotar ambas as barras (salvo regras especiais já existentes).

CPU: guarda sustentada com tempo de reação por dificuldade, recuo e carga de Ki em janelas seguras, interrompida por ameaça. Ao perceber o oponente carregando, prioriza aproximação ou um ataque ao alcance; projéteis perigosos ainda exigem defesa.


## Organização dos arquivos

- `main.py`: ponto de entrada (execute normalmente com `python main.py`).
- `renders/`: renderizadores de personagens, efeitos específicos e auxiliares gráficos.
- `characters/`: dados e movesets dos personagens.
- `assets/`: imagens e recursos.
- `tests/`: testes automatizados.

Os imports dos renderizadores usam o pacote `renders`. Os recursos continuam em `assets/`, na raiz do jogo.
