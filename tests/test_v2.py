from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import base64, re, zlib
import pytest
from fastapi.testclient import TestClient
from tuwaiq.api import app
from tuwaiq import store, reporting
from tuwaiq.lab import experiment

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(store,'DB',tmp_path/'runs.sqlite3')
    monkeypatch.setattr(reporting,'ARCHIVE',tmp_path/'reports')
    return TestClient(app,base_url='http://127.0.0.1:8000')

@pytest.mark.parametrize('kind',['logistic','bayes','forest'])
def test_models(kind):
    a=experiment('toy',50,42,kind=kind); b=experiment('toy',50,42,kind=kind)
    assert a['metrics']==b['metrics'] and a['metrics']['clean']==a['metrics']['defended']
    assert 0<=a['metrics']['clean']['roc_auc']<=1 and a['model']==kind

def test_empty_and_system(client):
    assert client.post('/api/reports/pdf',json={}).status_code==404
    assert client.get('/api/system').json()['runs']==0
    assert client.get('/api/datasets').json()[0]['rows']==80
    assert client.get('/api/runs?limit=501').status_code==422

def test_history_report(client):
    first=client.post('/api/runs',json={'dataset':'toy'}).json(); second=client.post('/api/runs',json={'dataset':'simulated','model':'bayes'}).json()
    assert client.post('/api/reports/preview',json={'count':40}).json()['count']==2
    assert client.post('/api/reports/preview',json={'count':1}).json()['runs'][0]['id']==second['id']
    assert client.post('/api/reports/preview',json={'count':None,'dataset':'toy'}).json()['count']==1
    assert client.post('/api/reports/preview',json={'ids':[first['id']]}).json()['runs'][0]['id']==first['id']
    assert client.post('/api/reports/preview',json={'ids':['missing']}).status_code==404
    assert client.post('/api/reports/preview',json={'start':'2026-12-01','end':'2026-01-01'}).status_code==422
    r=client.post('/api/reports/pdf',json={'count':40}); assert r.status_code==200 and r.content.startswith(b'%PDF')
    rid=r.headers['X-Report-ID']; meta=client.get('/api/reports').json()[0]; assert meta['count']==2 and meta['requested']==40
    assert client.get('/api/reports/'+rid).content==r.content
    assert client.get('/api/reports/'+rid+'/verify').json()['matches']
    assert client.get('/api/system').json()['runs']==2
    (reporting.ARCHIVE/(rid+'.pdf')).write_bytes(b'tampered'); assert not client.get('/api/reports/'+rid+'/verify').json()['matches']
    z=client.get('/api/runs/'+first['id']+'/evidence'); assert ZipFile(BytesIO(z.content)).testzip() is None

def test_pdf_visible_creator_attribution(client):
    client.post('/api/runs',json={'dataset':'toy'})
    response=client.post('/api/reports/pdf',json={})
    assert response.status_code==200
    streams=re.findall(rb'stream\r?\n(.*?)endstream',response.content,re.S)
    credited_pages=[]
    for stream in streams:
        try: decoded=zlib.decompress(base64.a85decode(stream.strip(),adobe=True))
        except (ValueError,zlib.error): continue
        if b'BUILT BY ABDULLAH MUHAMMAD MUSHTAQ' in decoded: credited_pages.append(decoded)
    expected_pages=client.get('/api/reports').json()[0]['pages']
    assert len(credited_pages)==expected_pages
    assert b'/Author (Abdullah Muhammad Mushtaq)' in response.content

def test_40_run_pdf(client):
    import copy
    r=experiment();
    for i in range(40):
        q=copy.deepcopy(r);q['id']=f'{i:032x}';store.save(q)
    out=client.post('/api/reports/pdf',json={'count':40});assert out.status_code==200
    meta=client.get('/api/reports').json()[0];assert meta['count']==40 and meta['pages']==46


def test_import(client,tmp_path,monkeypatch):
    import tuwaiq.lab as lab
    monkeypatch.setattr(lab,'DATA',tmp_path/'data')
    assert client.post('/api/datasets/import',content=b'bad').status_code==400
    rows=[f'{"ham" if i%2 else "spam"}\tfictional record {i}' for i in range(110)]
    r=client.post('/api/datasets/import',content='\n'.join(rows).encode());assert r.status_code==200 and r.json()['rows']==110
    assert lab.load_dataset('uci')[0][0][0]=='fictional record 0'
    assert client.post('/api/datasets/import',content=b'bad').status_code==400
    assert len(lab.load_dataset('uci')[0])==110
