import unittest
from characters import load_character, playable_ids
from characters.roster import ROSTER
from inputs import Controls, NEUTRAL
from match import Match
from player import S_ATTACK
from ki import color, NARUTO_CHAKRA
from settings import MAX_ENERGY

class Stage: width=1280

class TaijutsuChakra(unittest.TestCase):
    def setup_match(self, cid):
        m=Match(load_character(cid),load_character('tanjiro'),Stage(),'versus',99,2)
        m._begin_fight()
        return m, m.fighters[0]

    def test_all_slots(self):
        for cid in ('rock_lee','might_guy'):
            m,a=self.setup_match(cid)
            self.assertEqual(a.energy,MAX_ENERGY)
            for slot,mv in a.data.moves.items():
                parts=slot.split('_')
                expected=(75 if any(p in parts for p in ('sp','sk','hv','il')) else 50) if 'ult' in parts else 0
                self.assertEqual(mv.cost,expected,(cid,slot))

    def test_free_specials_and_paid_gates(self):
        for cid in ('rock_lee','might_guy'):
            for buttons,energy,cost,success in [(('sp',),0,0,True),(('sk',),0,0,True),(('ult',),100,50,True),(('ult',),49,50,False),(('sp','ult'),100,75,True),(('sk','ult'),74,75,False)]:
                m,a=self.setup_match(cid); a.energy=energy
                m.step(Controls(pressed=buttons),NEUTRAL)
                self.assertEqual(a.state==S_ATTACK,success,(cid,buttons))
                self.assertAlmostEqual(a.energy,energy-cost if success else energy+1.25/60)

    def test_naruto_blue(self):
        for cid in playable_ids():
            d=load_character(cid)
            if d.anime.casefold().startswith('naruto'):
                self.assertEqual(color(d),NARUTO_CHAKRA,cid)

if __name__=='__main__': unittest.main()
