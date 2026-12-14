"""Necessary reveal cost under any order for the joint-only exclusion criterion."""
import csv,sys,statistics as st,math,json
from fractions import Fraction as F
from pathlib import Path
def bound(old,conf):
 N=len(old);K=sum(old);d=N//2;d1=(2*d*K+N)//(2*N)
 A=B=F(0);sizes=[]
 for h,H,m in [(0,N-K,d-d1),(1,K,d1)]:
  vals=[v for x,v in zip(old,conf) if x==h];cut=st.median(vals)
  k=sum(v>cut for v in vals);sizes.append([H-k,k])
  a=F(9,10)*F(H,N)**2*(F(1,m)-F(1,H))*(N-1)/((F(1,d)-F(1,N))*(H-1))
  assert 0<=a<=1 and 0<k<H
  A+=(1+h)*H*(1-a);B+=F(H*max(k,H-k),(1+h)*min(k,H-k))
 q=A*B
 # For positive certificate, integer u must satisfy u^2 < q.
 u=math.isqrt((q.numerator-1)//q.denominator) if q else 0
 return dict(N=N,sizes=sizes,max_saved=u,max_fraction=u/N,minimum_revealed=N-u,before_or_at_half_impossible=N-u>d)
if __name__=='__main__':
 panels={}
 for p in sorted(Path(sys.argv[1]).glob('results_*.csv')):
  with p.open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f))
  panels[p.name]=bound([int(x['old_correct']) for x in r],[float(x['conf_old']) for x in r])
 s=[p['max_fraction'] for p in panels.values()]
 print(json.dumps(dict(minimum=min(s),maximum=max(s),median=st.median(s),mean=st.mean(s),impossible_by_half=sum(v['before_or_at_half_impossible'] for v in panels.values()),panels=panels),indent=2))
