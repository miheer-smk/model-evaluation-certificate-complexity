"""Independent small fixed-queue and symbolic identity checks; no model inference."""
from fractions import Fraction as F
from itertools import product
from random import Random
from math import lcm
import json
import sympy as S
from queues import best
from online import coefficients

def gap(n,z,a):
    val=F(0)
    for h in range(2):
        j=2*h; H=n[j]+n[j+1]; t=z[j]+z[j+1]
        val+=(1+h)*(sum(F(z[i]*(n[i]-z[i]),n[i]) for i in (j,j+1))-a[h]*F(t*(H-t),H))
    return val
rng=Random(611); count=0; positive=0
for case in range(240):
    n=[rng.randint(2,4)]*4; N=sum(n)
    try: a=coefficients(n)
    except (AssertionError,ZeroDivisionError):continue
    bits=[[rng.randrange(2) for _ in range(m)] for m in n]
    rows=[dict(cell=j,old=j//2,new=(j//2)^b) for j,q in enumerate(bits) for b in q]
    perm=list(range(N)); scale=lcm(*n,*[a[h].denominator*sum(n[2*h:2*h+2]) for h in (0,1)])
    observed=best(rows,n,perm,a,scale)[0]
    brute=N+1
    for p in product(*(range(m+1) for m in n)):
        if sum(p)>=brute: continue
        lo=[sum(q[:i]) for q,i in zip(bits,p)]; hi=[x+m-i for x,m,i in zip(lo,n,p)]
        if all(gap(n,z,a)>0 for z in product(*(range(x,y+1) for x,y in zip(lo,hi)))):brute=sum(p)
    assert observed==brute,(n,bits,observed,brute)
    count+=1; positive+=brute<=N
# Independently expand symbolic formulas from the PDF.
t=S.symbols('t',positive=True); n=7*t; a=S.Rational(9,10)*(4*n-1)/(4*n-2); x,y=3*t-2,t-1; D=140*t*(14*t-1)
def g(u,v,a=a):return (u*(n-u)+v*(n-v))/n-a*(u+v)*(2*n-u-v)/(2*n)
polys=[S.factor(2*D*g(x,y)),S.factor(D*(2*g(x,y)+g(x+1,y))),S.factor(D*(2*g(x,y)+g(x,y-1)))]
assert polys==[256*t*t-414*t+119,-92*t*t-404*t+141,-260*t*t-506*t+207]
u,v=S.symbols('u v'); expected=(-17*u+23*v)/70-(u*u+v*v)/n+S.Rational(9,10)*(u+v)**2/(2*n)
assert S.simplify(g(3*t+u,t+v,S.Rational(9,10))-expected)==0
print(json.dumps(dict(small_queue_cases=count,excludable_cases=positive,all_exact_matches=True,pivotal_polynomials=list(map(str,polys)),rate_family_identity=True),indent=2))
