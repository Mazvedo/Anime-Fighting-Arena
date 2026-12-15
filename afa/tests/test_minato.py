"""Testa o kit do Minato no motor sem dependência de Pygame."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from characters import load_character,playable_ids
from match import Match
from inputs import NEUTRAL
class Stage: width=1280

def test_minato():
    assert 'minato' in playable_ids()
    data = load_character('minato')
    for slot in ('sp_ult','il_ult','sk_ult','air_sp_ult','air_il_ult','air_sk_ult'):
        temp = data.moves[slot].temp_rig
        assert temp.get('minato_sprite') and temp.get('minato_chakra') and temp.get('minato_kurama'), slot
        for key in ('char_id','enhanced_sprite_pack','minato_sprite','canvas_w'):
            assert temp.get(key) == data.rig.get(key), (slot, key)
    assert not data.rig.get('minato_chakra')
    for slot,expected in [('sp',0),('sk',1),('f_sp',1),('ult',1),('f_ult',4),('cr_ult',1),('air_sk',1),('air_ult',1),('sp_ult',1),('sk_ult',4),('air_sp_ult',1),('air_sk_ult',4)]:
        for d in (-1,1):
            m=Match(load_character('minato'),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
            a.x=640-95*d;b.x=640+95*d;a.facing=d;b.facing=-d;a.energy=100;b.health=100000
            if slot.startswith('air_'):a.alt=b.alt=100
            a._start_move(a.data.moves[slot],m,False,b);tele=0
            for _ in range(240):
                m.events.clear();m.step(NEUTRAL,NEUTRAL)
                tele+=sum(e['type']=='teleport' and e.get('minato') for e in m.events)
                if a.move is None and not m.projectiles:break
            assert tele==expected,(slot,d,tele,expected)
            assert a.stats['hits']>=1,(slot,d,a.stats)
if __name__=='__main__':test_minato();print('Minato: 24 sequencias OK')
