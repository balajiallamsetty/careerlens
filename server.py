"""Loopback-only API for a single learner. One atomic document per revision."""
import os
from pathlib import Path
from threading import RLock
from copy import deepcopy
from dotenv import load_dotenv
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from engine import catalog, assess
from assessment_pdf import build_pdf

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
app = FastAPI(openapi_url=None)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[
        "localhost",
        "127.0.0.1",
        "careerlens-3g8s.onrender.com",
        "https://careerlens-sable.vercel.app/"
    ]
)
if os.getenv("SERVE_FRONTEND", "true").lower() == "true":
    app.mount('/static', StaticFiles(directory=ROOT/'static'))
CAP = 5 * 1024 * 1024

def blank():
    return dict(revision=0, skills=[], done=[], subjects=[], interests=[], target='',
                education='', certifications='', projects='', experience='', mode='Manual')

class Problem(Exception):
    def __init__(self, message, status=422):
        self.message, self.status = message, status

def check(ok, message, status=422):
    if not ok:
        raise Problem(message, status)

class Store:
    def __init__(self, uri):
        self.uri = uri
        self.lock = RLock()
        self.temp = blank()
        self.collection = None
        self.label = 'MongoDB Atlas' if uri else 'Temporary memory'

    def connect(self):
        if self.collection is None:
            client = MongoClient(self.uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000,
                                 socketTimeoutMS=8000, tls=True)
            coll = client[os.getenv('MONGODB_DB_NAME') or 'career_lens']['profiles']
            coll.update_one({'_id':'local'}, {'$setOnInsert':blank()}, upsert=True)
            # MongoDB automatically creates a unique _id index on collection creation.
            self.collection = coll
        return self.collection

    def load(self):
        with self.lock:
            if not self.uri:
                return deepcopy(self.temp)
            return self.connect().find_one({'_id':'local'}, {'_id':0})

    def write(self, data, revision):
        new = dict(data, revision=revision + 1)
        with self.lock:
            if self.uri:
                result = self.connect().replace_one({'_id':'local','revision':revision}, new)
                success = result.matched_count
            else:
                success = self.temp['revision'] == revision
                if success:
                    self.temp = deepcopy(new)
            check(success, 'The profile changed. Reload before continuing.', 409)
        return new

store = Store(os.getenv('MONGODB_URI','').strip())

def error(msg, code):
    return JSONResponse({'error':msg},status_code=code)

@app.middleware("http")
async def debug_host_header(request, call_next):
    print(
        "HOST_DEBUG:",
        repr(request.headers.get("host")),
        flush=True
    )
    return await call_next(request)

@app.middleware('http')
async def guard(req: Request, call_next):
    origin = req.headers.get("origin")

    allowed_origins = {
        "https://careerlensv1.vercel.app",
        "https://careerlens-3g8s.onrender.com",
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    }

    if origin and origin not in allowed_origins:
        return error("Request origin is not authorized.", 403)
    if req.method == 'POST':
        length = req.headers.get('content-length','')
        if not length.isdigit() or len(length)>10 or int(length) > (CAP+65536 if req.url.path=='/api/import' else 256000):
            return error('Request too large or missing size.',413)
        if req.url.path != '/api/import' and req.headers.get('content-type','').split(';')[0] != 'application/json':
            return error('Expected JSON.',415)
    try:
        res = await call_next(req)
    except (PyMongoError,ValueError):
        return error('Check your Atlas connection, credentials and network access, then reload.',503)
    except Exception:
        return error('Operation failed. Reload the current profile and retry.',500)
    res.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
        'Referrer-Policy':'no-referrer','X-Frame-Options':'DENY',
        'Content-Security-Policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"})
    return res

@app.exception_handler(Problem)
async def problem(req, exc):
    return error(exc.message,exc.status)

@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return error('Check your input and try again.',422)

def active(p):
    return bool(p['skills'] or p['done'] or p['interests'] or p['subjects'])

def snapshot(p):
    return dict(profile=p, ranks=assess(p) if active(p) else [], catalog=catalog(), storage=store.label)

@app.get("/")
def root():
    if os.getenv("SERVE_FRONTEND", "true").lower() == "true":
        return FileResponse(ROOT / "static/index.html")

    return {
        "service": "CareerLens API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "CareerLens API"
    }


@app.get('/api/state')
def state():
    return snapshot(store.load())

def verify(p, old):
    check(set(p)==set(blank()),'Incomplete profile. Reload and try again.')
    check(type(p['revision'])==int and p['revision']==old['revision'],'Profile changed. Reload and try again.',409)
    c = catalog()
    for key in ('skills','done','subjects','interests'):
        values = p[key]
        choices = c['skills' if key=='done' else key]
        check(isinstance(values,list) and all(type(v)==str and v in choices for v in values),f'Invalid {key}.')
        p[key] = list(dict.fromkeys(values))
    for key in ('education','experience','certifications','projects','mode','target'):
        check(type(p[key])==str and len(p[key].strip()) <= (100 if key in ('target','mode') else 500),
              f'Check {key} length. Profile sections allow 500 characters each.')
        p[key] = p[key].strip()
    check(p['target'] in ['',*c['roles']], 'Unknown career.')
    check(active(p),'Confirm a skill, interest or subject to continue.')
    added = set(p['done']) - set(old['done'])
    check(len(set(p['done']) ^ set(old['done']))<=1,'Update one milestone at a time.')
    if added:
        skill = next(iter(added))
        check(active(old) and any(skill in row['plan'] for row in assess(old)), 'Choose a pending milestone.')
        check(set(c['skills'][skill]['requires']) <= set(old['skills']+old['done']), 'Complete prerequisites first.')
    known = set(p['skills']+p['done'])
    blocked = [s for s in p['done'] if not set(c['skills'][s]['requires']) <= known]
    check(not blocked, 'Keep prerequisites or undo first: '+', '.join(blocked))
    return p

@app.post('/api/save')
def save(p:dict):
    old = store.load()
    p = verify(p,old)
    return snapshot(p if p==old else store.write(p,old['revision']))

@app.post('/api/reset')
def reset(data:dict):
    check(set(data)=={'revision'} and type(data['revision'])==int,'Revision required.')
    return snapshot(store.write(blank(),data['revision']))

@app.post('/api/import')
def parse(file:UploadFile=File(...)):
    import evidence
    suffix = Path(file.filename or '').suffix.lower()
    blob = file.file.read(CAP+1)
    check(0<len(blob)<=CAP and suffix in ('.pdf','.docx'),'Choose a nonempty PDF or DOCX up to 5 MiB.')
    try:
        draft = evidence.extract(blob,suffix)
    except Exception:
        raise Problem('Could not read the document. Choose an unlocked text PDF or DOCX, or enter details manually.')
    return {**draft,**evidence.suggest(draft['text'])}

@app.post('/api/suggest')
def suggest(data:dict):
    import evidence
    text = data.get('text')
    check(isinstance(text,str) and text.strip() and len(text)<=30000,'Enter 1–30,000 characters.')
    return evidence.suggest(text)

@app.get('/api/report')
def report(revision:int):
    p = store.load()
    check(revision==p['revision'],'Reload before downloading the updated report.',409)
    check(active(p),'Save a profile first.')
    return Response(build_pdf(p,assess(p),catalog()['skills']),media_type='application/pdf',
        headers={'Content-Disposition':'attachment; filename="CareerLens_Assessment.pdf"'})

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=int(os.getenv('PORT') or '8501'),access_log=False,proxy_headers=False)
