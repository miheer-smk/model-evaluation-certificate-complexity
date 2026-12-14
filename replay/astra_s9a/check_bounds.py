"""Small exact checks for the finite-population design. No external data."""
import itertools as it, math, random
from fractions import Fraction as F
from replay import dominance,cap,scatter
if not __debug__:raise RuntimeError("Assertions required")
def brute(cells,known,d):
 N=sum(cells.values());K=sum(n for (k,_),n in cells.items() if k);m1=(2*d*K+N)//(2*N)
 a=[F(9,10)*F(H,N)**2*(F(1,m)-F(1,H))*(N-1)/((F(1,d)-F(1,N))*(H-1)) for H,m in [(N-K,d-m1),(K,m1)]]
 best=None;num=0
 for ends in it.product(*(range(f,f+n-s+1) for n,(s,f) in zip(cells.values(),known))):
  num+=1
  score=0
  for h,H in [(0,N-K),(1,K)]:
   sub=[(n,k) for ((old,_),n),k in zip(cells.items(),ends) if h==old]
   k=sum(v for _,v in sub)
   score+=(1+h)*(sum(F(z*(n-z),n) for n,z in sub)-a[h]*F(k*(H-k),H))
  if best is None or score<best:best=score
 return float(best),num
def main():
 rng=random.Random(129);count=0;dtests=0
 for t in range(250):
  cells={(s,k):rng.randint(6,18) for s in (0,1) for k in (0,1)}
  known=[]
  for n in cells.values():
   v=n-rng.randint(0,5);known.append((v,rng.randint(0,v)))
  d=sum(cells.values())//2
  try:answer,coef=dominance(cells,known,d)
  except AssertionError:continue
  best,num=brute(cells,known,d)
  assert abs(answer-best)<1e-10
  count+=num;dtests+=1
 assert dtests>80
 print('PASS completion formula',dtests,'eligible cases,',count,'integer completions')
 count=0
 for N in (12,17,24,33,64):
  d=N//2
  for R,L in it.product([0,.02,.16,.41,.8,.91,.99,1.],[0,.3,.5,.85,.99,1.,None]):
   valid=[]
   for n in range(2,N+1):
    for m in range(1,min(n,d+1)):
     def rel(q):return ((1/n-1/N)+(1/m-1/n)*q)/(1/d-1/N)
     if rel(R)<=.9+1e-12 and (L is None or rel(L)<=1+1e-12):valid.append((d-m)/n)
   got=cap(N,d,R,L)
   assert (got is None and not valid) or (valid and got[0]==max(valid)),(N,R,L,got)
   count+=1
 print('PASS price ceiling',count,'comparisons with exhaustive search')
 # A single gain and a frozen binary cell partition.
 for n in range(2,65):
  for k in range(1,n+1):
   y=[int(j==0) for j in range(n)]
   f=[(1/k if j<k else 0) for j in range(n)]
   r=sum((v-w)**2 for v,w in zip(y,f))/sum((v-1/n)**2 for v in y)
   assert abs(r-n*(k-1)/((n-1)*k))<1e-11
 print('PASS one-event identity, all N from 2 to 64 and all k')
if __name__=='__main__':main()
