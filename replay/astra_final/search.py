"""Optional proof search, not used for verification. Requires SciPy and NumPy.
Usage python search.py ZIP_DIRECTORY > alternative.json
"""
from online import *
import numpy as np
from scipy.optimize import linprog
def search(n,k):
    a=coefficients(n)
    if support(n,k,a,[0]*8,corners[0])[0]<=0:return []
    fac=np.array([[f,m-f] for f,m in zip(k,n)])
    x=np.zeros(4);cuts=[];A=[];B=[]
    for it in range(42):
        point=[F(round(v*10**7),10**7) for v in (fac*x[:,None]).flatten()]
        for c in corners:
            u,g=support(n,k,a,point,c)
            G=-np.array(list(map(float,g))).reshape(4,2)
            A.append((fac*G).sum(axis=1));B.append(float(u))
            cuts.append(dict(point=list(map(str,point)),corner=c))
        sol=linprog(-np.array(n),A_ub=A,b_ub=B,bounds=(0,1),method='highs')
        if not sol.success:break
        proof=[dict(**r,weight=str(F(float(-v)).limit_denominator(10**8))) for r,v in zip(cuts,sol.ineqlin.marginals) if v<0]
        if max(abs(sol.x-x))<1e-7:break
        x=sol.x
    return proof
if __name__=='__main__':print(json.dumps([search(n,k) for n,k in inputs(sys.argv[1])],indent=2))
