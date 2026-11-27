import pytest
from fastapi.testclient import TestClient
from tuwaiq.lab import experiment,load_dataset
from tuwaiq.api import app
from tuwaiq import store

@pytest.mark.parametrize('dataset',['toy','simulated'])
def test_reproducible_and_recovery(dataset):
    a=experiment(dataset,50,42); b=experiment(dataset,50,42)
    assert a['metrics']==b['metrics']
    assert a['dataset_sha256']==b['dataset_sha256']
    assert a['metrics']['clean']==a['metrics']['defended']
    assert a['flipped']==a['corrected']
    assert a['attack']['success_rate']>0
    assert a['train']+a['test']==a['total']
    for m in a['metrics'].values(): assert sum(sum(row) for row in m['confusion'])==a['test']

@pytest.mark.parametrize('rate',[10,20,30,40,50])
def test_rate(rate):
    r=experiment('toy',rate,12)
    assert 1<=r['flipped']<=r['training_spam']
    assert r['rate']==rate
    assert r['metrics']['clean']==r['metrics']['defended']

def test_api(tmp_path,monkeypatch):
    monkeypatch.setattr(store,'DB',tmp_path/'runs.sqlite3')
    c=TestClient(app,base_url="http://127.0.0.1:8000")
    assert c.get('/').status_code==200
    assert c.get('/assets/app.js').status_code==200
    assert c.get('/api/health').json()['status']=='ok'
    assert c.post('/api/runs',json={'dataset':'bad'}).status_code==422
    assert c.post('/api/runs',json={'rate':99}).status_code==422
    assert c.post('/api/runs',json={'seed':-1}).status_code==422
    assert c.post('/api/runs',json={},headers={'Origin':'https://example.com'}).status_code==403
    r=c.post('/api/runs',json={'message':'Fictional message'}); assert r.status_code==200
    d=r.json(); assert d['preview']; assert c.get('/api/runs').json()[0]['id']==d['id']
    assert not c.get('/api/runs/'+d['id']).json()['preview']
    assert c.get('/api/runs/'+d['id']+'/csv').status_code==200
    assert c.get('/api/runs/missing').status_code==404

def test_uci_loader(tmp_path,monkeypatch):
    import tuwaiq.lab as lab
    monkeypatch.setattr(lab,'DATA',tmp_path)
    with pytest.raises(ValueError): load_dataset('uci')
    rows=[f'{"ham" if i%2 else "spam"}\tfictional record {i}' for i in range(110)]
    (tmp_path/'SMSSpamCollection').write_text('\n'.join(rows+[rows[0]]),encoding='utf-8')
    records,removed=load_dataset('uci'); assert len(records)==110 and removed==1
