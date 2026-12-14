"""Replay arithmetic from user-reported S7E summary; no model operations."""
import json
from pathlib import Path
N, d = 64, 32
cg = 0.4284929156237922
sy = [0.015625, 0.0]
cases = {'one_view': (0.10927834688845905, [0.023561507936507936, 0.00390625]), 'four_view': (0.4339104219361616, [0.017295231894841268, 0.0009300595238095238])}
vd = [(1/d-1/N)*v for v in sy]
result = {'source': 'S7E terminal summary supplied 2026-12-14; not raw-record verification', 'N':N,'d':d,'direct_cost':cg,'direct_variance':vd,'cases':{}}
for name,(cp,sr) in cases.items():
    rows=[]
    for n in range(2,N+1):
        for m in range(1,n):
            cost=n*cp+m*cg
            if cost>d*cg: continue
            v=[(1/n-1/N)*a+(1/m-1/n)*b for a,b in zip(sy,sr)]
            rows.append({'n':n,'m':m,'cost':cost,'joint_relative_variance':sum(v)/sum(vd),'loss_variance':v[1], 'ratio_threshold_10pct':(.9*(1/d-1/N)-(1/n-1/N))/(1/m-1/n)})
    result['cases'][name]={'cost_ratio':cp/cg,'joint_residual_ratio':sum(sr)/sum(sy),'feasible_count':len(rows),'retrospective_minimum':min(rows,key=lambda x:x['joint_relative_variance']),'maximum_threshold':max(rows,key=lambda x:x['ratio_threshold_10pct']),'passes_joint_and_loss_gate':sum(r['joint_relative_variance']<=.9 and r['loss_variance']<=vd[1] for r in rows)}
assert result['cases']['one_view']['feasible_count']==1081
assert result['cases']['four_view']['feasible_count']==225
assert all(c['passes_joint_and_loss_gate']==0 for c in result['cases'].values())
Path(__file__).with_name('boundary_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
