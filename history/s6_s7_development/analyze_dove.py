"""Exact finite-grid design variance, archived DOVE scores only."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np

def stats(y, budget=100):
    N,C=y.shape
    between=float(y.mean(axis=1).var(ddof=1))
    within=float(y.var(axis=1).mean())
    baseline=within/budget
    rows=[]
    for L in (1,2,4,5,10,20):
        n=budget//L
        if budget%L or n>N: continue
        v=(1/n-1/N)*between+within/(n*L)
        rows.append(dict(questions=n,views_per_question=L,total_views=n*L,variance=v,relative_variance=v/baseline if baseline else None))
    return dict(mean=float(y.mean()),between_question_variance=between,mean_within_question_variance=within,full_panel_shared_layout_variance=float(y.mean(axis=0).var()),full_panel_independent_layout_variance=within/N,allocations=rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True); a=p.parse_args()
    src=Path(__file__).with_name('archived_N5.zip')
    result={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scope':'Retrospective distinct-model comparison, fixed finite grid, equal paired view counts; not gold answers, token-cost matching or unseen weight intervention evidence.','sampling':'Questions uniformly without replacement; independent uniform layout draws with replacement, shared across states within each view.','endpoints':{}}
    with zipfile.ZipFile(src) as z:
        for i in range(2):
            meta=json.loads(z.read(f'benchmark_summary_{i}.json'))
            with np.load(io.BytesIO(z.read(f'correctness_grid_{i}.npz')),allow_pickle=False) as f:
                A=f['model_a'].astype(np.float64); B=f['model_b'].astype(np.float64)
            assert A.shape==B.shape==(100,3822) and np.isin(A,[0,1]).all() and np.isin(B,[0,1]).all()
            result['endpoints'][meta['benchmark']]={'net':stats(B-A),'gross_loss':stats(A*(1-B))}
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8'); print(json.dumps(result,indent=2,allow_nan=False))
if __name__=='__main__': main()
