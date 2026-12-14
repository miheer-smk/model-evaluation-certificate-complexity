"""Independent upper bound on expected savings. Python 3.11+, standard library.
python online.py ZIP_DIRECTORY saved_cuts.json > bounds.json
No optimizer or network is needed to check the supplied rational tangent proofs.
"""
import json,sys,hashlib,zipfile,math,itertools
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
if not __debug__:raise RuntimeError("Assertions required")
corners=list(itertools.product((0,1),repeat=4))
def inputs(folder):
    f,=Path(folder).glob('Paper1-S9C*zip')
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361'
    with zipfile.ZipFile(f) as archive:
        for i in range(12):
            r=json.loads(archive.read('paired_%02d.json'%i))
            n=[sum(x['cell']==j for x in r) for j in range(4)]
            k=[sum(x['cell']==j and x['old']!=x['new'] for x in r) for j in range(4)]
            yield n,k
def coefficients(n):
    H=[sum(n[:2]),sum(n[2:])];N=sum(n);d=N//2;d1=(2*d*H[1]+N)//(2*N)
    a=[F(9,10)*F(t,N)**2*(F(1,m)-F(1,t))*(N-1)/((F(1,d)-F(1,N))*(t-1)) for t,m in zip(H,(d-d1,d1))]
    assert all(0<=v<=1 for v in a)
    return a
def support(n,k,a,x,c):
    # W-aB=(1-a)B-between, exact tangent inequality G <= u + g.x
    assert len(x)==8 and c in corners
    z=[k[j]+(x[2*j+1] if c[j] else -x[2*j]) for j in range(4)]
    g=[F(0)]*8;G=F(0)
    for h in range(2):
        i=2*h;j=i+1;H=n[i]+n[j];t=z[i]+z[j]
        p=F(t,H);delta=F(z[i],n[i])-F(z[j],n[j])
        G+=(1+h)*((1-a[h])*H*p*(1-p)-F(n[i]*n[j],H)*delta**2)
        for l in (i,j):
            g[2*l+c[l]]=(1+h)*(2*c[l]-1)*((1-a[h])*(1-2*p)-2*(F(z[l],n[l])-p))
    return G-sum(v*t for v,t in zip(g,x)),g
@lru_cache(None)
def binoms(n):
    seq=[1]
    for i in range(1,n+1):seq.append(seq[-1]*(n+1-i)//i)
    return seq
def exchangeable(n,k,r,s,precision=10**12):
    # Expected max suffix sum via exchangeable Spitzer identity, no float arithmetic.
    if min(r,s)>=0:return k*r+(n-k)*s
    if max(r,s)<=0:return F(0)
    L=math.lcm(r.denominator,s.denominator);a=int(r*L);b=int(s*L)
    p,q,t=binoms(k),binoms(n-k),binoms(n)
    upper=0
    for m in range(1,n+1):
        numer=sum(p[i]*q[m-i]*max(0,i*a+(m-i)*b) for i in range(max(0,m+k-n),min(k,m)+1))
        den=m*t[m]*L
        upper+=(numer*precision+den-1)//den
    return F(upper,precision)
def stopping(n,k,r,s):
    # W(i,j)=binom(i+j,i)*Bellman(i,j)*L. Independent random stacks only.
    if min(r,s)>=0:return k*r+(n-k)*s
    if max(r,s)<=0:return F(0)
    L=math.lcm(r.denominator,s.denominator);a=int(r*L);b=int(s*L)
    m=n-k;W=[max(0,j*b) for j in range(m+1)]
    comb=[1]*(m+1)
    for i in range(1,k+1):
        W[0]=max(0,i*a)
        for j in range(1,m+1):
            comb[j]+=comb[j-1]
            W[j]=max((i*a+j*b)*comb[j], W[j]+W[j-1])
    assert comb[m]==math.comb(n,k)
    return F(W[-1],comb[m]*L)
def exact(n,k,rows):
    a=coefficients(n)
    base=support(n,k,a,[0]*8,corners[0])[0]
    if base<=0:
        assert not rows
        return F(0),F(0),F(0)
    intercept=F(0);v=[F(1)]*8
    for r in rows:
        t=F(r['weight']);assert t>=0
        u,g=support(n,k,a,list(map(F,r['point'])),tuple(r['corner']))
        intercept+=u*t
        v=[s+t*z for s,z in zip(v,g)]
    assert intercept>=0
    bound=fluid=stopped=intercept
    for j,(m,f) in enumerate(zip(n,k)):
        r,s=v[2*j:2*j+2]
        bound+=exchangeable(m,f,r,s)
        stopped+=stopping(m,f,r,s)
        fluid+=max(0,r*f+(m-f)*s)
    assert fluid<=stopped<=bound
    return bound,fluid,stopped
def test():
    checks=0
    for n in range(1,10):
        for k in range(n+1):
            for a,b in [(F(2),F(-3)),(F(-1,3),F(1,2)),(F(1),F(-1))]:
                value=F(0)
                for ones in itertools.combinations(range(n),k):
                    value+=max(itertools.accumulate([a if i in ones else b for i in range(n)],initial=F(0)))
                value/=math.comb(n,k)
                from functools import lru_cache
                @lru_cache(None)
                def V(f,g):
                    if f*g==0:return max(F(0),a*f+b*g)
                    return max(a*f+b*g,(f*V(f-1,g)+g*V(f,g-1))/(f+g))
                assert stopping(n,k,a,b)==V(k,n-k)<=value
                assert 0<=exchangeable(n,k,a,b)-value<=F(n,10**12);checks+=1
    return checks
def main():
    cuts=json.loads(Path(sys.argv[2]).read_text());assert len(cuts)==12
    vals=[];res=[];looser=[]
    for i,(n,k) in enumerate(inputs(sys.argv[1])):
        prophet,fluid,bound=exact(n,k,cuts[i]);N=sum(n)
        vals.append(bound/N);looser.append(prophet/N)
        res.append(dict(panel=i,N=N,expected_saving_upper=str(bound/N),upper_percent=float(100*bound/N),prophet_percent=float(100*prophet/N),mean_path_relaxation_upper_percent=float(100*fluid/N)))
    result=sum(vals)/12
    print(json.dumps(dict(exhaustive_checks=test(),macro_upper=str(result),prophet_macro_percent=float(100*sum(looser)/12),upper_percent=float(100*result),panels=res),indent=2))
if __name__=='__main__':main()
