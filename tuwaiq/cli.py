# Built by Abdullah Muhammad Mushtaq.
import argparse,json
from pathlib import Path
from .lab import experiment,ROOT
from .store import save

def main():
    p=argparse.ArgumentParser(description='TUWAIQ Shield local experiments'); p.add_argument('--dataset',choices=['toy','simulated','uci'],default='toy'); p.add_argument('--rate',type=int,choices=[10,20,30,40,50],default=50); p.add_argument('--seed',type=int,default=42); p.add_argument('--model',choices=['logistic','bayes','forest'],default='logistic'); p.add_argument('--output',type=Path); args=p.parse_args()
    r=experiment(args.dataset,args.rate,args.seed,kind=args.model); save(r)
    output=args.output or ROOT/'results'/f'{args.dataset}-{r["id"][:8]}.json'; output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(r,indent=2),encoding='utf-8'); print(json.dumps(r,indent=2)); print('Saved:',output)
if __name__=='__main__': main()
