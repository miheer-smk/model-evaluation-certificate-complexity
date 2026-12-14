"""Compare coupled and separate extrema. Independent deterministic reveal orders."""
import statistics as st, sys,csv,hashlib,json
from pathlib import Path
from collections import Counter
from replay import dominance
def run(name,rs):
 N=len(rs);old=[int(x['old_correct']) for x in rs];new=[int(x['new_correct']) for x in rs]
 counts=[N-sum(old),sum(old)];d=N//2;d1=(2*d*counts[1]+N)//(2*N)
 conf=[float(x['conf_old']) for x in rs]
 med=[st.median(s for s,v in zip(conf,old) if v==b) for b in [0,1]]
 key=[(a,int(s>med[a])) for a,s in zip(old,conf)]
 freq=Counter(key);keys=list(freq);lookup={k:i for i,k in enumerate(keys)}
 alpha=[.9*(H/N)**2*(1/m-1/H)*(N-1)/((1/d-1/N)*(H-1)) for H,m in zip(counts,[d-d1,d1])]
 assert max(alpha)<=1
 def simple(t):
  # Separate extrema give a sound but possibly loose lower bound on the gap.
  total=0
  for b in [0,1]:
   H=counts[b];low=0;high=0;within=0.
   for (old,k),(seen,event) in zip(keys,t):
    if old!=b:continue
    n=freq[old,k];f=event+n-seen;low+=event;high+=f
    within+=min(event*(n-event),f*(n-f))/n
   x=max(low,min(high,H//2))
   total+=(1+b)*(within-alpha[b]*x*(H-x)/H)
  return total
 res=[]
 for j in range(20):
  seed='S9A-v1' if j==0 else 'S9A-v1-'+str(j)
  idx=sorted(range(N),key=lambda i:hashlib.sha256((name+'|'+str(rs[i].get('row_id',i))+'|'+seed).encode()).digest())
  def prefix(test):
   lo=0;hi=N
   while hi-lo>1:
    q=(lo+hi)//2;t=[[0,0] for x in keys]
    for i in idx[:q]:
     u=t[lookup[key[i]]];u[0]+=1;u[1]+=int(old[i]!=new[i])
    a=simple(t);b=dominance(freq,t,d)[0]
    assert a<b+1e-8
    if [a,b][test]>1e-9:hi=q
    else:lo=q
   return hi
  s,e=prefix(0),prefix(1)
  assert e<=s
  res.append([s,e])
 return dict(panel=name,N=N,stops_separate_coupled=res,extra=st.mean((s-e)/N for s,e in res))
if __name__=='__main__':
 rows=[]
 for p in sorted(Path(sys.argv[1]).glob('results_*.csv')):
  with p.open(encoding='utf-8-sig',newline='') as fh:rows.append(run(p.name,list(csv.DictReader(fh))))
 print(json.dumps(dict(extra=st.mean(x['extra'] for x in rows),panels=rows),indent=2))
