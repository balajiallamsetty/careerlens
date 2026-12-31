import random,unittest
from engine import assess,SKILLS
class Catalogue(unittest.TestCase):
    def test_sequences(self):
        rng=random.Random(42)
        for i in range(100):
            known=set(rng.sample(list(SKILLS),i%50))
            ranks=assess(dict(skills=list(known)))
            self.assertEqual(len(ranks),10)
            for r in ranks:
                self.assertEqual(r['compatibility'],r['readiness']) if not r['earned'] else self.assertAlmostEqual(r['compatibility'],r['readiness'])
                gaps=set(r['weights'])-known
                self.assertEqual(gaps,set(sum(r['gaps'].values(),[])))
                self.assertTrue(gaps<=set(r['plan']))
                done=set(known)
                for step in r['plan']:
                    self.assertNotIn(step,done)
                    self.assertTrue(set(SKILLS[step]['requires'])<=done)
                    done.add(step)
    def test_edges(self):
        self.assertTrue(all(x['readiness']==0 for x in assess({})))
        self.assertTrue(all(x['readiness']==100 and not x['plan'] for x in assess({'skills':list(SKILLS)})))
    def test_alignment(self):
        for x in assess(dict(skills=['Python'],subjects=['Design'],interests=['Web development'])):
            self.assertAlmostEqual(x['compatibility'],.75*x['readiness']+.15*x['interest']+.10*x['education'])
