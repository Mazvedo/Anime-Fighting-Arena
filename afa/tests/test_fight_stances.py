"""Validação dos perfis de espera; não requer pygame para rodar."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from characters import playable_ids, load_character
from fight_stances import STANCES, idle_frames


def test_roster_coverage():
    ids = playable_ids()
    assert set(ids) == set(STANCES)
    signatures = {tuple(p[k] for k in ('lean', 'arm_f', 'arm_b', 'leg_f', 'leg_b')) for p in STANCES.values()}
    assert len(signatures) == len(ids)
    for char_id in ids:
        assert load_character(char_id).id == char_id
        frames = list(idle_frames(char_id))
        assert len(frames) == 12
        assert len({f['lean'] for f in frames}) > 4
        assert all(f['leg_f'] == frames[0]['leg_f'] and f['leg_b'] == frames[0]['leg_b'] for f in frames)


def test_alternate_stances():
    for char_id, variant in [('deku', 'shoot'), ('ichigo', 'vasto')]:
        assert list(idle_frames(char_id, variant=variant)) != list(idle_frames(char_id))


if __name__ == '__main__':
    test_roster_coverage()
    test_alternate_stances()
    print('Guardas de espera: OK.')
