"""Use only volatile storage. Never connect to Atlas from this suite."""
from unittest import TestCase
from unittest.mock import patch
from fastapi.testclient import TestClient
import pymupdf
import server

class Integration(TestCase):
    def setUp(self):
        p = patch.object(server,'store',server.Store(''))
        p.start()
        self.addCleanup(p.stop)
        self.client=TestClient(server.app,base_url='http://127.0.0.1:8501')
        self.addCleanup(self.client.close)
        self.profile=dict(server.blank(),skills=['Python'],target='Data Analyst')

    def save(self,p,status=200):
        result=self.client.post('/api/save',json=p)
        self.assertEqual(result.status_code,status,result.text[:160])
        return result.json()

    def test_round_trip(self):
        state=self.save(dict(self.profile,skills=['Python','Python']))
        self.assertEqual(len(state['ranks']),10)
        self.assertEqual(state['profile']['skills'],['Python'])
        self.assertEqual(self.client.get('/api/state').json(),state)
        self.save(self.profile,409)
        self.assertEqual(self.client.post('/api/reset',json={'revision':0}).status_code,409)
        clean=self.client.post('/api/reset',json={'revision':1}).json()
        self.assertEqual(clean['profile'],dict(server.blank(),revision=2))
        self.assertEqual(clean['ranks'],[])

    def test_validation(self):
        self.save(server.blank(),422)
        self.save(dict(self.profile,skills=[{'$ne':1}]),422)
        self.save(dict(self.profile,extra='unknown'),422)
        self.save(dict(self.profile,target='invalid'),422)
        self.save(dict(self.profile,projects='a'*501),422)
        self.save(dict(self.profile,projects='a'*500))

    def test_report(self):
        self.save(dict(self.profile,experience='SensitiveContact'))
        self.assertEqual(self.client.get('/api/report?revision=0').status_code,409)
        r=self.client.get('/api/report?revision=1')
        with pymupdf.open(stream=r.content,filetype='pdf') as pdf:
            text=''.join(page.get_text() for page in pdf)
        self.assertIn('Data Analyst',text)
        self.assertNotIn('SensitiveContact',text)
        self.assertEqual(r.headers['cache-control'],'no-store')

    def test_progress(self):
        state=self.save(self.profile)
        skill=state['ranks'][0]['plan'][0]
        p=dict(state['profile'],done=[skill])
        done=self.save(p)
        self.assertEqual(done,self.save(done['profile']))
        self.assertEqual(self.save(dict(done['profile'],done=[]))['ranks'],state['ranks'])

    def test_blocked(self):
        state=self.save(self.profile)
        skill=next(s for r in state['ranks'] for s in r['plan']
                   if set(state['catalog']['skills'][s]['requires'])-{'Python'})
        self.save(dict(state['profile'],done=[skill]),422)

    def test_guard(self):
        self.assertEqual(self.client.post('/api/save',json=self.profile,headers={'origin':'https://example.org'}).status_code,403)
        self.assertEqual(self.client.post('/api/import',files={'file':('test.pdf',b'broken')}).status_code,422)
        self.assertEqual(self.client.post('/api/import',files={'file':('test.exe',b'broken')}).status_code,422)
        self.assertEqual(self.client.get('/api/state',headers={'host':'example.org'}).status_code,400)
