"""Headless tests for the two new fighters."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character,playable_ids
from characters.god_duo import DODGE
from match import Match
from inputs import NEUTRAL
from unittest.mock import patch
from combat import _mui_try_auto_dodge
from settings import GROUND_Y
class Stage: width=1280

def simulate(cid,slot,direction):
    m=Match(load_character(cid),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
    a.x=600;b.x=600+40*direction;a.facing=direction;b.facing=-direction;a.energy=100;b.health=100000
    if slot.startswith('air_'):a.alt=b.alt=100
    a._start_move(a.data.moves[slot],m,False,b)
    for i in range(2400):
        m.step(NEUTRAL,NEUTRAL)
        if a.move is None and not m.projectiles:break
    return a.stats['hits']

def test_duo():
    assert set(('bills','whis'))<=set(playable_ids())
    for cid in ('bills','whis','mui_goku'):
        data=load_character(cid)
        for r,expect in ((DODGE[cid]-.001,True),(DODGE[cid]+.001,False)):
            m=Match(load_character('goku'),data,Stage());m._begin_fight();a,b=m.fighters
            with patch('combat.random.random',return_value=r):assert _mui_try_auto_dodge(m,b,a,(b.x,GROUND_Y-40),1)==expect
    for cid in ('bills','whis'):
        data=load_character(cid);assert set(data.moves)==set(data.poses)
        for direction in (-1,1):
            for slot in ('hv','f_ult','sp','ult','cr_ult','sk_ult','sp_ult','air_sp_ult'):
                hits=simulate(cid,slot,direction);assert hits>0,(cid,slot,direction)
                if slot=='sp_ult':print(cid,direction,slot,hits)
            if cid=='whis':assert simulate(cid,'f_ult',direction)==250
            if cid=='bills':assert simulate(cid,'f_ult',direction)==30
if __name__=='__main__':test_duo();print('Dodge thresholds and attacks: OK')
