# Substituir sprites por spritesheets

Crie `assets/characters/<id>/animations.json` + a imagem do sheet. Qualquer animação listada
substitui a gerada por código; as demais continuam procedurais.

    {
      "sheet": "spritesheet.png",
      "animations": {
        "idle":  {"fps": 8, "mode": "loop", "origin": [56, 100], "frames": [[0,0,112,108],[112,0,112,108]]},
        "lp":    {"mode": "progress", "frames": [[0,108,112,108], ...]}
      }
    }

- `origin`: pixel do quadro onde ficam os pés do personagem (padrão 56,100).
- Modos: `loop` (por tempo, usa fps), `cycle` (ciclo de caminhada), `progress` (golpes e levantar:
  o quadro segue o progresso startup→ativo→recovery), `hold`.
- Nomes: idle, walk_f, walk_b, crouch, jump_up, jump_down, block_stand, block_crouch, hit_stand,
  hit_crouch, airhit, knockdown, getup, win, dash, backdash e o slot de cada golpe (lp, lk, hv,
  cr_lp, air_lk, sp, sk, ult, throw...). Sprites são desenhados virados para a direita.
