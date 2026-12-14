"""Portable replay of archived results. No inference, network or original file mutation."""
import argparse, hashlib, json, math, os, subprocess, sys, tempfile, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check_manifest():
    for line in (ROOT/'RELEASE_SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        h,n=line.split('  ',1);p=ROOT/n
        if not p.is_file() or digest(p)!=h:raise RuntimeError('Release file mismatch: '+n)
def equivalent(a,b):
    if isinstance(a,bool) or isinstance(b,bool):return type(a)==type(b) and a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):
        if isinstance(a,int) and isinstance(b,int):return a==b
        return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-12)
    if type(a)!=type(b):return False
    if isinstance(a,dict):return a.keys()==b.keys() and all(equivalent(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    return a==b

def invoke(script,args,out,expected=None,env=None,tolerant=False):
    out.parent.mkdir(parents=True,exist_ok=True)
    print('RUN',script.name,flush=True)
    with out.open('wb') as stdout,out.with_suffix('.log').open('wb') as stderr:
        subprocess.run([sys.executable,'-B',str(script),*map(str,args)],cwd=script.parent,stdout=stdout,stderr=stderr,check=True,env=env)
    if expected:
        actual=json.loads(out.read_bytes());reference=json.loads(expected.read_bytes())
        if not (equivalent(actual,reference) if tolerant else actual==reference):raise RuntimeError('Replayed output differs: '+str(out))
    print('PASS',script.name,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--quick',action='store_true');ap.add_argument('--history',action='store_true');ap.add_argument('--external-results',type=Path);a=ap.parse_args()
    if sys.version_info<(3,11) or not __debug__:raise RuntimeError('Python 3.11+ with assertions enabled required')
    check_manifest();print('PASS release manifest',flush=True)
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    inputs=ROOT/'evidence/core';final=ROOT/'replay/astra_final';env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    jobs=[('families',[], 'families.json'),('last_cell',[inputs],'last_cell.json'),('audit',[inputs],'audit.json'),('online',[inputs,final/'saved_cuts.json'],'online_bounds.json')]
    if not a.quick:jobs.append(('queues',[inputs],'queues.json'))
    for s,args,ref in jobs:invoke(final/(s+'.py'),args,out/(s+'.json'),final/ref,env,tolerant=s=='audit')
    env['PYTHONPATH']=str(final)
    invoke(ROOT/'replay/coordinator/independent_check.py',[],out/'independent.json',ROOT/'replay/coordinator/reproduced/independent.json',env)
    # The original exact S9A synthetic tests do not require historical raw records.
    invoke(ROOT/'replay/astra_s9a/check_bounds.py',[],out/'s9a_checks.txt',env=env)
    if a.history:
        hist=ROOT/'replay/astra_s9a';sources=ROOT/'history/local_inputs';external=a.external_results
        if external is None:raise RuntimeError('--history requires --external-results')
        external=external.resolve()
        with tempfile.TemporaryDirectory(prefix='paper1-s9a-') as tmp:
            p=Path(tmp)
            for pat,folder in [('Paper1-S9A-Review*.zip',sources),('SELF_EDIT_Paper1_S8_Protocol_Draft.zip',ROOT/'evidence/review_packages')]:
                files=list(folder.glob(pat));assert len(files)==1,(pat,files)
                shutil.copy2(files[0],p/files[0].name)
            invoke(hist/'replay.py',[p,external],out/'s9a_replay.json',env=env)
            actual=json.loads((out/'s9a_replay.json').read_bytes()); expected=json.loads((hist/'replay.json').read_bytes())
            for v in (actual,expected):v['external']['summary'].pop('reconstructed_crlf',None)
            if not equivalent(actual,expected):raise RuntimeError('Historical replay differs beyond CRLF diagnostic and allowed numerical tolerance')
            # Original replay asserts pinned CSV/archive identities; checkout line-ending diagnostic can differ.
            for s,ref in [('stream','orders.json'),('compare','comparison.json'),('ceiling','ceiling.json')]:invoke(hist/(s+'.py'),[external],out/('s9a_'+s+'.json'),hist/ref,env,tolerant=True)
            invoke(hist/'exact.py',[external],out/'s9a_exact.txt',env=env)
    print('PASS archived replay; quick mode omitted full queue optimization' if a.quick else 'PASS archived replay including full queue optimization',flush=True)
    (out/'status.json').write_text(json.dumps({'archive_replay':'PASS','queue_optimizer_recomputed':not a.quick,'historical_replay':a.history,'raw_source_reproduced':False,'new_inference':False},indent=2)+'\n')
if __name__=='__main__':main()
