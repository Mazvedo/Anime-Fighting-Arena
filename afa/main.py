"""Ponto de entrada do Anime Fighting Arena."""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from game import Game

if __name__ == "__main__":
    # Save errors on disk for Windows users launching by double-click.
    import logging
    logging.basicConfig(filename=os.path.join(_HERE, 'erro_jogo.log'),
                        level=logging.WARNING, encoding='utf-8',
                        format='%(asctime)s %(levelname)s %(message)s')
    game = None
    try:
        game = Game()
        game.run()
    except Exception:
        match = getattr(getattr(game, 'scene', None), 'match', None)
        if match is not None:
            logging.error('Luta: tick=%s, fase=%s, lutadores=%s', match.tick, match.phase,
                          [(f.data.id, f.state, getattr(f.move, 'slot', None), f.move_f) for f in match.fighters])
        logging.exception('Erro fatal no jogo')
        raise
