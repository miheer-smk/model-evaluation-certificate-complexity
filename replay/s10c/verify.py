import sys, json, math, hashlib, zipfile, itertools, random, statistics
from pathlib import Path
from fractions import Fraction as F

def B(n,z): return F(z*(n-z),n)

def table(n,l,u,corners=False):
    L=math.lcm(*n); T={0:0}
    for ni,li,ui in zip(n,l,u):
        R={}
        for z in (sorted({li,ui}) if corners else range(li,ui+1)):
            w=L//ni*z*(ni-z)
            for t,v in T.items():
                q=t+z; x=v+w
                if q not in R or x<R[q]: R[q]=x
        T=R
    return L,T

def minimum(n,l,u,a):
    L,T=table(n,l,u,0<=a<=1)
    return min(F(w,L)-a*B(sum(n),z) for z,w in T.items())

def fast_table(n,l,u):
    x,y=n; L=math.lcm(x,y)
    for t in range(sum(l),sum(u)+1):
        a=max(l[0],t-u[1]); b=min(u[0],t-l[1]);
        def val(z):return L//x*z*(x-z)+L//y*(t-z)*(y-t+z)
        yield t,min(val(a),val(b)),L

def feasible(n,l,u,a,fast=False):
    # Weak inequalities deliberately retain zero-comparator equality.
    b=a[1]*F(10,9); H=sum(n[1]); M=math.lcm(*n[1],a[1].denominator*H,b.denominator*H)
    ac=M*a[1].numerator//(a[1].denominator*H); bc=M*b.numerator//(b.denominator*H)
    if fast and len(n[1])==2: it=fast_table(n[1],l[1],u[1])
    else:
        L,T=table(n[1],l[1],u[1]); it=((z,w,L) for z,w in T.items())
    best=None
    for z,w,L in it:
        W=w*(M//L); S=z*(H-z)
        if W<=bc*S:
            q=W-ac*S
            if best is None or q<best:best=q
    return best is not None and minimum(n[0],l[0],u[0],a[0])+2*F(best,M)<=0

def tests():
    rng=random.Random(871203); cases=fast=0
    for _ in range(1000):
        n=[[rng.randint(1,4) for _ in range(rng.randint(1,4))] for h in (0,1)]
        l=[[rng.randint(0,x) for x in s] for s in n];u=[[rng.randint(x,y) for x,y in zip(r,s)] for r,s in zip(l,n)]
        a=[F(rng.randint(0,18),10) for h in (0,1)]; b=a[1]*F(10,9); vals=[]
        for h in (0,1):
            v=[]
            for z in itertools.product(*(range(x,y+1) for x,y in zip(l[h],u[h]))):
                W=sum(B(x,y) for x,y in zip(n[h],z)); S=B(sum(n[h]),sum(z));v.append((W-a[h]*S,W-b*S))
            assert minimum(n[h],l[h],u[h],a[h])==min(x[0] for x in v);vals.append(v)
        truth=any(x+2*y<=0 and loss<=0 for x,_ in vals[0] for y,loss in vals[1]);assert feasible(n,l,u,a)==truth;cases+=1
        if len(n[1])==2:assert feasible(n,l,u,a,True)==truth;fast+=1
    print('PASS',2*cases,'general objectives;',cases,'joint-loss comparisons;',fast,'fast two-cell comparisons',flush=True)
    return dict(general=2*cases,guard=cases,fast=fast)

def replay(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361'
    results=[]
    with zipfile.ZipFile(path) as z:
        for i in range(12):
            p=json.loads(z.read(f'panel_{i:02d}.json'));rows=json.loads(z.read(f'paired_{i:02d}.json'));N=len(rows);n=[p['cell_sizes'][:2],p['cell_sizes'][2:]];a=list(map(F,p['coefficients']));orders=[]
            for k in range(20):
                seed='S9A-v1'+(f'-{k}' if k else '')
                order=sorted(rows,key=lambda r:(hashlib.sha256(f"{p['panel']}|{r['id']}|{seed}".encode()).digest(),r['id']))
                seen=[[0]*4];flips=[[0]*4]
                for r in order:
                    s=seen[-1].copy();f=flips[-1].copy();j=r['cell'];s[j]+=1;f[j]+=int(r['old']!=r['new']);seen.append(s);flips.append(f)
                def bounds(t):
                    l=[flips[t][:2],flips[t][2:]];u=[[l[h][j]+n[h][j]-seen[t][2*h+j] for j in (0,1)] for h in (0,1)];return l,u
                def stop(t,guard):
                    l,u=bounds(t)
                    if guard:return not feasible(n,l,u,a,True)
                    return sum((1+h)*minimum(n[h],l[h],u[h],a[h]) for h in (0,1))>0
                def first(guard):
                    if not stop(N,guard):return N
                    lo,hi=0,N
                    while lo<hi:
                        mid=(lo+hi)//2
                        if stop(mid,guard):hi=mid
                        else:lo=mid+1
                    assert stop(lo,guard) and (lo==0 or not stop(lo-1,guard));return lo
                j=first(False);g=first(True);assert j==p['orders'][k]['joint'] and g<=j
                orders.append(dict(order=k,joint=j,joint_loss=g))
            r=dict(panel=p['panel'],N=N,full_joint=stop(N,False),full_joint_loss=stop(N,True),joint_saved=statistics.mean(1-r['joint']/N for r in orders),joint_loss_saved=statistics.mean(1-r['joint_loss']/N for r in orders),orders=orders);results.append(r);print(i+1,r['panel'],r['joint_saved'],r['joint_loss_saved'],r['full_joint'],r['full_joint_loss'],flush=True)
    return dict(panels=results,macro_joint=statistics.mean(r['joint_saved'] for r in results),macro_joint_loss=statistics.mean(r['joint_loss_saved'] for r in results),full_joint=sum(r['full_joint'] for r in results),full_joint_loss=sum(r['full_joint_loss'] for r in results),half_or_earlier=sum(2*r['joint_loss']<=p['N'] for p in results for r in p['orders']))
if __name__=='__main__':
    out=dict(tests=tests(),replay=replay(Path(sys.argv[1])));Path(sys.argv[2]).write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out['replay'].items() if k!='panels'},indent=2))
