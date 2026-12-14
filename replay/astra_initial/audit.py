"""Independent offline calculations for SELF-EDIT Paper 1. Python >=3.10, NumPy 2.x.
Inputs are archives, never imported. Output contains aggregate statistics only.
Run with -h for parameters. Do not use python -O. Restricted to the audited files.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations,permutations,product
import zipfile,json,hashlib,argparse,sys,math,re,io
import numpy as np
if not __debug__: raise RuntimeError('Assertions must be enabled')
ap=argparse.ArgumentParser()
ap.add_argument('directory',type=Path,help='directory with the three original input ZIPs')
ap.add_argument('--extras',type=Path,help='optional directory with the three supplemental archives')
arg=ap.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(pat,folder=arg.directory):
 files=list(folder.glob(pat))
 if len(files)!=1: raise ValueError('Supply exactly one '+pat)
 f=files[0]
 h=sha(f.read_bytes())
 z=zipfile.ZipFile(f)
 names={x.replace(chr(92),'/'):x for x in z.namelist() if not x.endswith('/')}
 assert len(names)==len([x for x in z.namelist() if not x.endswith('/')])
 return h,lambda k:z.read(names[k]),set(names)
h,read,names=load('*Paper1*Astra*Review*zip')
assert h=='82d264f4394ca8cab9b51728ed4366abdd0cdd30e4128e55417ec9ffa5370a9c'
def j(n):return json.loads(read(n+'.json'))
def zdata(n):return np.load(io.BytesIO(read(n+'.npz')),allow_pickle=False)
def close(a,b):np.testing.assert_allclose(a,b,atol=2e-11,rtol=0)
src=j('SOURCE_MANIFEST')
incl=[item for x in src for item in x['included']]
for x in incl:assert sha(read(x['path']))==x['sha256']
assert {x['path'] for x in incl}==names-{'SOURCE_MANIFEST.json','00_READ_FIRST.md'}
res={'package_sha256':h,'members_checked':len(incl)}
for d in ['P1-N4H','P1-N5','P1-N6','P1-N7','Stage20A3','Stage20A4']:
 s=j(d+'/summary')
 assert sha(read(next(x for x in names if x.startswith(d+'/') and x.endswith('.py'))))==s['source_sha256']
 assert sha(read(d+('/analysis_plan.json' if d[0]=='P' else '/evaluation_plan.json')))==s.get('plan_sha256',s.get('evaluation_plan_sha256'))
for d in ['P1-S3','P1-S4']:
 for f,v in j(d+'/manifest').items():assert sha(read(d+'/'+f))==v
for f,v in j('P1-S2/P1-S2_manifest')['files'].items():assert sha(read('P1-S2/'+f))==v['sha256']
for d in ['Stage17A','Stage18B']:
 h,r,ns=load('*'+d+'*Evidence29.zip')
 assert h==next(x['sha256'] for x in src if d in x['source'])
 manifest=json.loads(r('manifest.json'))
 assert ns==set(manifest)|{'manifest.json'}
 for k,v in manifest.items():
  assert sha(r(k))==v
  if not k.endswith('f32'):assert r(k)==read(d+'/'+k)
 assert json.loads(r('plan.json'))['source_sha']=={'Stage17A':'62cd7131946281b1e488d089bb0231ea4b55385d15884e35647f7c0b19b9f4f8','Stage18B':'f324857910eed1ee9dcde05e53d1d9db9dbbb43a4c2ecc1b3bd523dd57839ff3'}[d]
 assert sha(r('plan.json'))==json.loads(r('release.json'))['plan_sha']
 assert r('before.json')==r('after.json')
 before,during=[json.loads(r(q+'.json')) for q in ['before','during']]
 target='parameter/model.layers.21.mlp.down_proj.weight'
 assert set(before)==set(during) and [k for k in before if before[k]!=during[k]]==[target]
 assert during[target]['sha256']==sha(bytes(1536*8960*2))
 plan=j(d+'/plan')
 margins=[]; logits=[]; t=[]; losses=[]; ids=[]
 for i,s in enumerate(plan['specs']):
  assert s.get('id',i)==i
  states=[r(f'view-{i:03}-{k}.f32') for k in ('original','ablated','restored')]
  assert states[0]==states[2] and states[0]!=states[1]
  v=np.array([np.frombuffer(b,dtype='<f4') for b in states[:2]])
  assert v.shape==(2,151936) and np.isfinite(v).all()
  y=s['order'].index(s.get('target',0)); t.append(y)
  a=v[:,s['legal']].astype(float);logits.append(a)
  margins.append(a[:,y]-np.delete(a,y,axis=1).max(1))
  losses.append(np.logaddexp.reduce(a,axis=1)-a[:,y])
  ids.append(s.get('case',s.get('group')))
 x=np.array(margins); t=np.array(t); delta=np.diff(losses,axis=1).ravel()
 ok=x>0
 def trans(o):return dict(Counter(str(int(u))+str(int(v)) for u,v in o))
 out=res[d]=dict(sha256=h,manifest=len(manifest),state_keys=len(before),restored_vectors=len(x),strict_transition=trans(ok),mean_nll_change=delta.mean(),higher_nll=sum(delta>0),lower_nll=sum(delta<0))
 assert ok.sum(0).tolist()==[j(d+'/summary')['overall']['correct'][k] for k in ['original','ablated']]
 if d=='Stage17A':
  out.update(excl_case9=delta[np.array(ids)!=9].mean(),top_changes=sum(np.diff(np.argmax(logits,axis=2),axis=1).ravel()!=0))
 else:
  out['fully_correct_groups']=[int(sum(ok[np.array(ids)==i,k].all() for i in range(24))) for k in (0,1)]
  sh=np.array(logits)[:,:,0]-np.array(logits)[:,:,1]
  shift=np.diff(sh,axis=1).ravel()
  table=j('P1-S4/replay_results')['replay']
  assert len(table['rows'])==48 and len({(q['group'],q['variant']) for q in table['rows']})==48
  pairs=[]
  for row in table['rows']:
   ii=sorted([i for i,s in enumerate(plan['specs']) if s['group']==row['group'] and s['variant']==row['variant']],key=lambda i:plan['specs'][i]['layout'])
   assert len(ii)==2 and set(t[ii])=={0,1}
   close(x[ii].T,[row['base_margins'],row['edited_margins']])
   pairs.append(x[ii])
  a=np.array(pairs); avg=a.mean(1); v=a[:,:,1]-a[:,:,0]
  co=np.column_stack((v.mean(1),(v[:,0]-v[:,1])/2))
  close(co,[[w['average_delta'],w['half_layout_contrast']] for w in table['rows']])
  close(np.sqrt((co**2).mean(0)),[table['rms_layout_average'],table['rms_layout_contrast']])
  close((avg>0).sum(0),table['averaged_margin_correct'])
  assert int(sum(v.prod(1)<0))==table['opposite_direction_count']
  # Resample source groups, keeping all variants and layouts. Descriptive only.
  gc=np.array([np.diff(ok[np.array(ids)==i].astype(float),axis=1).mean() for i in range(24)])
  w=np.random.default_rng(20261207).multinomial(24,[1/24]*24,size=20000)/24
  out.update(opposite=sum(v.prod(1)<0),rms=np.sqrt((co**2).mean(0)),avg_margin_correct=(avg>0).sum(0),avg_ties=(avg==0).sum(0),loss_pairs=avg[(avg[:,0]>0)&(avg[:,1]<=0)],avg_negative=(avg<0).sum(0),gold_counts=[ok[t==k].sum(0) for k in [0,1]],change_toward_A=sum(shift>0),mean_A_minus_B_change=shift.mean(),AB_transitions=dict(Counter(str(int(u))+','+str(int(v)) for u,v in np.sign(sh))),group_net_counts=dict(Counter(map(str,gc))),descriptive_group_interval=np.quantile(w@gc,[.025,.975]),group_shifts=[shift[np.array(ids)==i].mean() for i in range(24)])
  # Exploratory leave-one-group-out response-shift baseline, excluding all layouts of group.
  for typ in ['offset','affine']:
   fitted=np.zeros(len(shift))
   for i in range(24):
    k=np.array(ids)==i
    cols=np.c_[np.ones(len(x)),sh[:,0]] if typ=='affine' else np.ones((len(x),1))
    fitted[k]=cols[k]@np.linalg.lstsq(cols[~k],shift[~k],rcond=None)[0]
   flip=np.sign(sh[:,0])!=np.sign(sh[:,1]);fp=np.sign(sh[:,0])!=np.sign(sh[:,0]+fitted)
   out['held_group_'+typ]=dict(energy_reduction=1-np.sum((shift-fitted)**2)/np.sum(shift**2),predicted_changes=fp.sum(),caught=(fp&flip).sum(),predicted_edited_answers_correct=(np.sign(sh[:,1])==np.sign(sh[:,0]+fitted)).sum(),actual_changes=flip.sum())
  out['mean_margin_transitions']={str(k):v for k,v in Counter(map(tuple,np.sign(avg).astype(int).tolist())).items()}
  # How much of the raw shift energy can one constant A-over-B offset explain?
  out['constant_offset_energy_fraction']=shift.mean()**2/(shift@shift/len(shift))
for d in ['Stage20A3','Stage20A4']:
 qn=j(d+'/evaluation_plan')['questions'];both=[];rep=[];correct=[];valid=[]
 for q in qn:
  a,b=[j(d+'/'+role+'/'+q['id']) for role in ['original','edited']]
  assert a['input_token_ids']==b['input_token_ids']
  both.append(a['generated_token_ids']==b['generated_token_ids'])
  tmp=[]
  for row in [a,b]:
   ids=row['generated_token_ids'];txt=row['generated_text']
   assert len(ids)==row['generated_tokens'] and row['expected_answer']==q['answer']
   if d.endswith('3'):
    assert '</think>' not in txt and len(ids)==2048 and row['budget_exhausted'] and not row['eos_reached']
    tmp.append(1-len(set(zip(ids,ids[1:],ids[2:],ids[3:])))/(len(ids)-3))
    match=None
   else:
    assert row['eos_reached']
    match=re.fullmatch(r'FINAL:\s*(-?\d+)',re.sub(r'<\|(?:im_end|endoftext)\|>','',txt).strip())
   assert bool(match)==row['format_valid'] and bool(match and int(match[1])==q['answer'])==row['correct']
  rep.append(tmp);correct.append([a['correct'],b['correct']]);valid.append([a['format_valid'],b['format_valid']])
 res[d]=dict(n=len(both),same_tokens=sum(both),valid=np.sum(valid,0),strict=np.sum(correct,0))
 if d.endswith('3'):res[d].update(repeat=np.mean(rep,0),increased=sum(np.diff(rep,axis=1).ravel()>0))
s3=j('P1-S3/summary'); base='Unblinded_audit_inputs/'
packet=read(base+'review_packet.txt')
for fn,dg in s3['input_hashes'].items():
 if not fn.endswith('.zip'):assert sha(read(('P1-S2/' if 'judgments' in fn else base)+fn))==dg
keys={d['case_id']:d for d in j(base+'private_answer_key')}
s2=j('P1-S2/P1-S2_blinded_judgments')
assert sha(packet)==s2['packet_sha256']
flags={i for row in s2['reference_answer_concerns'] for i in row['audit_ids']}
raw={}
for block in re.split(r'^={70}\r?$',packet.decode(),flags=re.M)[1:]:
 code,content=block.split('RESPONSE A:\r\n',1)
 key=code.strip().splitlines()[0]
 for role,part in zip('AB',content.split('\r\n\r\nRESPONSE B:\r\n'),strict=True):raw[key,role]=sha(part.strip().encode())
assert len(raw)==192 and len(keys)==96
cells=Counter();minus=Counter()
for row in s2['judgments']:
 k,side=row['audit_id'],row['response']
 assert raw.pop((k,side))==row['response_text_sha256']
 idx=row['judgment'],str(keys[k]['published_score_'+side]);cells[idx]+=1
 if k not in flags:minus[idx]+=1
assert not raw
for table,counts in [('matrix',cells),('excluding_reference_flagged_pairs',minus)]:
 assert all(counts[k,v]==n for k,r in s3[table].items() for v,n in r.items())
res['S3']={k:s3[k] for k in ['matrix','excluding_reference_flagged_pairs','unique_question_ids_by_benchmark']}
if arg.extras:
 hd,rd,_=load('*N4D*zip',arg.extras);hh,rh,_=load('*N4H*zip',arg.extras);hi,ri,_=load('*N4I*zip',arg.extras)
 assert hh==src[0]['sha256']
 assert hd=='04c285370d5eaffd53c478e26f6ebb6fcb612f3e83e9866da014cbf2a1d4d1b7'
 assert hi=='ce316794c87db19a03ea3742a643a40afb3180aaf8a83e8f750871bfda299a01'
 for line in ri('SHA256SUMS.txt').decode().splitlines():
  digest,file=line.split();assert sha(ri(file))==digest
 assert hd in ri('audit_sensitivity.py').decode() and hh in ri('audit_sensitivity.py').decode()
 res['extras']={'sha256':[hd,hh,hi],'sensitivity':[]}
 for i,reported in enumerate(json.loads(ri('results.json'))['results']):
  pop=j(f'P1-N4H/benchmark_summary_{i}')['population_counts'];gap=pop['01']-pop['10'];n=3822
  qrows=json.loads(rd(f'question_statistics_{i}.json'))
  num=sum(n*r['both_correct']-r['small_correct']*r['large_correct'] for r in qrows)
  lower=math.ceil(num/(n-1));miss=math.comb(pop['00']-gap,12)/math.comb(pop['00'],12)
  assert lower==reported['score_corrections_to_make_within_question_covariance_nonpositive_lower_bound'] and gap==reported['individual_score_corrections_to_tie_exact_minimum']
  close(miss,reported['probability_audit_misses_all_in_this_scenario'])
  res['extras']['sensitivity'].append(dict(tie=gap,lower=lower,miss=miss))
def R(x):return x-x.mean(1,keepdims=True)-x.mean(0,keepdims=True)+x.mean()
def fit(x):
 r=x.mean(1);c=x.mean(0);u=np.log(r/(1-r));v=np.zeros(len(c))
 def prob():return 1/(1+np.exp(-u[:,None]-v))
 for _ in range(300):
  p=prob()
  u+=np.clip((r-p.mean(1))/(p*(1-p)).mean(1),-2,2)
  p=prob()
  v+=np.clip((c-p.mean(0))/(p*(1-p)).mean(0),-2,2)
  u+=v.mean();v-=v.mean()
  p=prob()
  if max(abs(r-p.mean(1)).max(),abs(c-p.mean(0)).max())<1e-8:return p
 raise RuntimeError('Nonconvergence')
def compare(a,b):
 d=(b-a).mean(0)
 return dict(columns=len(d),B_minus_A=d.mean(),range=[min(d),max(d)],opposite=int(sum(d*d.mean()<0)),tied=int(sum(d==0)),H2=np.mean(R(a)*R(b)))
def decision(a,b,fac):
 # Exact design moments, equal cost, same fixed set of 100 questions, uniform columns.
 d=b-a;mu=d.mean()
 shared_l2=d.mean(0).var();local_l2=d.var(axis=1).mean()/len(d)
 def sign_risk(x):
  # independent question draws of one gap per item. Convolution of ternary pmfs.
  mass=np.ones(1)
  for row in x:
   mass=np.convolve(mass,np.bincount(row.astype(int)+1,minlength=3)/len(row))
  return dict(opposite=mass[len(x)+1:].sum() if mu<0 else mass[:len(x)].sum(),tie=mass[len(x)])
 def blocks(indices):
  _,groups=np.unique(fac[:,indices],axis=0,return_inverse=True)
  return [d[:,groups.ravel()==g] for g in np.unique(groups)]
 def mix(indices):
  z=blocks(indices);rs=[sign_risk(x) for x in z]
  return dict(rmse=np.sqrt(np.mean([(v.mean()-mu)**2+v.var(1).mean()/len(v) for v in z])),opposite=np.mean([y['opposite'] for y in rs]),tie=np.mean([y['tie'] for y in rs]))
 return dict(shared_sd=np.sqrt(shared_l2),independent_sd=np.sqrt(local_l2),independent=sign_risk(d),shared_order=mix([2]),shared_other_factors=mix([0,1,3]),shared_enumerator=mix([0]),shared_enumerator_and_order=mix([0,2]),paired_independent_var=local_l2,unpaired_independent_var=(a.var(1).mean()+b.var(1).mean())/len(a),gap_components=decompose(d,d,fac))
def decompose(a,b,fac):
 # Full balanced product. Projection onto every subset, remove lower orders.
 ra,rb=R(a),R(b)
 parts={};axes=['enumerator','separator','order','instruction']
 for size in range(1,5):
  for ids in combinations(range(4),size):
   _,k,counts=np.unique(fac[:,ids],axis=0,return_inverse=True,return_counts=True)
   assert np.all(counts==counts[0])
   k=k.ravel()
   aa=ra[:,np.argsort(k)].reshape(len(a),len(counts),-1).mean(2)
   bb=rb[:,np.argsort(k)].reshape(len(b),len(counts),-1).mean(2)
   parts[ids]=np.mean(aa*bb)-sum(val for key,val in parts.items() if set(key)<set(ids))
 close(sum(parts.values()),(ra*rb).mean())
 return {'*'.join(axes[i] for i in ids):v for ids,v in parts.items()}
def bootstrap(a,b,i):
 n=len(a);f=a.shape[1]
 w=np.random.default_rng(5101+i).multinomial(n,np.full(n,1/n),size=2000)/n
 # Gram matrices allow recomputing resampled format effects without dense bootstrap grids.
 def quad(x,y):return ((w@(x@y.T))*w).sum(1)/f
 def C(x,y):
  xx=x-x.mean(1,keepdims=True);yy=y-y.mean(1,keepdims=True)
  h=w@((xx*yy).mean(1))
  return h,h-quad(xx,yy)
 d=b-a
 return np.quantile(np.vstack([*C(a,b),C(d,d)[1]/(w@(d*d).mean(1)-(w@d.mean(1))**2)]),[.025,.975],axis=1).T
def holm(x):
 idx=np.argsort(x);r=np.zeros(len(x))
 r[idx]=np.minimum(1,np.maximum.accumulate(np.array(x)[idx]*np.arange(len(x),0,-1)))
 return r
ps=[];adj=[];pp=[];padj=[]
for i in range(2):
 grid=zdata(f'P1-N5/correctness_grid_{i}');a,b=[grid['model_'+m].astype(float) for m in 'ab']
 assert a.shape==b.shape==(100,3822) and np.isin([a,b],[0,1]).all()
 n5,n6,n7=[j(f'P1-N{t}/benchmark_summary_{i}') for t in (5,6,7)]
 info=j(f'P1-N7/configuration_map_{i}')
 factors=[]
 for f in info['configurations']:
  assert f['column_index']==len(factors)
  vals=[json.loads(v) for v in f['factor_values']]
  assert sha(json.dumps(vals,ensure_ascii=False,separators=(',',':')).encode())==f['identity_sha256']
  factors.append(vals[2:6])
 fac=np.array(factors)
 assert [len(set(c)) for c in fac.T]==[6,7,7,13] and len(set(map(tuple,factors)))==3822
 d=b-a
 obs=np.array([np.mean((a-a.mean(1,keepdims=True))*(b-b.mean(1,keepdims=True))),np.mean(R(a)*R(b)),np.mean(R(d)**2)/np.var(d)])
 close(obs,list(n6['observed'].values()))
 ci=bootstrap(a,b,i)
 close(ci,[x['interval'] for x in n5['question_bootstrap_95_intervals'].values()])
 tab=res[n5['benchmark']]=dict(observed=obs,boot=ci,refs=[],accuracy=[a.mean(),b.mean()])
 for k,ref in enumerate(n6['references']):
  sims=zdata(f'P1-N6/reference_samples_{i}_{k}')['samples']
  assert sims.shape==(999,3)
  p=(1+(sims>=obs).sum(0))/1000
  close(p,[x['p_upper'] for x in ref['metrics']])
  ps.extend(p);adj.extend([x['p_upper_holm'] for x in ref['metrics']])
  tab['refs'].append(dict(name=ref['reference'],mean=sims.mean(0),p=p))
 pa,pb=fit(a),fit(b)
 contrib=(R(a)*R(b)).mean(1)
 arr=zdata(f'P1-N7/robustness_arrays_{i}')
 close(arr['question_contributions'],contrib)
 close(n7['full_grid_effect']['excess_covariance'],contrib.mean()-(R(pa)*R(pb)).mean())
 trim=np.argsort(contrib)[:-10]
 def excess(k):return (R(a[k])*R(b[k])-R(pa[k])*R(pb[k])).mean()
 def loo(x,y):
  xc=x-x.mean(1,keepdims=True);yc=y-y.mean(1,keepdims=True)
  products=(xc*yc).mean(1);m=len(x)-1
  return (products.sum()-products)/m-((xc.sum(0)-xc)*(yc.sum(0)-yc)).mean(1)/(m*m)
 close(loo(a,b),arr['leave_one_out_covariance'])
 close(loo(a,b)-loo(pa,pb),arr['leave_one_out_excess_covariance'])
 tab['top10_share']=sum(np.sort(contrib)[-10:])/sum(contrib)
 tab['removed_top10']=excess(trim)
 close(tab['removed_top10'],n7['question_robustness']['top_10_removed']['excess_covariance'])
 close(tab['top10_share'],n7['question_robustness']['top_10_share_of_net_contribution'])
 score=R(a-pa)@R(b-pb).T/a.shape[1]
 strata=4*(4*a.mean(1)).astype(int)+(4*b.mean(1)).astype(int)
 blocks=[np.flatnonzero(strata==h) for h in np.unique(strata)]
 rng=np.random.default_rng(7101+i); draws=[]
 for _ in range(999):
  t=np.arange(len(a))
  for g in blocks:t[g]=rng.permutation(g)
  draws.append(score[np.arange(len(t)),t].mean())
 close(draws,arr['profile_permutation_samples'])
 stat=score.diagonal().mean()
 tab['profile']=[stat,np.mean(draws),(1+np.sum(draws>=stat))/1000]
 pp.append(tab['profile'][-1]);padj.append(n7['profile_permutation']['p_upper_holm'])
 tab['full']=compare(a,b)
 tab['decision']=decision(a,b,fac)
 tab['parts']=decompose(a,b,fac)
 tab['all_terms_with_order']=sum(x for k,x in tab['parts'].items() if 'order' in k)
 keep=~np.isin(fac[:,2],['correct_first','correct_last'])
 tab['order_restricted']=compare(a[:,keep],b[:,keep])
 tab['restricted_decision']=decision(a[:,keep],b[:,keep],fac[keep])
 tab['restricted_parts']=decompose(a[:,keep],b[:,keep],fac[keep])
 tab['by_order']={v:compare(a[:,fac[:,2]==v],b[:,fac[:,2]==v]) for v in np.unique(fac[:,2])}
 tab['within_level_nonpositive']={row['factor']:row['eligible_within_level_count']-row['positive_within_level_count'] for row in n7['configuration_families'] if 'positive_within_level_count' in row}
close(holm(ps),adj);close(holm(pp),padj)
res['N6_holm']=holm(ps);res['N7_holm']=holm(pp)
# Design checks. Tuples of (content, position, label) mapped into 9 contrast columns.
plans={}
for name,d in [('cyclic16',[[(c,(c+i)%4,(c+i+j)%4) for c in range(4)] for i,j in product(range(4),repeat=2)]),('tied4',[[(c,(c+i)%4,(c+i)%4) for c in range(4)] for i in range(4)]),('orthogonal4',[[(c,c^i,c^[0,2,3,1][i]) for c in range(4)] for i in range(4)]),('Williams4',[[(c, [0,1,3,2].index((c-i)%4),[0,1,3,2].index((c-i)%4)) for c in range(4)] for i in range(4)])]:
 design=np.array(d)
 code=np.vstack((np.eye(3),-np.ones(3)))
 mat=code[design].reshape(len(d),4,9)
 orders=np.argsort(design[:,:,1],axis=1)
 counts=Counter((x,y) for row in orders for x,y in zip(row,row[1:]))
 plans[name]={'additive_rank':int(np.linalg.matrix_rank((mat-mat.mean(1,keepdims=True)).reshape(-1,9))),'distinct_ordered_neighbors':len(counts),'distinct_triplets':len(set(map(tuple,design.reshape(-1,3)))),'distinct_pos_label':len(set(map(tuple,design[:,:,1:].reshape(-1,2))))}
res['designs']=plans
def stringify(x):
 if isinstance(x,(np.ndarray,np.generic)):return x.tolist()
 raise TypeError(type(x))
print(json.dumps(res,indent=2,allow_nan=False,default=stringify))
