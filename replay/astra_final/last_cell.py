"""Factor-K comparison on the same recorded queues. No model or new permutations.
Usage python last_cell.py ZIP_DIRECTORY
"""
from online import *
from zipfile import ZipFile
import statistics
def main():
    root=Path(sys.argv[1])
    opt=json.loads(Path(__file__).with_name('queues.json').read_text())
    outcomes=[]
    with ZipFile(next(root.glob('Paper1-S9C*zip'))) as z:
        for i,(n,k) in enumerate(inputs(root)):
            r=json.loads(z.read('paired_%02d.json'%i));p=json.loads(z.read('panel_%02d.json'%i));N=len(r)
            a=coefficients(n)
            def gap(v):return support(n,v,a,[0]*8,corners[0])[0]
            thresholds=[]
            for j,m in enumerate(n):
                low=high=k[j]
                if gap(k)>0:
                    while low>0 and gap(k[:j]+[low-1]+k[j+1:])>0:low-=1
                    while high<m and gap(k[:j]+[high+1]+k[j+1:])>0:high+=1
                thresholds.append((k[j]-low,high-k[j]))
            results=[]
            for o in range(20):
                seed='S9A-v1'+('-'+str(o) if o else '')
                order=sorted(range(N),key=lambda t:(hashlib.sha256((p['panel']+'|'+r[t]['id']+'|'+seed).encode()).digest(),r[t]['id']))
                left=[]
                for j,m in enumerate(n):
                    f=g=0;v=0
                    for t in reversed(order):
                        if r[t]['cell']!=j:continue
                        if r[t]['old']!=r[t]['new']:f+=1
                        else:g+=1
                        if f>thresholds[j][0] or g>thresholds[j][1]:break
                        v+=1
                    left.append(v)
                value=opt['panels'][i]['saved'][o]
                assert max(left)<=value<=sum(left)
                results.append(left)
            outcomes.append(dict(index=i,axis_allowances=thresholds,saved_by_last_cell=results,macro=statistics.mean(sum(x)/(4*N) for x in results)))
    print(json.dumps(dict(macro=statistics.mean(z['macro'] for z in outcomes),panels=outcomes),indent=2))
if __name__=='__main__':main()
