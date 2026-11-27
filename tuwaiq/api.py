from typing import Literal
import csv, io, json, re, zipfile, tempfile, os
from collections import Counter
from threading import BoundedSemaphore
from datetime import date
import psutil
from . import reporting
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field
from .lab import ROOT, DATA, NAMES, MODELS, experiment, load_dataset, digest
from . import store, lab
AUTHOR='Abdullah Muhammad Mushtaq'
app=FastAPI(title='TUWAIQ Shield',description=f'Built by {AUTHOR}.',version='2.0.0',docs_url=None,redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1','localhost'])
app.mount('/assets',StaticFiles(directory=ROOT/'web'),name='assets')
@app.middleware('http')
async def local_safety(request:Request, call_next):
    # Local-only UI; reject foreign browser origins on state-changing endpoints.
    origin=request.headers.get('origin')
    if request.method=='POST' and origin and origin not in ('http://127.0.0.1:8000','http://localhost:8000'):
        return Response('Foreign origin blocked',status_code=403)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Project-Creator']=AUTHOR
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Content-Security-Policy']="default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
    return response
class Run(BaseModel):
    dataset:Literal['toy','simulated','uci']='toy'
    rate:Literal[10,20,30,40,50]=50
    seed:int=Field(default=42,ge=0,le=9999)
    message:str=Field(default='',max_length=1000)
    model:Literal['logistic','bayes','forest']='logistic'

worker=BoundedSemaphore(1)
@app.get('/')
def home(): return FileResponse(ROOT/'web'/'index.html')
@app.get('/api/health')
def health(): return {'status':'ok','version':'2.0.0','creator':AUTHOR,'datasets':[{'id':k,'name':v,'available':k!='uci' or (lab.DATA/'SMSSpamCollection').is_file()} for k,v in NAMES.items()]}
@app.post('/api/runs')
def run(body:Run):
    if not worker.acquire(blocking=False): raise HTTPException(429,'An experiment is already running.')
    try:
        r=experiment(body.dataset,body.rate,body.seed,body.message,body.model)
        store.save({**r,'preview':{}}); return r
    except ValueError as exc: raise HTTPException(400,str(exc)) from exc
    finally: worker.release()
@app.get('/api/runs')
def runs(limit:int=50):
    if not 1<=limit<=500: raise HTTPException(422,'limit must be 1–500')
    return store.history(limit)
@app.get('/api/runs/{id}')
def detail(id:str):
    r=store.get(id)
    if not r: raise HTTPException(404,'Run not found')
    return r
@app.get('/api/runs/{id}/csv')
def download_csv(id:str):
    r=detail(id); buf=io.StringIO(); writer=csv.writer(buf); writer.writerow(['run_id','dataset','seed','rate','model','accuracy','precision','recall','f1','fnr','fpr','mean_spam_confidence','tn','fp','fn','tp'])
    for name,m in r['metrics'].items(): writer.writerow([id,r['dataset'],r['seed'],r['rate'],name,*[m[k] for k in ('accuracy','precision','recall','f1','fnr','fpr','mean_spam_confidence')],*m['confusion'][0],*m['confusion'][1]])
    return Response(buf.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="tuwaiq-results.csv"'})

@app.get('/api/datasets')
def datasets():
    result=[]
    for k,v in NAMES.items():
        try:
            rows,removed=load_dataset(k); counts=Counter(y for _,y in rows)
            result.append({'id':k,'name':v,'available':True,'rows':len(rows),'ham':counts[0],'spam':counts[1],'removed':removed,'sha256':digest(rows),'synthetic':k!='uci','mean_length':round(sum(len(x) for x,_ in rows)/len(rows),1)})
        except (ValueError,UnicodeError) as e: result.append({'id':k,'name':v,'available':False,'reason':str(e)})
    return result

@app.get('/api/system')
def system():
    import shutil
    disk=shutil.disk_usage(ROOT); mem=psutil.virtual_memory()
    with store.connection() as c: n=c.execute('SELECT count(*) FROM runs').fetchone()[0]
    return {'cpu_percent':psutil.cpu_percent(interval=None),'ram_percent':mem.percent,'disk_free_gib':round(disk.free/1024**3,2),'runs':n,'version':'2.0.0','creator':AUTHOR,'models':MODELS}

class ReportSelection(BaseModel):
    count:int|None=Field(default=1,ge=1,le=500)
    ids:list[str]=Field(default_factory=list,max_length=500)
    dataset:Literal['all','toy','simulated','uci']='all'
    model:Literal['all','logistic','bayes','forest']='all'
    start:date|None=None
    end:date|None=None
    classification:Literal['public','internal','confidential']='internal'

def select_runs(body):
    if body.start and body.end and body.start>body.end: raise HTTPException(422,'Start date must precede end date.')
    rows=store.history(-1)
    if body.ids:
        ids=set(body.ids); rows=[r for r in rows if r['id'] in ids]
        if len(rows)!=len(ids): raise HTTPException(404,'One or more selected runs do not exist.')
    rows=[r for r in rows if (body.dataset=='all' or r['dataset']==body.dataset) and (body.model=='all' or r.get('model','logistic')==body.model) and (not body.start or r['timestamp'][:10]>=body.start.isoformat()) and (not body.end or r['timestamp'][:10]<=body.end.isoformat())]
    if body.count is not None and not body.ids: rows=rows[:body.count]
    if len(rows)>500: raise HTTPException(422,'Choose a smaller report scope (maximum 500 runs per PDF).')
    if not rows: raise HTTPException(404,'No saved experiments match this selection.')
    return rows

@app.post('/api/reports/preview')
def report_preview(body:ReportSelection):
    rows=select_runs(body); return {'count':len(rows),'requested':None if body.ids else body.count,'runs':[{'id':r['id'],'dataset':r['dataset'],'timestamp':r['timestamp'],'model':r.get('model','logistic')} for r in rows]}

@app.post('/api/reports/pdf')
def report_pdf(body:ReportSelection):
    rows=select_runs(body); data,meta=reporting.report(rows,body.classification,None if body.ids else body.count); reporting.archive(data,meta)
    return Response(data,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="{meta["id"]}.pdf"','X-Report-ID':meta['id'],'X-Report-SHA256':meta['sha256']})

@app.get('/api/reports')
def reports():
    return sorted([json.loads(p.read_text(encoding='utf-8')) for p in reporting.ARCHIVE.glob('TS-*.json')],key=lambda x:x['created'],reverse=True)

@app.get('/api/reports/{rid}')
def archived(rid:str):
    if not re.fullmatch(r'TS-[A-F0-9]{12}',rid): raise HTTPException(404,'Report not found.')
    path=reporting.ARCHIVE/(rid+'.pdf')
    if not path.is_file(): raise HTTPException(404,'Report not found.')
    return FileResponse(path,media_type='application/pdf',filename=rid+'.pdf')

@app.get('/api/reports/{rid}/verify')
def verify(rid:str):
    from hashlib import sha256
    if not re.fullmatch(r'TS-[A-F0-9]{12}',rid): raise HTTPException(404,'Report not found.')
    p=reporting.ARCHIVE/(rid+'.pdf'); m=reporting.ARCHIVE/(rid+'.json')
    if not p.is_file() or not m.is_file(): raise HTTPException(404,'Report not found.')
    meta=json.loads(m.read_text(encoding='utf-8')); actual=sha256(p.read_bytes()).hexdigest()
    return {'id':rid,'matches':actual==meta['sha256'],'sha256':actual,'expected':meta['sha256']}

@app.get('/api/runs/{id}/evidence')
def evidence(id:str):
    r=detail(id); buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('experiment.json',json.dumps(r,indent=2));z.writestr('execution.log','\n'.join(r['log']));z.writestr('metrics.csv',download_csv(id).body);z.writestr('README.txt','Built by Abdullah Muhammad Mushtaq. Preserve this attribution when copying or adapting project materials. Local controlled experiment. The synthetic corpus is not production evidence. See experiment.json for environment and limitations.')
    return Response(buf.getvalue(),media_type='application/zip',headers={'Content-Disposition':f'attachment; filename="evidence-{id[:8]}.zip"'})

@app.post('/api/datasets/import')
async def import_dataset(request:Request):
    # Only the fixed local corpus slot is writable. Never trust filenames or execute uploads.
    max_size=5*1024*1024
    size=0; chunks=[]
    async for chunk in request.stream():
        size+=len(chunk)
        if size>max_size: raise HTTPException(413,'Maximum dataset size is 5 MiB.')
        chunks.append(chunk)
    if size==0: raise HTTPException(400,'Dataset is empty.')
    from . import lab
    lab.DATA.mkdir(parents=True,exist_ok=True)
    name=None
    if not worker.acquire(blocking=False): raise HTTPException(429,'Wait for the current experiment to finish.')
    try:
        with tempfile.NamedTemporaryFile(dir=lab.DATA,delete=False) as f:
            name=f.name; f.write(b''.join(chunks))
        from pathlib import Path
        rows,removed=load_dataset('uci',Path(name))
        os.replace(name,lab.DATA/'SMSSpamCollection'); name=None
        return {'rows':len(rows),'removed':removed,'sha256':digest(rows),'note':'Imported TSV; source authenticity has not been independently verified.'}
    except (ValueError,UnicodeError) as e: raise HTTPException(400,str(e)) from e
    finally:
        if name and os.path.exists(name): os.unlink(name)
        worker.release()
