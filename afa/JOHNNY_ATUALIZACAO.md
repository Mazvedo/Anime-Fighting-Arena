# Johnny Joestar / Tusk Act 4

Adicionado ao elenco como usuário de Stand procedural.

## Inclui
- Sprite procedural do Johnny sentado (não fica em pé visualmente).
- Hitbox mantida no padrão de personagem em pé, como pedido.
- Tusk Act 4 sempre visível ao lado do usuário.
- Transição do Stand passando pela frente para atacar, seguindo o novo padrão dos usuários de Stand.
- Moveset próprio inspirado em Nail Shot, Spin e Tusk Rush.
- VFX dourados/azuis/rosas para rotação e rajadas.

## Arquivos principais
- `characters/johnny.py`
- `renders/johnny_render.py`
- Integrações no roster, cenas, combos, stances e stand motion.

## V3 — deslocamento
- Caminhada rastejando: 24 quadros cíclicos, fase de movimento vinculada à distância percorrida.
- Recuo usa a fase invertida; Tusk acompanha o usuário.
- Hitbox, velocidade, golpes e atributos não foram alterados.
