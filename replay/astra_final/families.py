"""Small exact counterexample search for the additional bounds. Python 3.11+."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from online import support, coefficients, corners, exact
import json,math
def g(n,x,y):
    a=F(9,10)*F(4*n-1,4*n-2)
    return F(x*(n-x)+y*(n-y),n)-a*F((x+y)*(2*n-x-y),2*n)
def check():
    for t in range(2,1002):
        n=7*t;x=3*t-2;y=t-1;v=g(n,x,y)
        assert v>0 and min(g(n,i,j) for i,j in product([x,y],repeat=2))>0
        assert 2*v+g(n,x+1,y)<0 and 2*v+g(n,x,y-1)<0
        assert 280*t*(14*t-1)*v==256*t*t-414*t+119
        assert 140*t*(14*t-1)*(2*v+g(n,x+1,y))==-(92*t*t+404*t-141)
        assert 140*t*(14*t-1)*(2*v+g(n,x,y-1))==-(260*t*t+506*t-207)
    count=0
    for t in range(100,401):
        n=7*t
        for s in range(1,n//100+1):
            x=3*t-s;y=t;d=s//4
            v=g(n,x,y)
            assert 2*v+g(n,x+3*s,y)<=0 and 2*v+g(n,x,y-3*s)<=0
            assert min(g(n,i,j) for i,j in product([x,y],repeat=2))>0
            assert min(g(n,i,j) for i,j in product([x-d,x+d],[y-d,y+d]))>0
            assert g(n,x-1,y)>0
            count+=1
    return count
def small(n,k):
    # Exact 4-queue optimum, independent of the tangent DP.
    sizes=[n]*4;a=coefficients(sizes)
    limits=sum(([v,n-v] for v in k),[])
    def minimum(q):
        total=0
        for h in range(2):
            j=4*h;u,v,w,z=q[j:j+4]
            total+=(1+h)*min(g(n,i,l) for i,l in product((k[2*h]-u,k[2*h]+v),(k[2*h+1]-w,k[2*h+1]+z)))
        return total
    @lru_cache(None)
    def optimal(q):
        if minimum(q)>0:return F(sum(q))
        best=F(0)
        for i in range(0,8,2):
            m=q[i]+q[i+1]
            if m==0:continue
            v=F(0)
            for j in (i,i+1):
                if q[j]:
                    p=list(q);p[j]-=1;v+=F(q[j],m)*optimal(tuple(p))
            best=max(best,v)
        return best
    assert minimum([0]*8)>0
    value=optimal(tuple(limits))
    # Test multiple nonnegative cut multipliers without any LP package.
    best=4*n
    for z in [0,F(1,3),F(2,3),1]:
        for v in [F(1,16),F(1,4),F(1),F(3)]:
            rows=[dict(point=[t*z for t in limits],corner=c,weight=v) for c in corners]
            prophet,fluid,bound=exact(sizes,k,rows)
            assert value<=bound<=prophet
            best=min(bound,best)
    return dict(n=n,flips=k,states=optimal.cache_info().currsize,optimum_saved=str(value),test_upper=str(best))
if __name__=='__main__':
    print(json.dumps(dict(witnesses=1000,rate_settings=check(),small=[small(n,k) for n,k in [(3,[0,0,1,1]),(3,[1,1,1,1]),(4,[1,1,2,2]),(5,[2,2,2,3]),(6,[2,2,3,3])]]),indent=2))
