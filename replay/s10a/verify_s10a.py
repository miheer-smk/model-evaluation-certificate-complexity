"""Verify S10A hindsight-order certificates using only Python standard library.
Usage: python verify_s10a.py S9C-Evidence.zip
Place certificates.json beside this script.
"""
import sys, json, zipfile, hashlib, itertools, math
from fractions import Fraction as F
from pathlib import Path

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def verify(source):
    path=Path(source)
    with path.open("rb") as f:
        require(hashlib.file_digest(f,"sha256").hexdigest()=="593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361","Source hash mismatch")
    records=json.loads(Path(__file__).with_name("certificates.json").read_text(encoding="utf-8"))
    corners=list(itertools.product((0,1),repeat=4))
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None,"Bad source ZIP")
        names={n.replace(chr(92),"/"):n for n in z.namelist()}
        for line in z.read("SHA256SUMS.txt").decode().splitlines():
            sha,name=line.split("  ",1)
            require(hashlib.sha256(z.read(names[name])).hexdigest()==sha,"Manifest mismatch "+name)
        require(hashlib.sha256(z.read("protocol.json")).hexdigest()==z.read("PROTOCOL_SHA256.txt").decode().strip(),"Protocol mismatch")
        for r in records:
            i=r["index"]
            data=json.loads(z.read(f"paired_{i:02}.json"))
            panel=json.loads(z.read(f"panel_{i:02}.json"))
            N=len(data)
            s=[sum(x["cell"]==j for x in data) for j in range(4)]
            k=[sum(x["cell"]==j and x["old"]!=x["new"] for x in data) for j in range(4)]
            a=list(map(F,r["a"]))
            require(N==r["N"] and s==r["sizes"] and k==r["flips"] and a==list(map(F,panel["coefficients"])),"Source counts mismatch")
            H=[sum(s[:2]),sum(s[2:])]
            d=N//2
            m1=(2*d*H[1]+N)//(2*N);m=[d-m1,m1]
            expected=[F(9,10)*F(H[h],N)**2*(F(1,m[h])-F(1,H[h]))*(N-1)/((F(1,d)-F(1,N))*(H[h]-1)) for h in (0,1)]
            require(a==expected and all(0<=v<=1 for v in a),"Coefficient mismatch")
            S=math.lcm(*(s+[a[h].denominator*H[h] for h in (0,1)]))
            cc=[S//n for n in s]
            tc=[S*a[h].numerator//(a[h].denominator*H[h]) for h in (0,1)]
            def qgrad(x,c):
                zz=[k[j]+(x[2*j+1] if c[j] else -x[2*j]) for j in range(4)]
                q=0;g=[0]*8
                for h in (0,1):
                    j=2*h;total=sum(zz[j:j+2])
                    q+=(1+h)*(sum(cc[l]*zz[l]*(s[l]-zz[l]) for l in (j,j+1))-tc[h]*total*(H[h]-total))
                    for l in (j,j+1):
                        g[2*l+c[l]]=(1 if c[l] else -1)*(1+h)*(cc[l]*(s[l]-2*zz[l])-tc[h]*(H[h]-2*total))
                return q,g
            full=qgrad([0]*8,corners[0])[0]
            if full<=0:
                require(r["lower"]==r["upper"]==0 and r["status"]=="unresolved","Bad unresolved case")
            else:
                require(S==r["scale"] and r["status"]=="excluded","Bad scale/status")
                limits=[v for n,f in zip(s,k) for v in (f,n-f)]
                x=r["hidden"]
                require(all(type(v)==int and 0<=v<=u for v,u in zip(x,limits)),"Bad witness")
                require(min(qgrad(x,c)[0] for c in corners)>0 and sum(x)==r["lower"],"Infeasible witness")
                cuts=[]
                for w in r["cuts"]:
                    q,g=qgrad(w["x"],w["corner"])
                    cuts.append((g,1-q+sum(v*t for v,t in zip(g,w["x"]))))
                lam=list(map(F,r["multipliers"]))
                require(len(lam)==len(cuts) and all(v>=0 for v in lam),"Bad dual multipliers")
                bound=-sum(l*b for l,(g,b) in zip(lam,cuts))+sum(u*max(F(0),1+sum(l*g[j] for l,(g,b) in zip(lam,cuts))) for j,u in enumerate(limits))
                require(bound==F(r["upper_rational"]) and bound.numerator//bound.denominator==r["upper"]>=r["lower"],"Bad upper certificate")
            print(f"[PASS] {i:02d} {r['panel']}: {r['lower']}..{r['upper']} labels")
    lo=sum((F(r["lower"],r["N"]) for r in records),F(0))/len(records)
    hi=sum((F(r["upper"],r["N"]) for r in records),F(0))/len(records)
    print(f"[PASS] Exact macro savings interval: {float(lo):.6%} .. {float(hi):.6%}")
    return lo,hi

if __name__=="__main__": verify(sys.argv[1])
