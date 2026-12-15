import unittest
from stand_motion import travel, position, is_stand
from characters import load_character

class StandMotionTests(unittest.TestCase):
    def test_phases(self):
        vals=[travel(i/300) for i in range(301)]
        self.assertEqual(vals[0],0)
        self.assertEqual(vals[-1],0)
        self.assertTrue(all(v == 1 for v in vals[100:200]))
        self.assertTrue(all(a<=b for a,b in zip(vals[:100],vals[1:101])))
        self.assertTrue(all(a>=b for a,b in zip(vals[200:],vals[201:])))
        self.assertLess(max(abs(a-b) for a,b in zip(vals,vals[1:])),.02)
    def test_roster_and_positions(self):
        for cid in ('jotaro','dio','josuke','giorno','jolyne','polnareff','pucci','pucci_lua_nova'):
            with self.subTest(cid=cid):
                self.assertTrue(is_stand(load_character(cid).rig))
                xs=[position({'stand_u':u},-34,34)[0] for u in (0,1/6,1/3,.5,2/3,5/6,1)]
                self.assertAlmostEqual(xs[0],-34);self.assertAlmostEqual(xs[1],0);self.assertAlmostEqual(xs[2],34);self.assertAlmostEqual(xs[-1],-34)
    def test_live_phase_keys(self):
        for key in ('j_u','g_u','jo_u','stand_u'):
            self.assertEqual(position({key: .5},-34,34)[0],34)
            self.assertEqual(position({key: 1.},-34,34)[0],-34)
