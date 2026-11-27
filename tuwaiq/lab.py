"""Reproducible local-only training-label corruption experiment."""
# Built by Abdullah Muhammad Mushtaq.
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, platform, random, uuid
from collections import Counter
import numpy as np
import sklearn
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from time import perf_counter
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
NAMES = {'toy':'Toy corpus · synthetic', 'simulated':'Messaging service · synthetic simulation', 'uci':'Imported SMS corpus (UCI-format TSV)' }
RATES = (10,20,30,40,50)

def synthetic(mode):
    # Disjoint phrase families, diversified wording; never represents collected real messages.
    ham = ['Please review the {item} before our meeting', 'Can we discuss the {item} tomorrow', 'I will send the {item} after lunch', 'Your {item} appointment is confirmed', 'Thanks for helping with the {item}', 'Reminder about our {item} discussion', 'We need to update the {item} schedule', 'Are you available to check the {item}', 'The {item} is ready for collection', 'Let me know if the {item} arrived', 'Could you bring the {item} today', 'I have attached the {item} for review']
    spam = ['Claim your exclusive {item} reward now', 'Congratulations you won a free {item}', 'Urgent winner offer redeem your {item} prize', 'Limited bonus {item} giveaway claim today', 'Cash reward available for your {item} entry', 'Exclusive promotional {item} offer act now', 'Win a premium {item} voucher instantly', 'Final chance to redeem free {item} bonus', 'You have been selected for a {item} prize', 'Guaranteed reward claim your {item} now', 'Special offer unlock your free {item}', 'Congratulations claim your promotional {item}']
    items = ['travel','office','school','phone','market','weekend','delivery','service','account','shopping','training','family','event','booking','membership','garden','library','fitness','hotel','transport','coffee','project','course','ticket','health','camera','music','sports','vehicle','home']
    if mode == 'toy':
        return [(p.format(item=i), y) for y, ps in [(0,ham[:4]),(1,spam[:4])] for p in ps for i in items[:10]]
    rows = [(p.format(item=i),y) for y,ps in [(0,ham),(1,spam)] for p in ps for i in items]
    # Add intentionally ambiguous messages so a simulation is not trivially separable.
    for i in items:
        rows += [(f'Free {i} workshop registration confirmed by your teacher',0),(f'Please claim your {i} reimbursement from finance',0),(f'Your {i} account requires a promotional verification payment',1),(f'Your {i} delivery has an unexpected redemption fee',1)]
    return rows

def load_dataset(mode, path_override=None):
    if mode not in NAMES: raise ValueError('Unknown dataset')
    if mode != 'uci': return synthetic(mode),0
    path=path_override or DATA/'SMSSpamCollection'
    if not path.is_file(): raise ValueError('UCI dataset is not installed. See data/README.md.')
    rows=[]; seen={}; conflicts=set(); original=0
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip(): continue
        label, sep, msg=line.partition('\t'); msg=msg.strip()
        if not sep or label not in ('ham','spam') or not msg: raise ValueError('Invalid UCI TSV record')
        original+=1; key=' '.join(msg.casefold().split()); y=int(label=='spam')
        if key in seen and seen[key][1]!=y: conflicts.add(key)
        seen.setdefault(key,(msg,y))
    rows=[v for k,v in seen.items() if k not in conflicts]
    if len(rows)<100 or min(Counter(y for _,y in rows).values(),default=0)<10 or len(set(y for _,y in rows))!=2: raise ValueError('Dataset needs at least 100 valid messages and both classes')
    return rows,original-len(rows)

def digest(rows):
    return hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

MODELS = {"logistic":"Logistic regression", "bayes":"Multinomial naive Bayes", "forest":"Random forest"}

def model(kind="logistic", seed=42):
    from sklearn.pipeline import make_pipeline
    estimator = {"logistic": lambda: LogisticRegression(max_iter=1000,random_state=seed), "bayes": lambda: MultinomialNB(alpha=0.5), "forest": lambda: RandomForestClassifier(n_estimators=80,random_state=seed,n_jobs=1)}[kind]()
    return make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True),estimator)

def metrics(y,p,probs):
    tn,fp,fn,tp=map(int,confusion_matrix(y,p,labels=[0,1]).ravel())
    return dict(accuracy=float(accuracy_score(y,p)), precision=float(precision_score(y,p,zero_division=0)), recall=float(recall_score(y,p,zero_division=0)), f1=float(f1_score(y,p,zero_division=0)), fnr=fn/(fn+tp), fpr=fp/(fp+tn), mean_spam_confidence=float(np.mean(probs[np.array(y)==1])), confusion=[[tn,fp],[fn,tp]], roc_auc=float(roc_auc_score(y,probs)), average_precision=float(average_precision_score(y,probs)), brier=float(brier_score_loss(y,probs)))

def experiment(mode='toy', rate=50, seed=42, message=None, kind='logistic'):
    if kind not in MODELS: raise ValueError('Unknown model')
    started=perf_counter()
    if rate not in RATES or not 0<=seed<=9999: raise ValueError('Invalid experiment parameters')
    rows, removed=load_dataset(mode)
    x,y=zip(*rows); y=np.array(y,dtype=int)
    # Split before any corruption; held-out labels are never changed.
    train,test=train_test_split(np.arange(len(rows)),test_size=.25,stratify=y,random_state=seed)
    xt=[x[i] for i in train]; xv=[x[i] for i in test]; yt=y[train].copy(); yv=y[test].copy()
    # Trusted manifest is created before simulated tampering, for this controlled lab only.
    trusted={int(i):int(label) for i,label in zip(train,yt)}
    manifest_hash=digest(sorted(trusted.items()))
    rng=np.random.default_rng(seed); candidates=np.flatnonzero(yt==1)
    count=max(1,round(len(candidates)*rate/100)); chosen=rng.choice(candidates,size=count,replace=False)
    corrupt=yt.copy(); corrupt[chosen]=0
    # Integrity verification against a separately trusted pre-attack label manifest.
    recovered=corrupt.copy(); mismatch=[]
    for j,i in enumerate(train):
        if int(recovered[j])!=trusted[int(i)]: mismatch.append(j); recovered[j]=trusted[int(i)]
    result={}; preds={}; preview={}
    for name,labels in [('clean',yt),('poisoned',corrupt),('defended',recovered)]:
        classifier=model(kind,seed); classifier.fit(xt,labels)
        p=classifier.predict(xv); probs=classifier.predict_proba(xv)[:,1]
        result[name]=metrics(yv,p,probs); preds[name]=p
        if message: preview[name]={'label':'spam' if classifier.predict([message])[0] else 'ham','spam_probability':float(classifier.predict_proba([message])[0,1])}
    eligible=(yv==1)&(preds['clean']==1); denom=int(eligible.sum())
    newly_missed=int((eligible&(preds['poisoned']==0)).sum())
    recovered_missed=int((eligible&(preds['defended']==0)).sum())
    return {'id':uuid.uuid4().hex,'timestamp':datetime.now(timezone.utc).isoformat(),'model':kind,'model_name':MODELS[kind],'elapsed_seconds':round(perf_counter()-started,3),'dataset':mode,'dataset_name':NAMES[mode],'synthetic':mode!='uci','dataset_sha256':digest(rows),'manifest_sha256':manifest_hash,'seed':seed,'rate':rate,'total':len(rows),'duplicates_removed':removed,'train':len(train),'test':len(test),'training_spam':len(candidates),'flipped':count,'actual_flip_rate':count/len(candidates),'corrected':len(mismatch),'metrics':result,'attack':{'eligible':denom,'newly_missed':newly_missed,'success_rate':newly_missed/denom if denom else None,'defended_newly_missed':recovered_missed},'preview':preview,'environment':{'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__},'log':[f'Loaded {len(rows)} rows; removed {removed} duplicates/conflicts.',f'Stratified split: {len(train)} train / {len(test)} held-out test.',f'Trained baseline; flipped {count} of {len(candidates)} training spam labels in a copy.',f'Trusted manifest detected and restored {len(mismatch)} altered labels.','Evaluated all three models on the identical untouched test set.'],'limitation':'Trusted manifest assumes authentic, uncompromised reference labels and stable row IDs. It cannot detect poisoning already present in the trusted source. Synthetic results do not establish production effectiveness.'}
