"""Exact small-instance weighted deterministic query complexity of the weak joint/loss target."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json,sys
from pathlib import Path
from verify import B

def solve(n,cost):
    N=sum(n);d=N//2;H=[sum(n[:2]),sum(n[2:])];d1=(2*d*H[1]+N)//(2*N);ds=[d-d1,d1];C=F(1,d)-F(1,N)
    a=[F(9,10)*F(H[h],N)**2*(F(1,ds[h])-F(1,H[h]))*(N-1)/(C*(H[h]-1)) for h in (0,1)];b=a[1]*F(10,9)
    truth={}
    for z in product(*(range(x+1) for x in n)):
        W=[sum(B(n[j],z[j]) for j in (2*h,2*h+1)) for h in (0,1)];S=[B(H[h],sum(z[2*h:2*h+2])) for h in (0,1)]
        truth[z]=W[0]-a[0]*S[0]+2*(W[1]-a[1]*S[1])>0 or W[1]>b*S[1]
    @lru_cache(None)
    def states(l,u):
        vals={truth[z] for z in product(*(range(x,y+1) for x,y in zip(l,u)))}
        return frozenset(vals)
    @lru_cache(None)
    def D(l,u):
        if len(states(l,u))==1:return 0
        vals=[]
        for j in range(len(n)):
            if l[j]==u[j]:continue
            v=list(l);v[j]+=1;w=list(u);w[j]-=1
            vals.append(cost[j]+max(D(tuple(v),u),D(l,tuple(w))))
        return min(vals)
    @lru_cache(None)
    def E(l,u):
        # Restrict adversary to eventual excludable instances; no cost charged to impossible branch.
        vals=states(l,u)
        if vals==frozenset({True}):return 0
        if True not in vals:return None
        choices=[]
        for j in range(len(n)):
            if l[j]==u[j]:continue
            v=list(l);v[j]+=1;w=list(u);w[j]-=1
            children=[x for x in (E(tuple(v),u),E(l,tuple(w))) if x is not None]
            choices.append(cost[j]+max(children))
        return min(choices)
    root=(tuple(0 for _ in n),tuple(n))
    pivotal=[]
    for z,excluded in truth.items():
        if not excluded:continue
        neighbors=[tuple(z[i]+(delta if i==j else 0) for i in range(len(n))) for j in range(len(n)) for delta in (-1,1) if 0<=z[j]+delta<=n[j]]
        if not any(truth[v] for v in neighbors):pivotal.append(z)
    return dict(all_bits_pivotal_witness=pivotal[0] if pivotal else None,sizes=n,costs=cost,coefficient=list(map(str,a)),full_cost=sum(x*y for x,y in zip(n,cost)),two_sided_worst_case=D(*root),excludable_worst_case=E(*root),count_vectors=len(truth),excludable_count_vectors=sum(truth.values()),states=states.cache_info().currsize)
if __name__=='__main__':
    out=[solve(n,c) for n,c in [([2]*4,[1]*4),([3]*4,[1]*4),([3]*4,[1,2,3,4])]];print(json.dumps(out,indent=2));Path(sys.argv[1]).write_text(json.dumps(out,indent=2))
