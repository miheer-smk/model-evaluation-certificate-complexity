"""P1-S9C: fixed archive validation; no inference or network. Python 3.10+ and numpy."""
import argparse, hashlib, itertools, json, math, statistics, subprocess, sys, tarfile, time
from fractions import Fraction as F
from pathlib import Path
from collections import Counter

SEEDS=(2,14,15); SIZES=('150M','750M'); TASKS=('arc_challenge','boolq')
COUNTS={'arc_challenge':1172,'boolq':3270}
STEPS={'150M':(18750,37500),'750M':(13750,27500)}
REV='23f3b2e186ca6c39026e3efa00e4af397680c075'
SOURCE_HASH='772d4cf75f058820e01809e1221cb7b710665a742309f8e66c70c072b7fcd87e'

def req(c,msg):
    if not c: raise RuntimeError(msg)
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,obj): Path(p).write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def digest_ids(ids):
    return hashlib.sha256(json.dumps(sorted(ids),ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
def checkpoint(entry,task):
    p=Path(entry['local_file']); req(sha(p)==entry['sha256'].lower(),'Checkpoint hash mismatch: '+str(p))
    target=f"step-{entry['step']}/{task}-predictions.jsonl"
    out={}
    with tarfile.open(p,'r:gz') as t:
        mm=[m for m in t if m.isfile() and m.name.removeprefix('./')==target]
        req(len(mm)==1,'Missing/ambiguous prediction member '+target)
        with t.extractfile(mm[0]) as f:
            for line in f:
                r=json.loads(line); rid=str(r['native_id']); label=r['label']; met=r['metrics']; outputs=r['model_output']
                req(r['native_id'] is not None and rid not in out,'Missing/duplicate native ID')
                scores=[float(x['sum_logits']) for x in outputs]
                req(len(scores)>=2 and all(map(math.isfinite,scores)),'Invalid raw scores')
                pred=met['predicted_index_raw']; acc=met['acc_raw']
                req(type(label)==int and 0<=label<len(scores) and label==met['correct_choice'],'Invalid gold')
                req(type(pred)==int and 0<=pred<len(scores) and scores[pred]==max(scores),'Stored raw prediction not a maximizer')
                req(acc in (0,1) and int(acc)==int(pred==label),'Raw accuracy mismatch')
                a,b=sorted(scores,reverse=True)[:2]
                gap=a-b; req(math.isfinite(gap),'Nonfinite gap')
                out[rid]={'id':rid,'meta':[r['doc_id'],json.dumps(r['native_id'],sort_keys=True),label,r['task_hash'],[x['num_chars'] for x in outputs]],'hit':int(acc),'gap':gap,'tie':int(a==b)}
    req(len(out)==COUNTS[task],'Unexpected row count')
    return out

def partition(old,conf):
    N=len(old); d=N//2; K=sum(old); H=[N-K,K]; m1=(2*d*K+N)//(2*N); m=[d-m1,m1]
    if min(H)<2 or any(not 1<=m[h]<=H[h] for h in (0,1)): return None,'insufficient strata/allocation'
    cuts=[statistics.median(v for v,x in zip(conf,old) if x==h) for h in (0,1)]
    bins=[2*h+int(v>cuts[h]) for h,v in zip(old,conf)]
    sizes=[bins.count(k) for k in range(4)]
    C=F(1,d)-F(1,N)
    a=[F(9,10)*F(H[h],N)**2*(F(1,m[h])-F(1,H[h]))*(N-1)/(C*(H[h]-1)) for h in (0,1)]
    if min(sizes)==0 or any(not 0<=v<=1 for v in a): return None,'empty cell/coefficient outside proof'
    return (bins,sizes,H,m,a,cuts),None

class Rule:
    """Integer-scaled exact objective, shared scale for both strata."""
    def __init__(self,sizes,a):
        self.s=sizes; self.a=a
        self.scale=math.lcm(*(sizes+[a[h].denominator*sum(sizes[2*h:2*h+2]) for h in (0,1)]))
        self.cell=[self.scale//n for n in sizes]
        self.total=[self.scale*a[h].numerator//(a[h].denominator*sum(sizes[2*h:2*h+2])) for h in (0,1)]
    def bounds(self,seen,flips):
        loose=tight=0
        for h in (0,1):
            j=2*h; n,p=self.s[j:j+2]; H=n+p
            x0,y0=flips[j:j+2]; x1=x0+n-seen[j]; y1=y0+p-seen[j+1]
            def wx(x):return self.cell[j]*x*(n-x)
            def wy(y):return self.cell[j+1]*y*(p-y)
            def ab(z):return self.total[h]*z*(H-z)
            tight+=(1+h)*min(wx(x)+wy(y)-ab(x+y) for x in (x0,x1) for y in (y0,y1))
            mid=max(x0+y0,min(x1+y1,H//2))
            loose+=(1+h)*(min(wx(x0),wx(x1))+min(wy(y0),wy(y1))-ab(mid))
        req(loose<=tight,'Separate lower bound exceeds joint')
        return loose,tight

def census(old,new,bins,sizes,H,m):
    N=len(old);d=N//2;C=F(1,d)-F(1,N)
    y=[(b-a,a*(1-b)) for a,b in zip(old,new)]
    def ss(vals):
        return [sum(F(x[i]**2) for x in vals)-F(sum(x[i] for x in vals)**2,len(vals)) for i in (0,1)]
    def strat(groups,alloc):
        out=[F(0),F(0)]
        for g,k in zip(groups,alloc):
            n=len(g)
            if n<=1:continue
            for i,v in enumerate(ss(g)):out[i]+=F(n,N)**2*(F(1,k)-F(1,n))*v/(n-1)
        return [sum(out),out[1]]
    uniform=strat([y],[d]); two=strat([[v for v,h in zip(y,old) if h==k] for k in (0,1)],m)
    groups=[[v for v,k in zip(y,bins) if k==j] for j in range(4)]
    within=[sum(ss(g)[i] for g in groups) for i in (0,1)]
    oracle=[C*sum(within)/(N-1),C*within[1]/(N-1)]
    alloc=[max(1,d*n//N) for n in sizes]
    while sum(alloc)<d:
        k=max((k for k in range(4) if alloc[k]<sizes[k]),key=lambda k:(F(d*sizes[k],N)-alloc[k],k));alloc[k]+=1
    while sum(alloc)>d:
        k=min((k for k in range(4) if alloc[k]>1),key=lambda k:(F(d*sizes[k],N)-alloc[k],k));alloc[k]-=1
    four=strat(groups,alloc)
    return uniform,two,oracle,four,alloc

def ceiling(sizes,H,a,N):
    A=sum((1+h)*H[h]*(1-a[h]) for h in (0,1))
    B=sum(F(H[h]*max(sizes[2*h:2*h+2]),(1+h)*min(sizes[2*h:2*h+2])) for h in (0,1))
    q=A*B
    u=math.isqrt((q.numerator-1)//q.denominator) if q>0 else 0
    return min(N,u)

def selftest():
    cases=0
    for sizes in ([1,2,2,3],[2,2,1,3],[3,2,2,1]):
        for a in ([F(0),F(1)],[F(9,10),F(7,8)],[F(1,3),F(2,3)]):
            rule=Rule(list(sizes),a)
            for seen in itertools.product(*(range(n+1) for n in sizes)):
                for flips in itertools.product(*(range(n+1) for n in seen)):
                    loose,tight=rule.bounds(seen,flips)
                    def objective(z):
                        return sum((1+h)*(sum(F(z[j]*(sizes[j]-z[j]),sizes[j]) for j in (2*h,2*h+1))-a[h]*F((z[2*h]+z[2*h+1])*(sum(sizes[2*h:2*h+2])-z[2*h]-z[2*h+1]),sum(sizes[2*h:2*h+2]))) for h in (0,1))
                    exact=min(objective(z) for z in itertools.product(*(range(f,f+n-s+1) for f,n,s in zip(flips,sizes,seen))))
                    req(F(tight,rule.scale)==exact and loose<=tight,'Synthetic corner mismatch');cases+=1
    print('[PASS] Independent synthetic exact comparisons:',cases,flush=True)
    return cases

def freeze(work,out):
    import numpy as np
    out.mkdir(parents=True,exist_ok=False); (out/'old').mkdir()
    manifest=read(work/'nested_checkpoint_manifest.json'); align=read(work/'request_alignment_v2.json'); source=read(work/'source_manifest.json')
    req(source['Revision']==REV and source['SHA256'].lower()==SOURCE_HASH,'Unexpected source identity')
    req(align['checkpoint_task_files']==24 and align['matched_checkpoint_rows']==53304 and align['common_prediction_subsets_verified'] and align['all_have_consistent_length_convention'] and not align['held_out_outcome_statistics_calculated'],'Alignment gate missing')
    registry={(r['size'],r['seed'],r['role']):r for r in manifest};req(len(registry)==len(manifest)==12,'Unexpected registry')
    panels=[]
    for size in SIZES:
        for seed in SEEDS:
            old,new=[registry[size,seed,r] for r in ('midpoint','final')]
            req((old['step'],new['step'])==STEPS[size],'Unexpected checkpoints')
            for task in TASKS:
                panel=f"results_dclm_{size}_{seed}_{old['step']}_{new['step']}_{task}.csv"
                rows=checkpoint(old,task); ids=sorted(rows)
                # Match the previously verified ID subset (doc_id, serialized native_id).
                ar=[r for r in align['reports'] if (r['size'],r['seed'],r['step'],r['task'])==(size,seed,old['step'],task)]
                req(len(ar)==1 and digest_ids([r['meta'][:2] for r in rows.values()])==ar[0]['prediction_subset_sha256'],'Old ID digest mismatch')
                data=[rows[i] for i in ids]; f=out/'old'/(panel+'.json');write(f,data)
                parts,reason=partition([r['hit'] for r in data],[r['gap'] for r in data])
                partition_spec=None if parts is None else {'cell_sizes':parts[1],'stratum_sizes':parts[2],'allocations':parts[3],'a':[str(x) for x in parts[4]],'median_cuts':parts[5],'cell_assignment_sha256':hashlib.sha256(bytes(parts[0])).hexdigest()}
                panels.append(dict(panel=panel,size=size,seed=seed,task=task,old=old,new=new,old_file=str(f.resolve()),old_sha256=sha(f),partition=partition_spec,unsupported_reason=reason))
    for name in ('source_manifest.json','nested_checkpoint_manifest.json','pairing_verification.json','request_alignment_v2.json'):
        (out/name).write_bytes((work/name).read_bytes())
    (out/'run_s9c.py').write_bytes(Path(__file__).read_bytes())
    p=dict(protocol='S9C-v1',revision=REV,source_sha256=SOURCE_HASH,code_sha256=sha(out/'run_s9c.py'),python=sys.version,numpy=np.__version__,panels=panels,orders=20,target=.9,macro_min=.15,increment_min=.10,checkpoint_amendment='Common steps across seeds; selected before new outcomes.',provenance_limit='Pinned requests, IDs, labels, task hashes and continuation lengths align; ordered text not recoverable independently from predictions. Conditional on upstream mapping.',scope='Archived raw cloze correctness, no causal or deployment claim. Repeated orders are dependent. Exact rational strict joint exclusion only; no loss guard in certificate.',tie='Use stored predicted index if it is a maximizer; report ties.',unsupported='Charge N, no exclusion, retain panel; incomplete validation.',pilot='ceil(d/5), minimum-norm least squares on paid prefix, remainder conditional variance; secondary.',order='SHA256(panel filename|native_id string|S9A-v1[-j]), digest then row ID',input_sha256={n:sha(out/n) for n in ('source_manifest.json','nested_checkpoint_manifest.json','pairing_verification.json','request_alignment_v2.json')})
    write(out/'protocol.json',p); (out/'PROTOCOL_SHA256.txt').write_text(sha(out/'protocol.json')+'\n')
    print('[FROZEN]',sha(out/'protocol.json'),flush=True)

# The custodian does not return any later outcomes until explicitly requested.
def custodian(out,index):
    p=read(out/'protocol.json'); panel=p['panels'][index]; old=read(panel['old_file']); new=checkpoint(panel['new'],panel['task'])
    req(set(new)=={r['id'] for r in old},'New ID mismatch')
    req(all(new[r['id']]['meta']==r['meta'] for r in old),'New metadata mismatch')
    print('READY',flush=True)
    for line in sys.stdin:
        cmd=json.loads(line)
        if cmd=='census':
            print(json.dumps({'new':[new[r['id']]['hit'] for r in old],'ties':sum(r['tie'] for r in new.values())}),flush=True);return
        req(type(cmd)==int and 0<=cmd<len(old),'Invalid reveal request')
        print(new[old[cmd]['id']]['hit'],flush=True)

def run_panel(out,index,panel):
    import numpy as np
    req(sha(panel['old_file'])==panel['old_sha256'],'Frozen old rows changed')
    rows=read(panel['old_file']); ids=[r['id'] for r in rows]; old=[r['hit'] for r in rows]; conf=[r['gap'] for r in rows];N=len(old);d=N//2
    parts,reason=partition(old,conf); result=dict(panel=panel['panel'],size=panel['size'],seed=panel['seed'],task=panel['task'],N=N,old_ties=sum(r['tie'] for r in rows),status='eligible' if parts else 'unsupported',reason=reason,orders=[])
    if not parts:
        result.update(macro_joint=0,macro_separate=0,increment=0,false_exclusions=0);return result
    bins,sizes,H,m,a,cuts=parts
    req(panel['partition']['cell_assignment_sha256']==hashlib.sha256(bytes(bins)).hexdigest(),'Frozen cell assignments changed')
    rule=Rule(sizes,a);max_saved=ceiling(sizes,H,a,N)
    child=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'custodian',str(out),str(index)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def ask(value):
        child.stdin.write(json.dumps(value)+'\n');child.stdin.flush();s=child.stdout.readline();req(bool(s),'Custodian failed');return json.loads(s)
    t0=time.perf_counter();perms=[]
    try:
        req(child.stdout.readline().strip()=='READY','Custodian validation failed')
        for j in range(20):
            seed='S9A-v1' if j==0 else f'S9A-v1-{j}'
            perm=sorted(range(N),key=lambda i:(hashlib.sha256((panel['panel']+'|'+ids[i]+'|'+seed).encode()).digest(),ids[i]));perms.append(perm)
            seen=[0]*4;flips=[0]*4;ends=[None,None];checks=0
            # Include prefix zero for completeness.
            for pos in range(N+1):
                if pos:
                    i=perm[pos-1];hit=ask(i);req(hit in (0,1),'Invalid revealed label');k=bins[i];seen[k]+=1;flips[k]+=int(hit!=old[i])
                vals=rule.bounds(seen,flips);checks+=1
                for b in (0,1):
                    if ends[b] is None and vals[b]>0:ends[b]=pos
                if all(v is not None for v in ends):break
            result['orders'].append(dict(order=j,separate=N if ends[0] is None else ends[0],joint=N if ends[1] is None else ends[1],separate_excludes=ends[0] is not None,joint_excludes=ends[1] is not None,prefix_checks=checks))
        # Commit decisions before requesting full outcomes for the independent census.
        write(out/f'prefix_decisions_{index:02}.json',result)
        full=ask('census');new=full['new'];req(child.wait()==0,'Custodian exit failed')
    finally:
        if child.poll() is None:child.kill();child.wait()
    uniform,two,oracle,four,alloc=census(old,new,bins,sizes,H,m)
    truth=oracle[0]>F(9,10)*two[0]
    fullflips=[sum(int(x!=y) for x,y,k in zip(old,new,bins) if k==j) for j in range(4)]
    v=rule.bounds(sizes,fullflips);req(v[0]==v[1] and (v[1]>0)==truth,'Independent census disagreement')
    false=0; X0=np.array(conf,dtype=float); sd=X0.std();z=(X0-X0.mean())/sd if sd else np.zeros(N);h=np.array(old);X=np.column_stack((np.ones(N),h,z,h*z));Y=np.column_stack((np.array(new)-h,h*(1-np.array(new))));p=(d+4)//5
    for row,perm in zip(result['orders'],perms):
        false+=int(row['separate_excludes'] and not truth)+int(row['joint_excludes'] and not truth)
        req(row['joint']<=row['separate'] and N-row['joint']<=max_saved,'Stopping/lower-bound violation')
        req(row['joint_excludes']==truth and row['separate_excludes']==truth,'Census decision mismatch')
        # Verify first stopping boundary and predecessor using exact counts from census.
        for b,name in enumerate(('separate','joint')):
            end=row[name]
            for pos in sorted({max(0,end-1),end}):
                s=[0]*4;f=[0]*4
                for i in perm[:pos]:s[bins[i]]+=1;f[bins[i]]+=int(old[i]!=new[i])
                g=rule.bounds(s,f)[b]
                if pos<end:req(g<=0,'Earlier exclusion missed')
                elif row[name+'_excludes']:req(g>0,'Invalid boundary')
                else:req(g<=0,'Unresolved census mismatch')
        pilot=perm[:p];rest=perm[p:];coef=np.linalg.lstsq(X[pilot],Y[pilot],rcond=None)[0];res=Y[rest]-X[rest]@coef
        fac=((N-p)/N)**2*(1/(d-p)-1/(N-p)); vv=fac*np.var(res,axis=0,ddof=1)
        row['pilot_J_L']=[float(vv.sum()),float(vv[1])]
        paid=perm[p:d]
        estimate=(Y[pilot].sum(axis=0)+(N-p)*(np.mean(X[rest]@coef,axis=0)+np.mean(Y[paid]-X[paid]@coef,axis=0)))/N
        row['pilot_estimate_D_L']=list(map(float,estimate))
    result.update(status='excluded' if truth else 'unresolved',new_ties=full['ties'],gains=sum(a==0 and b==1 for a,b in zip(old,new)),losses=sum(a==1 and b==0 for a,b in zip(old,new)),cell_sizes=sizes,alloc_two=m,alloc_four=alloc,coefficients=[str(x) for x in a],median_cuts=cuts,uniform_J_L=list(map(float,uniform)),two_J_L=list(map(float,two)),oracle_J_L=list(map(float,oracle)),four_J_L=list(map(float,four)),zero_comparator=two[0]==0,oracle_loss_guard=oracle[1]<=two[1],max_saved_bound=max_saved,minimum_revealed_bound=N-max_saved,false_exclusions=false,macro_joint=statistics.mean(1-r['joint']/N for r in result['orders']),macro_separate=statistics.mean(1-r['separate']/N for r in result['orders']),wall_seconds=time.perf_counter()-t0)
    result['increment']=result['macro_joint']-result['macro_separate'];write(out/f'paired_{index:02}.json',[dict(id=i,old=a,new=b,old_gap=c,cell=k) for i,a,b,c,k in zip(ids,old,new,conf,bins)])
    return result

def run(out):
    p=read(out/'protocol.json');req(sha(out/'protocol.json')==(out/'PROTOCOL_SHA256.txt').read_text().strip(),'Protocol changed');req(sha(Path(__file__))==p['code_sha256'],'Code changed')
    for n,h in p['input_sha256'].items():req(sha(out/n)==h,'Input manifest changed')
    req(not (out/'RUN_STARTED').exists(),'Run already started; preserve original evidence')
    (out/'RUN_STARTED').write_text('Outcome access begins after protocol freeze.\n')
    results=[]
    for i,panel in enumerate(p['panels']):
        r=run_panel(out,i,panel);results.append(r);write(out/f'panel_{i:02}.json',r)
        print(f"[{i+1:02}/12] {r['panel']} {r['status']} joint={r['macro_joint']:.2%} separate={r['macro_separate']:.2%} incremental={r['increment']:.2%}",flush=True)
    avg=lambda key,rs:statistics.mean(r[key] for r in rs)
    margins={v:avg('increment',[r for r in results if r[k]==v]) for k,vs in [('task',TASKS),('size',SIZES)] for v in vs}
    joint=avg('macro_joint',results);separate=avg('macro_separate',results);delta=avg('increment',results);false=sum(r['false_exclusions'] for r in results);valid=sum(r['status']!='unsupported' for r in results)
    def exact_macro(r,name):
        return sum((F(r['N']-o[name],r['N']) for o in r['orders']),F(0))/20
    exact_joint=sum((exact_macro(r,'joint') for r in results),F(0))/12
    exact_delta=sum((exact_macro(r,'joint')-exact_macro(r,'separate') for r in results),F(0))/12
    exact_margins=[sum((exact_macro(r,'joint')-exact_macro(r,'separate') for r in results if r[k]==v),F(0)) for k,vs in [('task',TASKS),('size',SIZES)] for v in vs]
    gates=dict(all_12_valid=valid==12,zero_false_exclusions=false==0,macro_15_percent=exact_joint>=F(15,100),increment_10_points=exact_delta>=F(10,100),positive_marginals=all(v>0 for v in exact_margins))
    summary=dict(panels=12,valid=valid,rows=sum(r['N'] for r in results),planned_orders=240,executed_orders=sum(len(r['orders']) for r in results),false_exclusions=false,macro_joint=joint,macro_separate=separate,increment=delta,marginal_increment=margins,final_exclusions=sum(r['status']=='excluded' for r in results),half_or_earlier=sum(o['joint_excludes'] and o['joint']<=r['N']//2 for r in results for o in r['orders']),gates=gates,decision='PASS_BOUNDED_AUDIT' if all(gates.values()) else 'REVISE_OR_INCOMPLETE',scope=p['scope'],provenance_limit=p['provenance_limit'])
    write(out/'summary.json',summary);print(json.dumps(summary,indent=2),flush=True)
    hashes=[f'{sha(f)}  {f.relative_to(out).as_posix()}' for f in sorted(out.rglob('*')) if f.is_file() and f.name!='SHA256SUMS.txt'];(out/'SHA256SUMS.txt').write_text('\n'.join(hashes)+'\n')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':selftest()
    elif mode=='freeze':freeze(Path(sys.argv[2]),Path(sys.argv[3]))
    elif mode=='run':run(Path(sys.argv[2]))
    elif mode=='custodian':custodian(Path(sys.argv[2]),int(sys.argv[3]))
    else:raise RuntimeError('Unknown mode')
