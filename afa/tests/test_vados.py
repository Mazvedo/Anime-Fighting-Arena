"""Vados shares the complete Whis gameplay configuration and dodge threshold."""
from characters import load_character, playable_ids
from characters.god_duo import DODGE
from combat import _mui_try_auto_dodge
from match import Match
from settings import GROUND_Y
from unittest.mock import patch
from tests.test_god_duo import Stage, simulate

def test_vados():
    w, v = load_character('whis'), load_character('vados')
    assert 'vados' in playable_ids()
    assert w.moves == v.moves and w.poses == v.poses
    assert w.max_health == v.max_health
    assert DODGE['vados'] == DODGE['whis'] == .95
    for r, expected in ((.949, True), (.951, False)):
        m=Match(load_character('goku'),v,Stage());m._begin_fight();a,b=m.fighters
        with patch('combat.random.random',return_value=r):
            assert _mui_try_auto_dodge(m,b,a,(b.x,GROUND_Y-40),1)==expected
    for direction in (-1,1):
        for slot in ('hv','f_ult','sp','ult','cr_ult','sk_ult','sp_ult','air_sp_ult'):
            assert simulate('vados',slot,direction)==simulate('whis',slot,direction)>0

def test_deidara_head():
    d=load_character('deidara');i=load_character('itachi')
    assert d.rig['deidara_attire'] and d.rig['hair_style']=='deidara'
    assert i.rig['hair_style']=='itachi'
    assert d.rig['itachi_attire']
