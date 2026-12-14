"""Offline design audit. Inputs are pre-scored records only. No checkpoints or network.
Reads one or more CSVs with old_correct,new_correct,conf_old.
Default hash order depends on filename, as in replay.py. Supply immutable row_id
and an explicit panel_id for independent prospective work. Pre-freeze row order.
"""
import sys, math, csv, statistics as st, json, hashlib
from collections import Counter
from pathlib import Path
from replay import dominance,scatter
def audit(old,new,conf,ids,panel_id,orders=20):
 N=len(old);d=N//2;K=sum(old)
 assert len(new)==len(conf)==len(ids)==N and len(set(ids))==N
 assert all(v in (0,1) for v in old+new) and all(map(math.isfinite,conf))
 if min(K,N-K)<2:return dict(status='insufficient incumbent strata')
 cut=[st.median(s for v,s in zip(old,conf) if v==h) for h in (0,1)]
 key=[(v,int(s>cut[v])) for v,s in zip(old,conf)]
 cells=Counter(key);pos={v:i for i,v in enumerate(cells)}
 d1=(2*d*K+N)//(2*N)
 def evidence(perm,limit):
  t=[[0,0] for _ in cells]
  for j in range(limit):
   i=perm[j];a=t[pos[key[i]]];a[0]+=1;a[1]+=int(old[i]!=new[i])
  return dominance(cells,t,d)
 def variance(xs,ms):
  j=l=0
  for k,n in xs.items():
   m=ms[k];f=flips[k] if type(k)==tuple else sum(r for (h,_),r in flips.items() if h==k)
   value=(n/N)**2*(1/m-1/n)*(f*(n-f)/(n*(n-1))) if n>1 else 0
   j+=value*(1+(k[0] if type(k)==tuple else k));l+=value*(k[0] if type(k)==tuple else k)
  return [j,l]
 try:evidence(range(N),0)
 except AssertionError:return dict(status='outside coefficient condition')
 stops=[]
 for s in range(orders):
  seed='S9A-v1' if s==0 else 'S9A-v1-'+str(s)
  perm=sorted(range(N),key=lambda i:hashlib.sha256((panel_id+'|'+ids[i]+'|'+seed).encode()).digest())
  # Binary search on an existing archive is equivalent to testing every prefix.
  lo,hi=0,N
  while hi-lo>1:
   m=(lo+hi)//2
   if evidence(perm,m)[0]>1e-9:hi=m
   else:lo=m
  stops.append(hi)
 flips=Counter(v for v,a,b in zip(key,old,new) if a!=b)
 strat=variance({0:N-K,1:K},{0:d-d1,1:d1})
 alloc={k:max(1,d*n//N) for k,n in cells.items()}
 # Hamilton rounding with positive sample per cell.
 while sum(alloc.values())<d:
  h=max((k for k in cells if alloc[k]<cells[k]),key=lambda k:(d*cells[k]/N-alloc[k],k));alloc[h]+=1
 while sum(alloc.values())>d:
  h=min((k for k in cells if alloc[k]>1),key=lambda k:(d*cells[k]/N-alloc[k],k));alloc[h]-=1
 fine=variance(cells,alloc)
 full,coef=evidence(range(N),N)
 J=(1/d-1/N)*sum((1+k[0])*flips[k]*(n-flips[k])/n for k,n in cells.items())/(N-1)
 assert abs((J-.9*strat[0])*(N-1)/(1/d-1/N)-full)<1e-8
 assert full>1e-9 or min(stops)==N
 return dict(panel=panel_id,N=N,eligible_cells=len(cells),max_coefficient=coef,status='ruled out' if full>1e-9 else 'unresolved',first_exclusion_or_census=stops,
             oracle_joint=J,incumbent_direct_J_L=strat,refined_direct_J_L=fine,
             macro_saving=1-st.mean(stops)/N,refined_rel=fine[0]/strat[0] if strat[0] else None)
def main():
 results=[]
 for f in sorted(Path(sys.argv[1]).glob('results_*.csv')):
  with f.open(encoding='utf-8-sig',newline='') as handle:r=list(csv.DictReader(handle))
  results.append(audit([int(x['old_correct']) for x in r],[int(x['new_correct']) for x in r],[float(x['conf_old']) for x in r],[str(x.get('row_id',i)) for i,x in enumerate(r)],f.name))
 valid=[x for x in results if 'N' in x];assert valid
 micro=[1-sum(x['first_exclusion_or_census'][j] for x in valid)/sum(x['N'] for x in valid) for j in range(20)]
 print(json.dumps(dict(macro=st.mean(x['macro_saving'] for x in valid),micro=st.mean(micro),order_range=[min(micro),max(micro)],ruled_out=sum(x['status']=='ruled out' for x in valid),refined_direct_median=st.median(x['refined_rel'] for x in valid if x['refined_rel'] is not None),panels=results),indent=2))
if __name__=='__main__':main()
