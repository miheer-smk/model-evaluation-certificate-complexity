"""Exploratory S10B: fixed archive, no inference, standard Python only.
Policies receive only cell sizes, observed flip counts and public old-model metadata.
"""
import csv, hashlib, json, statistics, sys, zipfile
from pathlib import Path
from fractions import Fraction as F
from math import lcm
from itertools import product

METHODS=('random','balanced','adaptive','adaptive_high_gap')

def load(z,n): return json.loads(z.read(n))
def require(ok,msg):
    if not ok: raise ValueError(msg)

class Cert:
    def __init__(self,sizes,a):
        self.s=sizes
        self.scale=lcm(*(sizes+[a[h].denominator*sum(sizes[2*h:2*h+2]) for h in (0,1)]))
        self.c=[self.scale//n for n in sizes]
        self.b=[self.scale*a[h].numerator//(a[h].denominator*sum(sizes[2*h:2*h+2])) for h in (0,1)]
    def part(self,h,seen,flips):
        j=2*h;n,m=self.s[j:j+2];x,y=flips[j:j+2];X=x+n-seen[j];Y=y+m-seen[j+1];H=n+m
        c,d,b=self.c[j],self.c[j+1],self.b[h]
        return (1+h)*min(c*u*(n-u)+d*v*(m-v)-b*(u+v)*(H-u-v) for u,v in product((x,X),(y,Y)))
    def joint(self,seen,flips):return self.part(0,seen,flips)+self.part(1,seen,flips)
    def select(self,seen,flips):
        # Beta(1,1) posterior predictive is a heuristic for ordering only.
        # Safety certificate remains exact and independent of these probabilities.
        current=[self.part(h,seen,flips) for h in (0,1)];best=None
        for k,n in enumerate(self.s):
            if seen[k]==n:continue
            h=k//2;ss=seen.copy();ss[k]+=1;ff=flips.copy()
            g0=self.part(h,ss,ff)-current[h];ff[k]+=1
            g1=self.part(h,ss,ff)-current[h]
            require(min(g0,g1)>=0,'nonmonotone corner bound')
            den=seen[k]+2;num=(seen[k]-flips[k]+1)*g0+(flips[k]+1)*g1
            # Exact expected gain comparison; lower coverage then smaller cell index ties.
            if best is None or num*best[1]>best[0]*den or (num*best[1]==best[0]*den and (seen[k]*self.s[best[2]]<seen[best[2]]*n)):
                best=(num,den,k)
        return best[2]

def replay(public, ask, cert, panel, order, method):
    # public entries contain no later checkpoint labels.
    N=len(public);s=cert.s
    seed='S9A-v1' if order==0 else f'S9A-v1-{order}'
    rank=[hashlib.sha256((panel+'|'+p['id']+'|'+seed).encode()).digest() for p in public]
    perm=sorted(range(N),key=lambda i:(rank[i],public[i]['id']))
    queues=[[i for i in perm if public[i]['cell']==k] for k in range(4)]
    if method=='adaptive_high_gap':
        queues=[sorted(q,key=lambda i:(-public[i]['old_gap'],rank[i],public[i]['id'])) for q in queues]
    seen=[0]*4;flips=[0]*4;trace=[];prior=cert.joint(seen,flips)
    for pos in range(N+1):
        bound=cert.joint(seen,flips)
        require(bound>=prior,'nonmonotone certificate');prior=bound
        if bound>0 or pos==N:
            return dict(stop=pos,excluded=bound>0,seen=seen,flips=flips,bound=str(bound),trace=trace)
        if method=='random':i=perm[pos];k=public[i]['cell']
        else:
            if method=='balanced':k=min((k for k in range(4) if seen[k]<s[k]),key=lambda k:(F(seen[k],s[k]),k))
            else:k=cert.select(seen,flips)
            i=queues[k][seen[k]]
        outcome=ask(i)
        require(outcome in (0,1),'invalid revealed bit')
        seen[k]+=1;flips[k]+=outcome;trace.append(i)

def main(src,oracle,out):
    out.mkdir(parents=True,exist_ok=True)
    expected='593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361'
    require(hashlib.sha256(src.read_bytes()).hexdigest()==expected,'S9C ZIP mismatch')
    oc=json.loads(oracle.read_text())
    with zipfile.ZipFile(src) as z:
        require(z.testzip() is None,'bad ZIP')
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,n=line.split('  ',1);require(hashlib.sha256(z.read(n.replace('/','\\') if n.startswith('old/') else n)).hexdigest()==h,'manifest mismatch '+n)
        allrows=[];panels=[]
        for p in range(12):
            meta=load(z,f'panel_{p:02}.json');data=load(z,f'paired_{p:02}.json');N=len(data)
            public=[{k:r[k] for k in ('id','cell','old','old_gap')} for r in data]
            hidden=[int(r['old']!=r['new']) for r in data]
            s=meta['cell_sizes'];a=list(map(F,meta['coefficients']));cert=Cert(s,a)
            require([sum(r['cell']==k for r in public) for k in range(4)]==s,'cell sizes')
            full=[sum(y for r,y in zip(public,hidden) if r['cell']==k) for k in range(4)]
            truth=cert.joint(s,full)>0;require(truth==(meta['status']=='excluded'),'census mismatch')
            result=dict(panel=meta['panel'],size=meta['size'],seed=meta['seed'],task=meta['task'],N=N,truth=truth,oracle_lower=oc[p]['lower']/N,oracle_upper=oc[p]['upper']/N)
            for method in METHODS:
                saves=[]
                for j in range(20):
                    revealed=set()
                    def ask(i):
                        require(i not in revealed and 0<=i<N,'duplicate or invalid query');revealed.add(i);return hidden[i]
                    r=replay(public,ask,cert,meta['panel'],j,method)
                    require(len(revealed)==r['stop'],'cost mismatch');require(r['excluded']==truth,'census disagreement')
                    if method=='random':require(r['stop']==meta['orders'][j]['joint'],'random baseline mismatch')
                    require(N-r['stop']<=oc[p]['upper'],'oracle upper bound violated')
                    # Independent prefix reconstruction from full archived labels after the run.
                    t=r.pop('trace');check=[0]*4;f=[0]*4
                    for i in t[:-1]:check[public[i]['cell']]+=1;f[public[i]['cell']]+=hidden[i]
                    require(cert.joint(check,f)<=0,'preceding prefix positive')
                    if t:check[public[t[-1]]['cell']]+=1;f[public[t[-1]]['cell']]+=hidden[t[-1]]
                    require(check==r['seen'] and f==r['flips'] and (cert.joint(check,f)>0)==r['excluded'],'boundary mismatch')
                    saves.append((N-r['stop'])/N)
                    allrows.append(dict(panel_index=p,method=method,order=j,N=N,saved=N-r['stop'],**r,trace_sha256=hashlib.sha256(json.dumps(t,separators=(',',':')).encode()).hexdigest()))
                result[method]=statistics.mean(saves)
            panels.append(result);print(p,meta['size'],meta['seed'],meta['task'],*[f'{result[m]:.3%}' for m in METHODS],flush=True)
        summary={'scope':'Exploratory retrospective development on already revealed S9C archive; not fresh validation. No model inference. Conditional on archived correctness and request mapping. Strict joint certificate only, no loss guard. Policies have in-process simulated label oracle, not security isolation. Equal unit label costs.', 'methods':{},'panels':12,'orders_per_method_panel':20,'replays':len(allrows),'false_exclusions':0,'oracle_lower_macro':statistics.mean(p['oracle_lower'] for p in panels),'oracle_upper_macro':statistics.mean(p['oracle_upper'] for p in panels)}
        for m in METHODS:
            v=statistics.mean(p[m] for p in panels)
            summary['methods'][m]={'macro_saved':v,'delta_vs_random':v-statistics.mean(p['random'] for p in panels),'half_or_earlier':sum(r['excluded'] and r['stop']<=r['N']//2 for r in allrows if r['method']==m),'marginals':{g:statistics.mean(p[m] for p in panels if p[k]==g) for k,gs in [('task',('arc_challenge','boolq')),('size',('150M','750M'))] for g in gs}}
        for name,obj in [('summary.json',summary),('panels.json',panels),('replays.json',allrows)]: (out/name).write_text(json.dumps(obj,indent=2)+'\n')
        print(json.dumps(summary,indent=2))
if __name__=='__main__': main(*map(Path,sys.argv[1:]))
