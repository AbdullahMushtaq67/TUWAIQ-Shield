# Built by Abdullah Muhammad Mushtaq.
import json, sqlite3
from contextlib import contextmanager
from .lab import ROOT
DB=ROOT/'results'/'history.sqlite3'
@contextmanager
def connection():
    DB.parent.mkdir(exist_ok=True)
    with sqlite3.connect(DB,timeout=10) as c:
        c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, timestamp TEXT, payload TEXT)')
        yield c

def save(r):
    with connection() as c: c.execute('INSERT INTO runs VALUES (?,?,?)',(r['id'],r['timestamp'],json.dumps(r)))
def history(limit=50):
    with connection() as c: return [json.loads(row[0]) for row in c.execute('SELECT payload FROM runs ORDER BY timestamp DESC, id DESC LIMIT ?', (limit,))]
def get(id):
    with connection() as c:
        row=c.execute('SELECT payload FROM runs WHERE id=?',(id,)).fetchone()
        return json.loads(row[0]) if row else None
