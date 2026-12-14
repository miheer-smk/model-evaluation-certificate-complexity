"""Exact small-design calculations. No checkpoint access. Python 3.10+, NumPy 2."""
import numpy as np,json
from itertools import permutations,product,combinations
from collections import Counter
if not __debug__:raise RuntimeError('Do not disable checks')
P=list(permutations(range(4)))
# A content relabeling normalizes the first row of the position matrix. An
# independent label relabeling normalizes the first row of a prospective mate.
# These preserve orthogonality and number of distinct directed neighbors.
L=[np.array((P[0],)+t) for t in product(P,repeat=3) if all(len(set(col))==4 for col in zip(P[0],*t))]
def counts(p,l):return np.bincount((4*p+l).ravel(),minlength=16)
def neighbor(p):
 orders=np.argsort(p,axis=1)
 return Counter((int(i),int(j)) for row in orders for i,j in zip(row,row[1:]))
def ortho(p):return any(np.all(counts(p,l)==1) for l in L)
hist=Counter((len(neighbor(p)),ortho(p)) for p in L)
assert len(L)==24 and len(L)*24==576 and sum(ortho(p) for p in L)==6
assert max(len(neighbor(p)) for p in L if ortho(p))==8
p=np.array([[(0,1,3,2).index((c-i)%4) for c in range(4)] for i in range(4)])
l=np.array([[0,1,2,3],[1,0,3,2],[3,2,1,0],[2,3,0,1]])
def assess(p,l):
 n=len(p)
 assert all(tuple(sorted(row))==P[0] for row in np.vstack((p,l)))
 assert all(np.all(np.bincount(row,minlength=4)==n//4) for row in np.vstack((p.T,l.T)))
 c=np.tile(np.arange(4),(n,1))
 code=np.vstack([np.eye(3),-np.ones(3)])
 X=np.concatenate([code[c],code[p],code[l]],axis=2).reshape(-1,9)
 return dict(positions_by_content=p.tolist(),labels_by_content=l.tolist(),position_label_counts=counts(p,l).reshape(4,4).tolist(),rank=int(np.linalg.matrix_rank(X)),neighbors=len(neighbor(p)),multiplicities=sorted(set(neighbor(p).values())),distinct_triples=len(set(zip(c.ravel(),p.ravel(),l.ravel()))))
four=assess(p,l);eight=assess(np.vstack([p,p]),np.vstack([l,(l+2)%4]))
assert four['rank']==eight['rank']==9 and four['neighbors']==eight['neighbors']==12
assert eight['multiplicities']==[2] and np.all(np.array(eight['position_label_counts'])==2)
assert eight['distinct_triples']==32
# Exact design-variance check over every nested sample from a fixed small panel.
Y=np.array([1.,-1.,0.,0.,1.,0.,-1.])
F=np.array([.4,-.3,.1,-.5,0.,.2,-.1])
N,n,m=len(Y),5,3
est=[F[list(u)].mean()+(Y-F)[list(v)].mean() for u in combinations(range(N),n) for v in combinations(u,m)]
var=(1/n-1/N)*Y.var(ddof=1)+(1/m-1/n)*(Y-F).var(ddof=1)
np.testing.assert_allclose([np.mean(est),np.var(est)],[Y.mean(),var],rtol=0,atol=1e-12)
print(json.dumps(dict(normalized_position_squares=len(L),counts=[{'directed_neighbors':d,'has_orthogonal_mate':mated,'count':count} for (d,mated),count in sorted(hist.items())],four=four,eight=eight,nested_variance_check=dict(samples=len(est),theory=var,enumerated=np.var(est))),indent=2))
