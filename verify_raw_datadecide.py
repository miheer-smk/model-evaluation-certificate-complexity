"""Rebuild archived S9C paired bits from pinned source bytes. Retrospective only."""
import argparse, gzip, hashlib, json, math, statistics, tarfile, tempfile, shutil, zipfile
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
EXPECTED='593c05f353304fd07c27629eb1f3c32192643797bcaafbab0d45a1add877c361'
def require(c,m):
    if not c:raise RuntimeError(m)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def key(r):return (r['doc_id'],json.dumps(r['native_id'],sort_keys=True))
def requests(p):
    groups=defaultdict(list)
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f: r=json.loads(line);groups[key(r)].append(r)
    out={}
    for k,rs in groups.items():
        base=rs[0];doc=base['doc'];label=base['label'];choices=doc['choices']
        require(doc['gold']==label and all(r['doc']['choices']==choices and r['doc']['query']==doc['query'] and r['doc']['gold']==r['label']==label for r in rs),'inconsistent requests')
        by=defaultdict(set)
        for r in rs:by[r['idx']].add(r['request']['continuation'])
        require(set(by)==set(range(len(choices))) and all(len(v)==1 for v in by.values()),'ambiguous options')
        out[k]=(label,[len(next(iter(by[i]))) for i in range(len(choices))])
    return out

def checkpoint(p,entry,task,reqs):
    expected=f"step-{entry['step']}/{task}-predictions.jsonl";rows={}
    with tarfile.open(p,'r:gz') as t:
        members=[m for m in t if m.isfile() and m.name.removeprefix('./')==expected];require(len(members)==1,expected)
        with t.extractfile(members[0]) as f:
            for line in f:
                r=json.loads(line);rid=str(r['native_id']);label=r['label'];met=r['metrics'];o=r['model_output'];scores=[float(x['sum_logits']) for x in o];lens=[x['num_chars'] for x in o]
                require(r['native_id'] is not None and rid not in rows,'missing or duplicate id')
                require(key(r) in reqs and reqs[key(r)]==(label,lens),'request mismatch '+rid)
                require(len(scores)>=2 and all(math.isfinite(x) for x in scores),'score missing')
                pred=met['predicted_index_raw'];acc=met['acc_raw'];require(type(label)==int and 0<=label<len(scores) and label==met['correct_choice'],'reference mismatch')
                require(type(pred)==int and 0<=pred<len(scores) and scores[pred]==max(scores),'stored raw prediction invalid')
                hit=int(pred==label);require(acc in (0,1) and int(acc)==hit,'accuracy mismatch')
                top=sorted(scores,reverse=True)[:2];gap=top[0]-top[1];require(math.isfinite(gap),'gap invalid')
                rows[rid]=dict(id=rid,meta=[r['doc_id'],json.dumps(r['native_id'],sort_keys=True),label,r['task_hash'],lens],hit=hit,gap=gap,tie=int(top[0]==top[1]))
    return rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--requests',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    require(not a.out.exists(),'report already exists')
    zpath=ROOT/'evidence/core/Paper1-S9C-Evidence-20261214-140944.zip';require(sha(zpath)==EXPECTED,'S9C changed')
    with zipfile.ZipFile(zpath) as z:
        files={x.replace('\\','/'):x for x in z.namelist()};read=lambda n:json.loads(z.read(files[n]));source=read('source_manifest.json');manifest=read('nested_checkpoint_manifest.json');p=read('protocol.json');alignment=read('request_alignment_v2.json')
        require(a.archive.stat().st_size==source['Bytes'] and sha(a.archive)==source['SHA256'].lower(),'outer source archive mismatch')
        require(len(manifest)==12 and len({r['member'] for r in manifest})==12,'manifest invalid');wanted={r['member']:r for r in manifest}
        reqs={};request_hashes={}
        for task in ('arc_challenge','boolq'):
            f=a.requests/(task+'-requests.jsonl.gz');request_hashes[task]=sha(f);reqs[task]=requests(f)
        # Optional original download manifest: verify request byte identities if available.
        m=a.requests/'request_manifest.json';verified=False
        if not m.exists():m=ROOT/'provenance/request_download_manifest.json'
        if m.exists():
            rs=json.loads(m.read_text(encoding='utf-8-sig'));require({r['Task'] for r in rs}==set(reqs),'request manifest task mismatch')
            for r in rs:require(r['SHA256'].lower()==request_hashes[r['Task']] and r['Revision']==source['Revision'],'request hash/revision mismatch')
            verified=True
        report=[]
        with tempfile.TemporaryDirectory(prefix='paper1-raw-',dir=str(a.out.parent.resolve())) as tmp:
            paths={}
            with tarfile.open(a.archive,'r|gz') as t:
                for member in t:
                    name=member.name.removeprefix('./')
                    if name not in wanted:continue
                    require(member.isfile() and name not in paths,'unexpected archive member');e=wanted[name];path=Path(tmp)/(str(len(paths))+'.tar.gz')
                    with t.extractfile(member) as inp,path.open('wb') as dest:shutil.copyfileobj(inp,dest,1024*1024)
                    require(path.stat().st_size==e['bytes'] and sha(path)==e['sha256'].lower(),'nested archive mismatch');paths[name]=path
                    if len(paths)==12:break
            require(set(paths)==set(wanted),'missing nested archive')
            for i,panel in enumerate(p['panels']):
                task=panel['task'];old,new=[checkpoint(paths[panel[r]['member']],panel[r],task,reqs[task]) for r in ('old','new')];ids=sorted(old)
                require(set(old)==set(new) and all(old[k]['meta']==new[k]['meta'] for k in ids),'paired metadata mismatch')
                rows=[old[k] for k in ids];require(rows==read('old/'+panel['panel']+'.json'),'old raw values differ')
                for role,rr in [('old',old),('new',new)]:
                    ar=[r for r in alignment['reports'] if (r['size'],r['seed'],r['step'],r['task'])==(panel['size'],panel['seed'],panel[role]['step'],task)];d=hashlib.sha256(json.dumps(sorted(r['meta'][:2] for r in rr.values()),ensure_ascii=True,separators=(',',':')).encode()).hexdigest();require(len(ar)==1 and d==ar[0]['prediction_subset_sha256'],'ID hash mismatch')
                cuts=[statistics.median(old[k]['gap'] for k in ids if old[k]['hit']==h) for h in (0,1)]
                pairs=[dict(id=k,old=old[k]['hit'],new=new[k]['hit'],old_gap=old[k]['gap'],cell=2*old[k]['hit']+int(old[k]['gap']>cuts[old[k]['hit']])) for k in ids]
                require(pairs==read(f'paired_{i:02}.json'),'paired raw values differ')
                require(sum(r['tie'] for r in new.values())==read(f'panel_{i:02}.json')['new_ties'],'new ties mismatch')
                report.append(dict(panel=panel['panel'],rows=len(pairs),exact_match=True));print('PASS',panel['panel'],len(pairs),flush=True)
        require(len(report)==12 and sum(r['rows'] for r in report)==26652,'panel count mismatch')
        a.out.write_text(json.dumps(dict(status='PASS',raw_archive_sha256=source['SHA256'].lower(),revision=source['Revision'],request_sha256=request_hashes,request_download_manifest_verified=verified,panels=report,paired_rows=26652,exact_option_text_identity_from_predictions=False,chronology_attested=False,new_inference=False),indent=2)+'\n',encoding='utf-8');print('PASS all raw paired rows reproduced',flush=True)
if __name__=='__main__':main()
