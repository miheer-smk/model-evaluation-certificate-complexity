"""Read-only replay and finite-panel bounds. Python 3.10+, standard library only.
Run python replay.py PATH_TO_INPUT_ZIPS PATH_TO_results_CSV_DIRECTORY
Writes aggregate JSON on stdout. Do not disable assertions. No code from ZIPs runs.
"""
import csv,io,hashlib,zipfile,json,re,math,sys,statistics as st
from itertools import product,combinations
from pathlib import Path
from collections import Counter,defaultdict
if not __debug__:raise RuntimeError("Run without -O")
def sha(x):return hashlib.sha256(x).hexdigest()
def archive(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert not z.testzip()
 assert len(set(z.namelist()))==len(z.namelist())
 return {k:z.read(k) for k in z.namelist()}
def readzip(root,pat,digest):
 f,=root.glob(pat);b=f.read_bytes();assert sha(b)==digest
 return archive(b)
def get(a,p):return json.loads(a[p+'.json'].decode('utf-8-sig'))
def sub(a,k):return archive(next(v for name,v in a.items() if k in name and name.endswith('.zip')))
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline='')))
def verify(a):
 if 'SHA256SUMS.txt' in a:
  return sum(assertsha(a,p,h) for h,p in (s.split() for s in a['SHA256SUMS.txt'].decode('utf-8-sig').splitlines() if s))
 return sum(assertsha(a,x['File'],x['SHA256']) for x in rows(a['SHA256_manifest.csv']))
def assertsha(a,p,h):
 assert sha(a[p])==h.lower(),p
 return 1
def eq(a,b):assert math.isclose(a,b,abs_tol=1e-11,rel_tol=0),(a,b)
def tr(a,b):return (b-a,a*(1-b))
def variance(x):return [st.variance(v) for v in zip(*x)]
def design(N,d,n,m):
 return 1/n-1/N,1/m-1/n,1/d-1/N
def evaluate(N,d,cp,Y,U):
 T=sum(Y);R=sum(U)/T;pool=[]
 for n in range(2,N+1):
  for m in range(1,n):
   if n*cp+m>d:continue
   a,b,c=design(N,d,n,m)
   pool.append(dict(n=n,m=m,V=(a+b*R)/c,L=a*Y[1]+b*U[1],limit=(.9*c-a)/b))
 return dict(count=len(pool),residual_ratio=R,minimum=min(pool,key=lambda x:x['V']),best_hurdle=max(pool,key=lambda x:x['limit']),wins=sum(x['V']<=.9 and x['L']<=(1/d-1/N)*Y[1] for x in pool))
def cap(N,d,R,Rloss=None,h=.9):
 # Maximum incremental proxy price in direct units, with m<n. Enumerate n.
 # For each n the smallest m meeting all bounds maximizes (d-m)/n.
 best=None
 for n in range(d+1,N+1):
  need=[1]
  for rr,scale in [(R,h),(Rloss,1)]:
   if rr is None:continue
   slack=scale*(1/d-1/N)-(1/n-1/N)
   if slack<0 or (slack==0 and rr>0):need.append(N+1)
   elif rr>0:need.append(math.ceil(rr/(slack+rr/n)-1e-10))
  m=max(need)
  if m>=n or m>d:continue
  v=(d-m)/n
  if best is None or v>best[0]:best=(v,n,m)
 return best
def audit_s7(s7,s8):
 failed={}
 for k,key in [('B',None),('C','integer_only'),('C','final_line'),('D','gold')]:
  z=sub(s7,'S7'+k+'-');t=get(z,'per_example');assert len(t)==32
  a=[x[key] if key else x for x in t]
  failed[k+('/'+key if key else '')]=[sum(x.get('correct',x.get('gold_correct')) for x in a),sum(x.get('cap',x.get('hit_cap')) for x in a)]
 z=sub(s7,'S7E-');p=get(z,'development_panel');t=get(z,'summary')
 A,B=[get(z,k+'_records') for k in ('original','edited')]
 assert len(A)==len(B)==len(p)==len({x['expression'] for x in p})==64 and set(Counter(x['family'] for x in p).values())=={16}
 times=[];ys=[];patterns=[];ties=[];gold=[];effects=[]
 for i,(x,a,b) in enumerate(zip(p,A,B)):
  assert i==x['id']==a['id']==b['id']
  u,op,w=x['expression'].split();u,w=int(u),int(w)
  assert {'+':u+w,'*':u*w,'/':u/w}[op]==x['answer']
  assert all(len(v)==4 for v in [x['views'],a['mcq'],b['mcq']])
  trip=[]
  for j,v in enumerate(x['views']):
   for position,opt in enumerate(v['options']):
    l,o=opt.split('. ');trip.append((position,l,int(o)))
    assert (l==v['target'])==(int(o)==x['answer'])
   assert sorted(o[1] for o in trip[-4:])==list("ABCD")
   assert len(set(o[2] for o in trip[-4:]))==4
   for row in a,b:
    r=row['mcq'][j];q=r['scores'];assert len(q)==4 and all(map(math.isfinite,q))
    ix='ABCD'.index(v['target']);assert ix==r['target']
    assert r['tie']==(q.count(max(q))>1)
    assert r['correct']==(q[ix]==max(q) and not r['tie'])
  assert len(set(o[2] for o in trip))==4
  for j,k in combinations(range(3),2):assert len(set((r[j],r[k]) for r in trip))==16
  direct=[]
  for row in a,b:
   g=row['gold'];v=int(g['raw']) if re.fullmatch(r'[+-]?\d+',g['raw']) else None
   assert g['parsed']==v and g['valid']==(v is not None) and not g['cap'] and g['tokens']<16
   assert g['correct']==(v==x['answer'])
   direct.append(int(v==x['answer']))
  gold.append(direct);ys.append(tr(*direct))
  if a['gold']['raw']!=b['gold']['raw'] or not a['gold']['valid']:effects.append([i,x['expression'],x['answer'],a['gold']['raw'],b['gold']['raw']])
  patterns.append(tuple((int(r['correct']),int(s['correct'])) for r,s in zip(a['mcq'],b['mcq'])))
  times.append([a['gold']['seconds']+b['gold']['seconds']]+[u['seconds']+v['seconds'] for u,v in zip(a['mcq'],b['mcq'])])
 assert all(s>0 for r in times for s in r)
 direct=[sum(x) for x in zip(*gold)];mcq=[sum(r[k] for row in patterns for r in row) for k in (0,1)]
 assert direct==[57,58] and mcq==[108,107] and ys.count((1,0))==1 and ys.count((-1,1))==0
 T=variance(ys);t0=st.mean(v[0] for v in times)
 eq(t0,t['paired_cost_seconds']['direct'])
 data=dict(earlier_correct_cap=failed,direct=direct,valid=[sum(r['gold']['valid'] for r in rs) for rs in [A,B]],mcq=mcq,ties=[sum(v['tie'] for r in rs for v in r['mcq']) for rs in [A,B]],gains=1,losses=0,exceptional_direct_rows=effects,paired_seconds=t0,outcome_variances=T,subsets={})
 event=ys.index((1,0))
 for size in range(1,5):
  for indices in combinations(range(4),size):
   cells=[tuple(row[i] for i in indices) for row in patterns]
   f=[tuple(.5*st.mean(v) for v in zip(*(tr(*pair) for pair in row))) for row in cells]
   U=variance([(y[0]-g[0],y[1]-g[1]) for y,g in zip(ys,f)])
   cost=[sum(row[i+1] for i in indices) for row in times];cp=st.mean(cost)/t0
   k=cells.count(cells[event]);R=64*(k-1)/(63*k)
   oracle=evaluate(64,32,cp,T,[R*sum(T),0])
   observed=evaluate(64,32,cp,T,U)
   name=''.join(str(i+1) for i in indices)
   data['subsets'][name]=dict(cost_ratio=cp,mean_s=st.mean(cost),cost_ratio_without_initial_item=sum(cost[1:])/sum(row[0] for row in times[1:]),median_ratio=st.median(cost)/st.median(v[0] for v in times),k=k,empirical_oracle_R=R,oracle_J_rel_min=oracle['minimum']['V'],oracle_price10=cap(64,32,R),fixed_min=observed['minimum']['V'],fixed_R=observed['residual_ratio'])
   if name in ('1','1234'):
    label='one_view' if size==1 else 'four_view';base=get(s8,'boundary_results')['cases'][label]
    eq(cp,base['cost_ratio']);eq(observed['residual_ratio'],base['joint_residual_ratio'])
    eq(observed['minimum']['V'],base['retrospective_minimum']['joint_relative_variance'])
    assert observed['count']==base['feasible_count'] and observed['wins']==0
    eq(observed['best_hurdle']['limit'],base['maximum_threshold']['ratio_threshold_10pct'])
    if size==1:eq(observed['best_hurdle']['V'],t['one_view_analysis']['allocation']['joint_variance_relative_to_direct'])
    data[label]=observed
 return data
def scatter(n,g,l):
 # Sum of squared deviations of (net,loss) or loss alone.
 return (g+2*l-((g-l)**2+l*l)/n, l-l*l/n)
def bounds(cells):
 N=sum(c[0] for c in cells);g=sum(c[1] for c in cells);l=sum(c[2] for c in cells)
 total=scatter(N,g,l);w=list(map(sum,zip(*(scatter(*c) for c in cells))))
 return [x/y if y>0 else None for x,y in zip(w,total)]
def dominance(cells,counts,d,h=.9):
 # Census of X is free. Compete against a direct proportional SRS stratified on old hits.
 # Returns minimum difference in rescaled SS over all completions, in each Y0 group.
 N=sum(cells.values());K=sum(n for (a,_),n in cells.items() if a)
 d1=(2*d*K+N)//(2*N);C=1/d-1/N
 ans=0;amax=0
 for k,H,dh in [(0,N-K,d-d1),(1,K,d1)]:
  a=h*(H/N)**2*(1/dh-1/H)*(N-1)/(C*(H-1));amax=max(amax,a)
  assert 0<=a<=1
  parts=[(n,flip,n-seen) for ((old,_),n),(seen,flip) in zip(cells.items(),counts) if old==k]
  gaps=[]
  for bits in product((0,1),repeat=len(parts)):
   g=[(n,r+u*b) for b,(n,r,u) in zip(bits,parts)]
   total=sum(r for n,r in g)
   gaps.append((1+k)*(sum(r*(n-r)/n for n,r in g)-a*(total*(H-total)/H)))
  ans+=min(gaps)
 return ans,amax
def early(cells,counts):
 # Old-correct and old-incorrect split is known in this archive example.
 # Missing events in each cell are either all flips or none at a vertex.
 minimum=1
 for vertex in product((0,1),repeat=len(cells)):
  rows=[]
  for ((old,flag),n),(known,both),bit in zip(cells.items(),counts,vertex):
   nf=both+bit*(n-known);rows.append((n,nf*(1-old),nf*old))
  r=bounds(rows)[0]
  if r is None:return 0 # conservative convention for zero variation
  minimum=min(minimum,r)
 return minimum
def external(z,raw):
 reports={r['file']:r for r in get(z,'panel_results')}
 assert len(reports)==36
 out=[];norm=Counter()
 for source in get(z,'source_inventory'):
  f=source['file'];p=reports[f];b=(raw/f).read_bytes()
  if sha(b)!=source['sha256']:b=b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n');norm['CRLF']+=1
  assert sha(b)==source['sha256'] and len(b)==source['bytes']
  rr=rows(b);N=len(rr);d=N//2
  o=[int(r['old_correct']) for r in rr];y=[int(r['new_correct']) for r in rr]
  assert set(o+y)=={0,1}
  g=l=0
  for a,b,r in zip(o,y,rr):
   inc,dec=(1-a)*b,a*(1-b)
   assert (inc,dec)==(int(r['positive_flip']),int(r['negative_flip']))
   g+=inc;l+=dec
  assert (N,g,l,sum(o)-l,N-sum(o)-g)==tuple(p[k] for k in ['total_rows','gains','losses','stable_correct','stable_wrong'])
  for v,k in [(100*(g-l)/N,'net_change_pp'),(100*(g+l)/N,'churn_percent'),(100*l/sum(o),'conditional_loss_percent')]:eq(v,p[k])
  old_conf=[float(r['conf_old']) for r in rr];assert all(map(math.isfinite,old_conf))
  mids=[st.median([s for s,a in zip(old_conf,o) if a==k]) for k in (0,1)]
  x=[(a,int(s>mids[a])) for s,a in zip(old_conf,o)]
  freq=Counter(x);assert len(freq)==4
  cell_info=[]
  for key,n in freq.items():
   flips=sum(a!=b and t==key for a,b,t in zip(o,y,x))
   cell_info.append((n,flips*(1-key[0]),flips*key[0]))
  R,RL=bounds(cell_info)
  # Sensitivity at hypothetical incremental costs. Any of n=d+1,...,N allowed.
  joint=cap(N,d,R);both=cap(N,d,R,RL)
  # Fixed simulated proxy census. Look only at known pilot outcomes to bound
  # all possible remaining completions. Each outcome is revealed in hash order.
  order=sorted(range(N),key=lambda i:sha((f+'|'+str(i)+'|S9A-v1').encode()))
  lower=[];dom=[]
  for frac in [.25,.5,.75,1]:
   idx=order[:int(frac*N)]
   sums=Counter(x[i] for i in idx);changed=Counter(x[i] for i in idx if o[i]!=y[i])
   dom.append(dominance(freq,[(sums[k],changed[k]) for k in freq],d)[0])
   lower.append(early(freq,[(sums[k],changed[k]) for k in freq]))
  # Binary search is an offline shortcut. A live audit would reveal rows in order.
  stop=N
  if dom[-1]>1e-9:
   low,high=0,N
   while high-low>1:
    mid=(low+high)//2;ind=order[:mid]
    sums=Counter(x[i] for i in ind);changed=Counter(x[i] for i in ind if o[i]!=y[i])
    val=dominance(freq,[(sums[k],changed[k]) for k in freq],d)[0]
    if val>1e-9:high=mid
    else:low=mid
   stop=high
  eq(lower[-1],R)
  # Comparable cost under the *same* old-correct cache. Simple proportional stratification.
  h1=sum(o);h0=N-h1;b1=(2*d*h1+N)//(2*N);b0=d-b1
  st_var=lambda h,m,k: (h/N)**2*(1/m-1/h)*k*(h-k)/(h*(h-1))
  direct=(1/d-1/N)*scatter(N,g,l)[0]/(N-1)
  strat=(st_var(h0,b0,g)+2*st_var(h1,b1,l))/direct
  directL=(1/d-1/N)*scatter(N,g,l)[1]/(N-1)
  relL=RL*directL/st_var(h1,b1,l)
  mainR=R/strat
  eq(dom[-1]/scatter(N,g,l)[0],R-.9*strat)
  assert all(t<=v+1e-9 for t,v in zip(dom,dom[1:]))
  out.append(dict(reveal_to_rule_out_or_full=stop,free_L_vs_strat=relL,free_vs_strat=mainR,dom=dom,panel=f[8:-4],N=N,g=g,l=l,net=100*(g-l)/N,churn=100*(g+l)/N,old_hits=h1,R=R,Rloss=RL,max_price_joint=joint,max_price_both=both,lower=lower,strat_rel=strat))
 assert len(out)==36
 summary=dict(total=sum(p['N'] for p in out),gains=sum(p['g'] for p in out),losses=sum(p['l'] for p in out),two_way=sum(p['g']>0 and p['l']>0 for p in out),improving=sum(p['net']>0 for p in out),cutoffs={str(c):sum(abs(p['net'])<=c and p['churn']>=10 for p in out) for c in (1,2,3)},reconstructed_crlf=norm['CRLF'],joint_median=st.median(p['R'] for p in out),loss_median=st.median(p['Rloss'] for p in out),strat_median=st.median(p['strat_rel'] for p in out),strat_wins=sum(p['strat_rel']<=.90 for p in out))
 summary.update(revealed=sum(p['reveal_to_rule_out_or_full'] for p in out),macro_saved=st.mean(1-p['reveal_to_rule_out_or_full']/p['N'] for p in out),both_possible_vs_strat=sum(p['free_vs_strat']<=.90 and p['free_L_vs_strat']<=1 for p in out),robust_exclusions=[sum(p['dom'][i]>1e-9 for p in out) for i in range(4)],free_vs_strat_median=st.median(p['free_vs_strat'] for p in out))
 for price in (0,.01,.05,.10,.25):
  def allowed(p,k):return p[k] is not None and p[k][0]>=price
  summary[str(price)]={'possible_joint':sum(allowed(p,'max_price_joint') for p in out),'possible_both':sum(allowed(p,'max_price_both') for p in out),'joint_excluded_by_reveal':[sum((v:=cap(p['N'],p['N']//2,p['lower'][i])) is None or v[0]<price for p in out) for i in range(4)]}
 return dict(summary=summary,panels=out)
def main():
 root=Path(sys.argv[1])
 s9=readzip(root,'*S9A*zip','815cd27be5b73b9732060743de27d8f68c3401b80c102fb4c9ebe02912d4c5d1')
 s8=readzip(root,'*Paper1_S8_Protocol*zip','b3ceb44be840cb0c356e53cf0c03d4bbb14ea31f3470f1b7453b2db1877c6d7f')
 s7=sub(s9,'S7-Consolidated');s8d=sub(s9,'S8D-')
 report={'manifests':[verify(q) for q in (s9,s7,sub(s7,'S7A-'),s8,s8d)],'s7':audit_s7(s7,s8)}
 if len(sys.argv)>2:report['external']=external(s8d,Path(sys.argv[2]))
 print(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
