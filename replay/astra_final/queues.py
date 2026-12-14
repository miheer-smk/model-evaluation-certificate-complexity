"""Exact retrospective best interleaving for each of 240 fixed collections of queues.
python queues.py ZIP_DIRECTORY > queues.json
"""
import sys,hashlib,math,json,statistics as st
from pathlib import Path
from zipfile import ZipFile
from online import inputs,coefficients
def frontier(rows,sizes,perm,a,h,scale):
    # Support function over all prefix lengths x,y for each fixed total queried.
    i=2*h;j=i+1;n,m=sizes[i:j+1];H=n+m
    def ends(j,n):
        ss=[0]
        for k in perm:
            row=rows[k]
            if row['cell']==j:ss.append(ss[-1]+int(row['old']!=row['new']))
        w=[(scale//n)*x*(n-x) for x in range(n+1)]
        return [(x,w[x],x+n-l,w[x+n-l]) for l,x in enumerate(ss)]
    A=ends(i,n);B=ends(j,m)
    b=int(scale*a[h]/H)
    cost=[b*x*(H-x) for x in range(H+1)]
    worst=-20*scale*H
    g=[worst]*(H+1);at=[None]*(H+1)
    for u,(x,r,X,R) in enumerate(A):
        for v,(y,s,Y,S) in enumerate(B):
            val=min(r+s-cost[x+y],r+S-cost[x+Y],R+s-cost[X+y],R+S-cost[X+Y])
            if val>g[u+v]:g[u+v]=val;at[u+v]=[u,v]
    assert all(x<=y for x,y in zip(g,g[1:]))
    return g,at
def best(rows,n,perm,a,scale):
    q,u=frontier(rows,n,perm,a,0,scale)
    w,v=frontier(rows,n,perm,a,1,scale)
    best=len(rows)+1;arg=None;j=len(w)-1
    for i,x in enumerate(q):
        while j and x+2*w[j-1]>0:j-=1
        if x+2*w[j]>0 and i+j<best:best=i+j;arg=u[i]+v[j]
    return best,arg
def main():
    root=Path(sys.argv[1]);records=[]
    with ZipFile(next(root.glob('Paper1-S9C*zip'))) as z:
        for i,(n,k) in enumerate(inputs(root)):
            r=json.loads(z.read('paired_%02d.json'%i));p=json.loads(z.read('panel_%02d.json'%i));N=len(r)
            a=coefficients(n);scale=math.lcm(*n,*[a[h].denominator*sum(n[2*h:2*h+2]) for h in (0,1)])
            saved=[];witness=[]
            for o in range(20):
                if p['status']=='unresolved':
                    saved.append(0);witness.append(None);continue
                seed='S9A-v1'+('-'+str(o) if o else '')
                order=sorted(range(N),key=lambda t:(hashlib.sha256((p['panel']+'|'+r[t]['id']+'|'+seed).encode()).digest(),r[t]['id']))
                stop,arg=best(r,n,order,a,scale)
                assert stop<=p['orders'][o]['joint'] and sum(arg)==stop
                saved.append(N-stop);witness.append(arg)
            records.append(dict(index=i,N=N,saved=saved,optimal_prefixes=witness,mean=st.mean(saved)/N))
            print(i,records[-1]['mean'],file=sys.stderr)
    print(json.dumps(dict(macro=st.mean(x['mean'] for x in records),panels=records),indent=2))
if __name__=='__main__':main()
