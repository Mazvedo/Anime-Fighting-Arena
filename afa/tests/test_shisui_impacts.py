import pygame
import pytest
from effects import Effects
from match import Match
from characters import load_character
from inputs import NEUTRAL
from renders import orochimaru_render,shisui_render
class Stage:width=1280
@pytest.mark.parametrize('cid,slot',[('orochimaru','lp'),('orochimaru','sp'),('shisui','lp'),('shisui','sp'),('shisui','sk_ult')])
def test_impact_on_contact(cid,slot):
    m=Match(load_character(cid),load_character('goku'),Stage());m._begin_fight();a,b=m.fighters
    a.x,b.x=600,640;a.facing,b.facing=1,-1;a.energy=100;b.health=100000
    a._start_move(a.data.moves[slot],m,False,b)
    for i in range(650):
        m.step(NEUTRAL,NEUTRAL)
        if a.move is None and not m.projectiles:break
    hits=[ev for ev in m.events if ev['type']==cid+'_hit']
    assert len(hits)==a.stats['hits']>0
    fx=Effects();fx.handle(hits[0],None)
    h=getattr(fx,cid+'_hits')[0];x,y,age,life,heavy,direction,style,final=h
    surf=pygame.Surface((640,360),pygame.SRCALPHA)
    renderer=shisui_render if cid=='shisui' else orochimaru_render
    renderer.impact(surf,x-320,y,age,life,heavy,direction,style,final)
    assert surf.get_bounding_rect().w>0
    fx.update(.5);assert not getattr(fx,cid+'_hits')
