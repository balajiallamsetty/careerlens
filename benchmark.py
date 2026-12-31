"""Local two-page synthetic profile, in-memory service timings only."""
from time import perf_counter
from statistics import median
from fastapi.testclient import TestClient
import server,pymupdf
from unittest.mock import patch
def measure():
    pdf=pymupdf.open()
    for _ in range(2):
        pdf.new_page().insert_text((50,60),'Skills: Python, SQL, Git\nProjects: Built a reporting dashboard\nEducation: Computer Science')
    items={'file':('example.pdf',pdf.tobytes())}
    with patch.object(server,'store',server.Store('')),TestClient(server.app,base_url='http://127.0.0.1:8501') as client:
        p=dict(server.blank(),skills=['Python'])
        for path in ['import','save']:
            times=[]
            for i in range(31):
                p['projects']=str(i)
                start=perf_counter()
                res=client.post('/api/'+path,**({'files':items} if path=='import' else {'json':p}))
                times.append(perf_counter()-start)
                res.raise_for_status()
                if path=='import':
                    assert 'Python' in res.json()['exact'] and 'MiniLM' in res.json()['mode']
                else:
                    p=res.json()['profile']
            print(path,'seconds first / warm median / warm p95',*(round(t,4) for t in [times[0],median(times[1:]),sorted(times[1:])[28]]))
if __name__=='__main__':
    measure()
