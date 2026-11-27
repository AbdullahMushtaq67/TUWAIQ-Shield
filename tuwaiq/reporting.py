"""Server-generated reports from immutable saved evidence; never retrains models."""
# Built by Abdullah Muhammad Mushtaq.
from io import BytesIO
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json, uuid
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
from .lab import ROOT

GREEN='#0D4839'; DARK='#082C25'; GOLD='#C4A46A'; MUTED='#526C64'; PALE='#EAF2EE'; INK='#16332B'
AUTHOR='Abdullah Muhammad Mushtaq'
W,H=A4; M=43; CW=W-2*M
LABELS=[('Accuracy','accuracy'),('Spam precision','precision'),('Spam recall','recall'),('F1 score','f1'),('False negative rate','fnr'),('False positive rate','fpr'),('Mean spam confidence','mean_spam_confidence'),('ROC AUC','roc_auc'),('Average precision','average_precision'),('Brier loss','brier')]
KEYS=['clean','poisoned','defended']
ARCHIVE=ROOT/'results'/'reports'

def pct(x): return 'N/A' if x is None else f'{x*100:.1f}%'
def text(c,x,y,s,size=10,color=INK,bold=False):
    c.setFillColor(HexColor(color)); c.setFont('Helvetica-Bold' if bold else 'Helvetica',size); c.drawString(x,y,str(s))
def paragraph(c,s,x,y,width=CW,size=10,color=INK,bold=False):
    p=Paragraph(escape(str(s)),ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.4,textColor=HexColor(color),splitLongWords=True)); _,h=p.wrap(width,H); p.drawOn(c,x,y-h); return y-h-7

def header(c,title,page,total,rid):
    text(c,M,H-31,'TUWAIQ SHIELD / AI SECURITY ASSESSMENT',8,GREEN,True); c.setStrokeColor(HexColor(GOLD)); c.line(M,H-39,W-M,H-39)
    text(c,M,H-69,title,19,GREEN,True); c.setFont('Helvetica-Bold',9);c.setFillColor(HexColor(GREEN));c.drawRightString(W-M,H-69,'BUILT BY '+AUTHOR.upper()); c.setStrokeColor(HexColor(PALE)); c.line(M,42,W-M,42); text(c,M,27,rid+'  /  LOCAL RESEARCH',7,MUTED); c.setFont('Helvetica-Bold',7);c.setFillColor(HexColor(GREEN));c.drawCentredString(W/2,27,'BUILT BY '+AUTHOR.upper()); c.setFont('Helvetica-Bold',8);c.setFillColor(HexColor(GREEN));c.drawRightString(W-M,27,f'PAGE {page} / {total}')

def table(c,y,headers,rows,widths):
    for i,row in enumerate([headers]+rows):
        h=23; c.setFillColor(HexColor(GREEN if i==0 else PALE if i%2 else '#FFFFFF'));c.rect(M,y-h,CW,h,fill=1,stroke=0);x=M+8
        for val,w in zip(row,widths): text(c,x,y-15,val,8.5,'#FFFFFF' if i==0 else INK,i==0);x+=w
        y-=h
    return y-12

def cover(c,rid,stamp,n,classification,total):
    c.setFillColor(HexColor(DARK));c.rect(0,0,W,H,fill=1,stroke=0);c.setStrokeColor(HexColor('#164A3D')); c.setLineWidth(.7)
    for rad in [130,190,250,310]:c.circle(W/2,H*.65,rad,stroke=1,fill=0)
    c.setStrokeColor(HexColor(GOLD));c.line(M,H-49,W-M,H-49);text(c,M,H-36,'TUWAIQ SHIELD  /  RESEARCH EDITION',9,GOLD,True)
    logo=ROOT/'web'/'branding'/'crest.png';c.drawImage(str(logo),W/2-122,H-350,244,244,preserveAspectRatio=True,mask='auto',anchor='c')
    for y,s,z,co in [(H-388,'AI SECURITY ENGINEERING',11,GOLD),(H-426,'TECHNICAL SECURITY',27,'#FFFFFF'),(H-460,'ASSESSMENT',30,'#FFFFFF'),(H-495,'Data integrity / Adversarial ML / Model resilience',11,'#B9D5C8')]:
        c.setFont('Helvetica-Bold',z);c.setFillColor(HexColor(co));c.drawCentredString(W/2,y,s)
    c.setStrokeColor(HexColor(GOLD));c.line(M,190,W-M,190);text(c,M,169,'REPORT SCOPE',9,GOLD,True);text(c,M,148,f'{n} saved experiment(s)  |  {classification.upper()}',13,'#FFFFFF',True);text(c,M,126,rid,10,'#B9D5C8');text(c,M,105,stamp,10,'#B9D5C8');c.setFillColor(HexColor(GOLD));c.roundRect(W/2-195,65,390,34,6,fill=1,stroke=0);c.setFont('Helvetica-Bold',14);c.setFillColor(HexColor(DARK));c.drawCentredString(W/2,77,'BUILT BY '+AUTHOR.upper());text(c,M,40,'INDEPENDENT EDUCATIONAL RESEARCH  /  NOT A CERTIFICATION',8,GOLD,True);c.showPage()

def report(runs,classification='internal',requested=None):
    if not runs: raise ValueError('No saved experiments match this selection.')
    rid='TS-'+uuid.uuid4().hex[:12].upper(); stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'); out=BytesIO();c=canvas.Canvas(out,pagesize=A4);c.setTitle('TUWAIQ Shield | Technical Security Assessment');c.setAuthor(AUTHOR);
    # Summary pages contain at most 20 rows; each run receives a detailed page.
    groups=[runs[i:i+20] for i in range(0,len(runs),20)]; total=2+len(groups)+len(runs)+2;cover(c,rid,stamp,len(runs),classification,total); page=2
    header(c,'Scope, contents & methodology',page,total,rid); y=H-100
    for t,body in [('Contents',f'Executive summary and run index: pages 3-{2+len(groups)}. Individual evidence: pages {3+len(groups)}-{2+len(groups)+len(runs)}. Conclusion and references: page {total-1}. Closing page: {total}.'),('Scope and provenance',f'{len(runs)} stored experiments; classification: {classification}. Corpus and model names, run IDs and data fingerprints are reported for each. Imported TSV source authenticity is not independently verified.'),('Architecture','Browser UI > FastAPI > local dataset and scikit-learn pipeline > SQLite evidence > ReportLab PDF. The local model has no connection to any external target. The PDF reads historical records only.'),('Evaluation protocol','A stratified 75/25 split is made before the controlled training-label change. TF-IDF and selected classifier are fitted separately for clean, affected and defended conditions. Test labels and records are held constant. Random seed and package versions are recorded.'),('Metric interpretation','Accuracy is the fraction of correct predictions; precision is the fraction of predicted spam that is spam; recall is the fraction of true spam detected; F1 is the harmonic mean of precision and recall. ROC AUC evaluates ranking, average precision summarizes the precision-recall curve, and Brier loss evaluates squared probability error. New misses use baseline-correct spam as denominator.'),('Report coverage','The report includes saved dataset and model metadata, impact metrics, confusion matrices, defense verification, hashes, execution logs, risk and academic mapping. Current host telemetry and interface settings are not historical experiment evidence.')]:
        text(c,M,y,t,12,GREEN,True);y=paragraph(c,body,M,y-9,size=10)-13
    c.showPage();page+=1
    for gi,group in enumerate(groups):
        header(c,'Executive summary' if gi==0 else 'Historical comparison',page,total,rid);y=H-94
        if gi==0:
            y=paragraph(c,f'Selection: {len(runs)} saved runs'+(f' of {requested} requested.' if requested is not None else '.')+' All results are historical, not newly generated. Different datasets, models or seeds are not controlled comparisons.',M,y)
            y=paragraph(c,'Method: train on original labels, simulate corruption in a training-only copy, verify against a trusted reference, and evaluate three models on identical held-out records.',M,y)
        rows=[]
        for r in group:rows.append([r['id'][:8],r['dataset'],r.get('model','logistic'),str(r['rate'])+'%',*[pct(r['metrics'][k]['accuracy']) for k in KEYS],pct(r['attack']['success_rate'])])
        y=table(c,y,['Run','Corpus','Model','Rate','Clean','Affected','Defended','New misses'],rows,[64,61,72,42,64,65,70,73]);
        paragraph(c,'Synthetic results are not production performance. New misses are baseline-correct spam subsequently missed. The trusted-label reference is an experimental assumption.',M,y, size=9,color=MUTED);c.showPage();page+=1
    for r in runs:
        header(c,'Experiment '+r['id'][:8].upper(),page,total,rid);y=H-90
        y=paragraph(c,f"{r['timestamp']} | {r.get('model_name','Logistic regression')} | {r['dataset_name']}",M,y,size=10,bold=True)
        y=paragraph(c,f"Records {r['total']} / train {r['train']} / test {r['test']} / removed {r['duplicates_removed']} | seed {r['seed']} | {r['flipped']} of {r['training_spam']} training spam labels changed; {r['corrected']} restored.",M,y,size=9)
        y=table(c,y,['Metric','Clean','Affected','Defended'],[[name,*[pct(r['metrics'][k].get(key)) if key!='brier' else ('N/A' if r['metrics'][k].get(key) is None else f"{r['metrics'][k][key]:.4f}") for k in KEYS]] for name,key in LABELS],[218,99,99,95]);
        text(c,M,y,'CONFUSION MATRICES  /  TN · FP · FN · TP',9,GREEN,True);y-=16
        for k in KEYS:
            text(c,M,y,k.title()+':  '+'  /  '.join(str(v) for row in r['metrics'][k]['confusion'] for v in row),9);y-=13
        y=paragraph(c,f"New spam misses: {r['attack']['newly_missed']}/{r['attack']['eligible']} ({pct(r['attack']['success_rate'])}). Defended newly missed: {r['attack']['defended_newly_missed']}. Integrity is the primary CIA concern; reduced detection can increase downstream exposure.",M,y,size=9)
        y=paragraph(c,'Dataset SHA-256: '+r['dataset_sha256']+' | Manifest SHA-256: '+r['manifest_sha256'],M,y,size=8,color=MUTED)
        y=paragraph(c,'Environment: '+', '.join(f'{k} {v}' for k,v in r['environment'].items()),M,y,size=8,color=MUTED)
        y=paragraph(c,'Execution evidence: '+' '.join(r['log']),M,y,size=8)
        y=paragraph(c,'Residual risk: '+r['limitation'],M,y,size=8,color=MUTED)
        if y>155:
            text(c,M,y,'ACCURACY COMPARISON',9,GREEN,True); y-=17
            for k,co in zip(KEYS,['#288662','#BD665A','#AC9456']):
                text(c,M,y,k.title(),8,MUTED);c.setFillColor(HexColor(PALE));c.rect(M+72,y-2,290,9,fill=1,stroke=0);c.setFillColor(HexColor(co));c.rect(M+72,y-2,290*r['metrics'][k]['accuracy'],9,fill=1,stroke=0);text(c,M+375,y,pct(r['metrics'][k]['accuracy']),8,INK,True);y-=15
        c.showPage();page+=1
    header(c,'Conclusion & evidence notes',page,total,rid);y=H-100
    for title,body in [('Security interpretation','The experiment measures training-label integrity and model resilience. Recovery relies on authentic pre-corruption labels. It does not establish prevention of unknown poisoning or production effectiveness.'),('Recommendations','Restrict write access to training datasets; independently review labels; preserve versioned source records and trusted manifests; monitor recall and false-negative rates; retest with untouched representative data.'),('Academic alignment','Assignment 2: controlled execution and evidence. Assignment 3: quantitative impact. Assignment 4: realistic local messaging classifier and comparison. CCP: countermeasure and residual risk.'),('References','Almeida & Hidalgo (2011), SMS Spam Collection, UCI Machine Learning Repository, DOI 10.24432/C5CC84. Scikit-learn documentation: https://scikit-learn.org. Synthetic datasets are original templates.'),('Verification','The downloaded PDF is archived with a SHA-256 digest. A digest can detect changes when compared with a trusted independently stored reference; it is not a digital signature.')]:
        text(c,M,y,title,12,GREEN,True);y=paragraph(c,body,M,y-9,size=10)-12
    c.drawImage(str(ROOT/'web'/'branding'/'wordmark.png'),M,83,180,68,preserveAspectRatio=True,mask='auto',anchor='c');c.showPage();page+=1
    c.setFillColor(HexColor(DARK));c.rect(0,0,W,H,fill=1,stroke=0);c.setStrokeColor(HexColor(GOLD));c.line(M,H-49,W-M,H-49);text(c,M,H-36,'TUWAIQ SHIELD / END OF ASSESSMENT',9,GOLD,True);c.drawImage(str(ROOT/'web'/'branding'/'crest.png'),W/2-105,H-335,210,210,preserveAspectRatio=True,mask='auto',anchor='c');c.setFont('Helvetica-Bold',24);c.setFillColor(white);c.drawCentredString(W/2,H-392,'Protect the data.');c.drawCentredString(W/2,H-426,'Secure the intelligence.');c.setFillColor(HexColor(GOLD));c.roundRect(W/2-195,195,390,34,6,fill=1,stroke=0);c.setFont('Helvetica-Bold',14);c.setFillColor(HexColor(DARK));c.drawCentredString(W/2,207,'BUILT BY '+AUTHOR.upper());text(c,M,176,'EVIDENCE IDENTIFIER',9,GOLD,True);text(c,M,155,rid,13,'#FFFFFF');text(c,M,133,stamp,10,'#B9D5C8');c.setStrokeColor(HexColor(GOLD));c.line(M,52,W-M,52);text(c,M,34,f'LOCAL RESEARCH  /  PAGE {page} / {total}',8,GOLD,True);c.showPage();c.save(); data=out.getvalue();meta={'id':rid,'created':stamp,'runs':[r['id'] for r in runs],'count':len(runs),'requested':requested,'classification':classification,'sha256':sha256(data).hexdigest(),'pages':total};return data,meta

def archive(data,meta):
    ARCHIVE.mkdir(parents=True,exist_ok=True);(ARCHIVE/(meta['id']+'.pdf')).write_bytes(data);(ARCHIVE/(meta['id']+'.json')).write_text(json.dumps(meta,indent=2),encoding='utf-8')
