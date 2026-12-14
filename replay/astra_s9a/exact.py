"""Recheck both sides of each reported stopping boundary using rational arithmetic.
Uses the pinned 36 CSVs in argv[1] and the archive outputs beside this file.
"""
from fractions import Fraction as F
import csv,json,hashlib,sys,statistics as st,itertools as it
from pathlib import Path
from ceiling import bound
if not __debug__: raise RuntimeError("Assertions required")
def exact(name,rows,stops,N):
 old=[int(x['old_correct']) for x in rows];conf=[float(x['conf_old']) for x in rows]
 changed=[int(a!=int(x['new_correct'])) for a,x in zip(old,rows)]
 d=N//2;K=sum(old);m1=(2*d*K+N)//(2*N)
 cut=[st.median(v for v,x in zip(conf,old) if x==h) for h in [0,1]]
 bins=[2*h+int(v>cut[h]) for v,h in zip(conf,old)]
 sizes=[bins.count(k) for k in range(4)]
 ceiling=bound(old,conf)['max_saved']
 assert len(rows)==N and len(stops)==20 and min(sizes)
 def gap(consumed,flips):
  tight=loose=0
  for h,m in [(0,d-m1),(1,m1)]:
   j=2*h;n,p=sizes[j:j+2];H=n+p
   a=F(9,10)*F(H,N)**2*(F(1,m)-F(1,H))*(N-1)/((F(1,d)-F(1,N))*(H-1))
   assert 0<=a<=1
   s,t=[(flips[i],flips[i]+sizes[i]-consumed[i]) for i in (j,j+1)]
   def ss(q,r):return F(q*(r-q),r)
   tight+=(1+h)*min(ss(x,n)+ss(y,p)-a*ss(x+y,H) for x,y in it.product(s,t))
   r=max(sum([s[0],t[0]]),min(s[1]+t[1],H//2))
   loose+=(1+h)*(min(ss(x,n) for x in s)+min(ss(y,p) for y in t)-a*ss(r,H))
   # The adversarial completion in the certificate-size proof bounds this stratum.
   r0=1-F(consumed[j],n);r1=1-F(consumed[j+1],p)
   upper=F(H,4)*((1-a)-F(n*p,H*H)*(r0+r1)**2)
   assert min(ss(x,n)+ss(y,p)-a*ss(x+y,H) for x,y in it.product(s,t))<=upper
  assert loose<=tight
  return loose,tight
 total=gap(sizes,[sum(y for x,y in zip(bins,changed) if x==k) for k in range(4)])
 assert total[0]==total[1]
 for j,ends in enumerate(stops):
  seed='S9A-v1' if j==0 else 'S9A-v1-'+str(j)
  ids=sorted(range(N),key=lambda i:hashlib.sha256((name+'|'+str(rows[i].get('row_id',i))+'|'+seed).encode()).digest())
  assert N-min(ends)<=ceiling
  seen=[0]*4;flip=[0]*4;prev=0
  for pos in sorted(set(ends+[t-1 for t in ends])):
   for i in ids[prev:pos]:
    k=bins[i];seen[k]+=1;flip[k]+=changed[i]
   prev=pos
   result=gap(seen,flip)
   for ix,end in enumerate(ends):
    if pos==end-1:assert result[ix]<=0
    if pos==end and end<N:assert 0<result[ix]<=total[ix]
 return int(total[1]>0)
def main():
 root=Path(__file__).parent;raw=Path(sys.argv[1])
 data=json.loads((root/'comparison.json').read_text())['panels']
 other=json.loads((root/'orders.json').read_text())['panels']
 assert len(data)==len(other)==36
 count=0
 for item,ref in zip(data,other):
  name=item['panel'];stops=item['stops_separate_coupled']
  assert name==ref['panel'] and [x[1] for x in stops]==ref['first_exclusion_or_census']
  with (raw/name).open(encoding='utf-8-sig',newline='') as f:r=list(csv.DictReader(f))
  count+=exact(name,r,stops,item['N'])
 assert count==33
 print('PASS rational checks for both stopping rules in 720 orders, 33/36 final exclusions')
if __name__=='__main__':main()
