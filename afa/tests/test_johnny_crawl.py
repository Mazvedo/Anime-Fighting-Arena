import unittest
from characters.johnny import crawl_poses, crawl_hand

class JohnnyCrawlTests(unittest.TestCase):
    def test_loop(self):
        poses=crawl_poses()
        self.assertEqual(len(poses),24)
        self.assertTrue(all(p['jn_crawl'] for p in poses))
        self.assertEqual(crawl_hand(0,1),crawl_hand(1,1))
        self.assertEqual(crawl_hand(0,-1),crawl_hand(1,-1))
    def test_alternating_support(self):
        for i in range(240):
            hands=[crawl_hand(i/240,side) for side in (-1,1)]
            self.assertTrue(any(y==-3 for x,y in hands))
            self.assertTrue(all(y<=-3 for x,y in hands))
        self.assertLess(crawl_hand(.5,1)[0],crawl_hand(0,1)[0])
        self.assertGreater(crawl_hand(.5,-1)[0],crawl_hand(0,-1)[0])
