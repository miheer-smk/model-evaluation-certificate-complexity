"""Read only the four uploaded ZIPs. Run with Python 3.11+ and NumPy, no -O."""
import sys,json,zipfile,hashlib,math,itertools,statistics as st
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from online import coefficients,corners,support
if not __debug__:raise RuntimeError("Assertions required")
def sha(b):return hashlib.sha256(b).hexdigest()
hashes={'S9C':'593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361','S10A':'6c8dcca73e52b81f3d3d20c2696b848fef86f882f34714fb174c889ab9106826','S10B':'045ff0e6d1176dbd77b0f8c55971ee75c9a216c97f5e6125cfcacc105b4bef0d','S10C':'76529665cea1bcc0c918b3665a35242ae0c3b8e3fb00558c85f45005d8bada57'}
def read(k):
    f,=Path(sys.argv[1]).glob('Paper1-'+k+'*zip');assert sha(f.read_bytes())==hashes[k]
    with zipfile.ZipFile(f) as z:
        a={v.replace(chr(92),'/'):z.read(v) for v in z.namelist()}
        assert len(a)==len(z.namelist())
    if 'SHA256SUMS.txt' in a:
        target={v:sha(b) for v,b in a.items() if v!='SHA256SUMS.txt'}
        assert target==dict(reversed(r.split('  ',1)) for r in a['SHA256SUMS.txt'].decode().splitlines())
    return a
def oracle(r,n,k,a):
    N=sum(n);assert n==r['sizes'] and k==r['flips'] and a==list(map(F,r['a'])) and r['N']==N
    base=support(n,k,a,[0]*8,corners[0])[0]
    if base<=0:assert r['lower']==r['upper']==0;return
    S=math.lcm(*n,*[a[h].denominator*sum(n[2*h:2*h+2]) for h in range(2)])
    caps=[y for m,f in zip(n,k) for y in (f,m-f)];x=r['hidden']
    assert S==r['scale'] and len(x)==8 and all(type(v)==int and 0<=v<=b for v,b in zip(x,caps)) and sum(x)==r['lower']
    for c in corners:
        u,g=support(n,k,a,x,c);assert u+sum(s*v for s,v in zip(g,x))>=F(1,S)
    t=F(0);v=[F(1)]*8
    for cut,lam in zip(r['cuts'],r['multipliers'],strict=True):
        point=cut['x'];assert all(type(t)==int for t in point)
        u,g=support(n,k,a,point,tuple(cut['corner']));w=F(lam);assert w>=0
        t+=w*(S*u-1);v=[p+S*w*q for p,q in zip(v,g)]
    bound=t+sum(m*max(F(0),b) for m,b in zip(caps,v))
    assert bound==F(r['upper_rational']) and math.floor(bound)==r['upper']>=r['lower']
def close(x,y):assert np.allclose(np.array(x,float),np.array(y,float),rtol=1e-9,atol=1e-12),(x,y)
def census(p,n,k,H,old,new):
    N=sum(n);d=N//2;m1=(H[1]+1)//2;ms=[d-m1,m1]
    assert p['alloc_two']==ms
    bs=[b//2 for b in n]
    for j in sorted(range(4),key=lambda i:(n[i]%2,i),reverse=True)[:d-sum(bs)]:bs[j]+=1
    assert p['alloc_four']==bs
    g,l=sum(k[:2]),sum(k[2:]);assert (g,l)==(p['gains'],p['losses'])
    def V(h,t,m):return F(h*(h-m),m*N*N*(h-1))*F(t*(h-t),h)
    def pair(x,y):return [x+2*y,y]
    two=pair(V(H[0],g,ms[0]),V(H[1],l,ms[1]))
    four=pair(*[sum(V(n[i],k[i],bs[i]) for i in (2*h,2*h+1)) for h in range(2)])
    C=F(1,d)-F(1,N)
    opt=pair(*[C*sum(F(k[i]*(n[i]-k[i]),n[i]) for i in (2*h,2*h+1))/(N-1) for h in range(2)])
    unif=[C*(g+2*l-F((g-l)**2+l*l,N))/(N-1),V(N,l,d)]
    for key,x in zip(['uniform','two','four','oracle'],[unif,two,four,opt]):close(x,p[key+'_J_L'])
    assert (opt[1]<=two[1])==p['oracle_loss_guard']
    return opt[0]>F(9,10)*two[0]
def exercise(i,p,rows,records,queue,recheck):
    n=p['cell_sizes'];a=coefficients(n);N=sum(n);H=[sum(n[:2]),sum(n[2:])]
    S=math.lcm(*n,*[a[h].denominator*H[h] for h in range(2)])
    C=[[j*(m-j)*(S//m) for j in range(m+1)] for m in n]
    T=[[int(S*v/m)*j*(m-j) for j in range(m+1)] for m,v in zip(H,a)]
    def part(h,l,u):
        i=2*h;j=i+1;A=C[i];B=C[j];D=T[h];x,y=l[i],l[j];X,Y=u[i],u[j]
        return (1+h)*min(A[x]+B[y]-D[x+y],A[x]+B[Y]-D[x+Y],A[X]+B[y]-D[X+y],A[X]+B[Y]-D[X+Y])
    def score(l,u):return part(0,l,u)+part(1,l,u)
    def loose(l,u):
        return sum((1+h)*(sum(min(C[j][l[j]],C[j][u[j]]) for j in [2*h,2*h+1])-T[h][min(sum(u[2*h:2*h+2]),max(H[h]//2,sum(l[2*h:2*h+2])))]) for h in [0,1])
    def guarded(l,u):
        # Direct scan of all two-cell counts if corners alone cannot decide.
        if score(l,u)>0:return True
        g0=part(0,l,u)
        for x in range(l[2],u[2]+1):
            for y in range(l[3],u[3]+1):
                w=C[2][x]+C[3][y];z=T[1][x+y]
                if 9*w<=10*z and g0+2*(w-z)<=0:return False
        return True
    ids=[r['id'] for r in rows];cell=[r['cell'] for r in rows];flag=[int(r['old']!=r['new']) for r in rows]
    old=np.array([r['old'] for r in rows]);new=np.array([r['new'] for r in rows]);gap=np.array([r['old_gap'] for r in rows])
    Y=np.stack([new-old,old*(1-new)],axis=1);X=np.stack([1-old,(1-old)*gap,old,old*gap],axis=1)
    for o in range(20):
        seed='S9A-v1'+(('-'+str(o)) if o else '')
        order=sorted(range(N),key=lambda j:(hashlib.sha256(f"{p['panel']}|{ids[j]}|{seed}".encode()).digest(),ids[j]))
        qs=[[j for j in order if cell[j]==b] for b in range(4)]
        def state(seq):
            l=[0]*4;u=n.copy()
            for j in seq:
                if flag[j]:l[cell[j]]+=1
                else:u[cell[j]]-=1
            return l,u
        rec=p['orders'][o]
        for name,fn in [('joint',score),('separate',loose)]:
            end=rec[name];assert fn(*state(order[:end-1]))<=0
            assert (fn(*state(order[:end]))>0)==rec[name+'_excludes']==(p['status']=='excluded')
            assert rec[name+'_excludes'] or end==N
            if name=='joint':
                assert not guarded(*state(order[:end-1])) and guarded(*state(order[:end]))==rec[name+'_excludes']
        d=N//2;b=math.ceil(d/5);train=order[:b];rest=order[b:]
        assert np.linalg.matrix_rank(X[train])==4
        bet=np.linalg.pinv(X[train])@Y[train];res=Y[rest]-X[rest]@bet
        vh=((N-b)/N)**2*(1/(d-b)-1/(N-b))*res.var(axis=0,ddof=1)
        close([vh.sum(),vh[1]],rec['pilot_J_L'])
        close((Y[train].sum(axis=0)+(X[rest]@bet).sum(axis=0)+(N-b)*res[:d-b].mean(axis=0))/N,rec['pilot_estimate_D_L'])
        opt=queue['optimal_prefixes'][o]
        if opt is not None:
            assert score(*state(sum([q[:x] for q,x in zip(qs,opt)],[])))>0 and sum(opt)==N-queue['saved'][o]
        for method in ['random','balanced','adaptive','adaptive_high_gap']:
            r=records[i,method,o]
            if method!='adaptive_high_gap':assert r['saved']<=queue['saved'][o]
            if method=='adaptive_high_gap':qs=[sorted(q,key=lambda j:-gap[j]) for q in qs]
            l=[0]*4;u=n.copy();tr=[];seen=[0]*4
            for pos in range(r['stop']):
                if method=='random':j=order[pos];k=cell[j]
                else:
                    best=None
                    for z in range(4):
                        if u[z]==l[z]:continue
                        num=0;den=seen[z]+2
                        if method!='balanced':
                            h=z//2;v=part(h,l,u)
                            l[z]+=1;gain=part(h,l,u)-v;l[z]-=1
                            u[z]-=1;other=part(h,l,u)-v;u[z]+=1
                            num=(l[z]+1)*gain+(seen[z]+1-l[z])*other
                        if best is None or num*bd>best*den or (num*bd==best*den and seen[z]*n[k]<seen[k]*n[z]):k=z;best=num;bd=den
                    j=qs[k][seen[k]]
                if pos==r['stop']-1:assert score(l,u)<=0
                seen[k]+=1;tr.append(j)
                if flag[j]:l[k]+=1
                else:u[k]-=1
            assert len(set(tr))==len(tr)==N-r['saved'] and l==r['flips'] and seen==r['seen']
            assert sha(json.dumps(tr,separators=(',',':')).encode())==r['trace_sha256']
            assert score(l,u)==int(r['bound']) and (score(l,u)>0)==r['excluded']==(p['status']=='excluded')
            assert r['excluded'] or r['stop']==N
            if method=='random':assert r['stop']==rec['joint']
    return True
def main():
    s,o,b,c=map(read,hashes);reg=json.loads(s['protocol.json']);assert sha(s['protocol.json'])==s['PROTOCOL_SHA256.txt'].decode().strip()
    assert reg['code_sha256']==sha(s['run_s9c.py']) and all(sha(s[f])==v for f,v in reg['input_sha256'].items())
    assert reg['macro_min']==.15 and reg['increment_min']==.1 and reg['target']==.9 and reg['orders']==20
    assert o['certificates.json']==b['oracle_certificates.json']
    cert=json.loads(o['certificates.json']);B=json.loads(b['replays.json']);records={(r['panel_index'],r['method'],r['order']):r for r in B}
    assert len(records)==len(B)==960 and len(cert)==len(reg['panels'])==12
    C=json.loads(c['results.json'])['replay']['panels']
    queues=json.loads(Path(__file__).with_name('queues.json').read_text())['panels']
    panels=[];tasks={};alignment=json.loads(s['request_alignment_v2.json'])['reports']
    for i,meta in enumerate(reg['panels']):
        p=json.loads(s['panel_%02d.json'%i]);pre=json.loads(s['prefix_decisions_%02d.json'%i]);r=json.loads(s['paired_%02d.json'%i]);raw=s['old/'+p['panel']+'.json'];o=json.loads(raw)
        assert p['panel']==meta['panel']==cert[i]['panel']==pre['panel']==C[i]['panel'] and cert[i]['index']==i
        assert sha(raw)==meta['old_sha256'] and len(r)==len(o)==len(set(x['id'] for x in r))==p['N']
        digest=sha(json.dumps(sorted(x['meta'][:2] for x in o),separators=(',',':')).encode())
        checks=[t for t in alignment if (t['size'],t['seed'],t['task'])==(p['size'],p['seed'],p['task'])]
        assert len(checks)==2 and all(t['prediction_subset_sha256']==digest for t in checks)
        tasks.setdefault(p['task'],set()).update(x['id'] for x in r)
        med=[st.median(x['gap'] for x in o if x['hit']==h) for h in range(2)]
        assert med==p['median_cuts']==meta['partition']['median_cuts']
        for x,y in zip(o,r):
            assert x['id']==y['id'] and x['gap']==y['old_gap'] and x['hit']==y['old'] and y['new'] in (0,1)
            assert y['cell']==2*x['hit']+int(x['gap']>med[x['hit']])
        assert sha(bytes(x['cell'] for x in r))==meta['partition']['cell_assignment_sha256']
        n=[sum(y['cell']==j for y in r) for j in range(4)];k=[sum(y['cell']==j and y['new']!=y['old'] for y in r) for j in range(4)]
        a=coefficients(n);H=[sum(n[:2]),sum(n[2:])]
        assert n==p['cell_sizes']==meta['partition']['cell_sizes'] and list(map(str,a))==p['coefficients']==meta['partition']['a']
        assert census(p,n,k,H,None,None)==(p['status']=='excluded')
        oracle(cert[i],n,k,a)
        for j,(t,v) in enumerate(zip(pre['orders'],p['orders'],strict=True)):
            assert all(v[key]==val for key,val in t.items()) and C[i]['orders'][j]['joint_loss']==C[i]['orders'][j]['joint']==v['joint']
        assert exercise(i,p,r,records,queues[i],True)
        stats={name:st.mean(1-v[name]/len(r) for v in p['orders']) for name in ('joint','separate')}
        for m in ('random','balanced','adaptive','adaptive_high_gap'):
            stats[m]=st.mean(records[i,m,j]['saved']/len(r) for j in range(20))
        stats.update(index=i,task=p['task'],seed=p['seed'],size=p['size'],N=len(r),excluded=p['status']=='excluded',gains=sum(k[:2]),losses=sum(k[2:]),oracle_ratio=p['oracle_J_L'][0]/p['two_J_L'][0],queue=queues[i]['mean'])
        panels.append(stats);print('verified',i,file=sys.stderr)
    vals={name:st.mean(p[name] for p in panels) for name in ['joint','separate','random','balanced','adaptive','adaptive_high_gap','queue']}
    vals['increment']=vals['joint']-vals['separate']
    for key in ['joint','separate','increment']:close(vals[key],json.loads(s['summary.json'])[('macro_' if key!='increment' else '')+key])
    for key,v in json.loads(b['summary.json'])['methods'].items():close(vals[key],v['macro_saved'])
    for side in ('lower','upper'):vals['oracle_'+side]=float(sum(F(r[side],r['N']) for r in cert)/12)
    distinct={m:len(set((r['panel_index'],r['trace_sha256']) for r in B if r['method']==m)) for m in json.loads(b['summary.json'])['methods']}
    print(json.dumps(dict(macro=vals,distinct_traces=distinct,distinct_ids={k:len(v) for k,v in tasks.items()},rows=sum(p['N'] for p in panels),panels=panels),indent=2))
if __name__=='__main__':main()
