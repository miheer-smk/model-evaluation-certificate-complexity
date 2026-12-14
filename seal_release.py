"""Seal a reviewed staged collaboration folder after local replay/provenance gates."""
import argparse,json,hashlib,re,shutil,zipfile,os
from pathlib import Path
from reproduce import check_manifest,digest
from collect_local import EXPECTED,link
ROOT=Path(__file__).resolve().parent

def require(c,msg):
    if not c:raise RuntimeError(msg)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--gate-dir',type=Path,required=True);a=ap.parse_args()
    check_manifest();gate=a.gate_dir.resolve();status=json.loads((gate/'replay/status.json').read_bytes());raw=json.loads((gate/'raw_source.json').read_bytes())
    require(status['archive_replay']=='PASS' and status['queue_optimizer_recomputed'] and status['historical_replay'],'Full local replay and history gate required')
    require(raw['status']=='PASS' and raw['paired_rows']==26652 and len(raw['panels'])==12 and all(r['exact_match'] for r in raw['panels']) and raw['request_download_manifest_verified'],'Raw source and request manifest gate required')
    require(raw['raw_archive_sha256']=='772d4cf75f058820e01809e1221cb7b710665a742309f8e66c70c072b7fcd87e','Wrong raw archive')
    base={n for _,n in (line.split('  ',1) for line in (ROOT/'RELEASE_SHA256SUMS.txt').read_text().splitlines())}|{'RELEASE_SHA256SUMS.txt'}
    local=ROOT/'history/local_inputs';require((local/next(iter(EXPECTED))).is_file(),'Required history missing')
    for p in local.iterdir():
        require(p.is_file() and not link(p) and p.name in EXPECTED and digest(p)==EXPECTED[p.name],'Unexpected or changed historical archive '+p.name)
    report=ROOT/'provenance/local_verification';report.mkdir(exist_ok=True)
    for src,name in [(gate/'raw_source.json','raw_source.json'),(gate/'replay/status.json','replay_status.json'),(gate/'replay/s9a_replay.json','s9a_replay.json'),(gate/'replay/s9a_exact.txt','s9a_exact.txt')]:shutil.copy2(src,report/name)
    allowed_prep={'discover_nested.py','verify_pairing.py','verify_requests.py','verify_requests_v2.py','patch_request_alignment.py','archive_members.txt','inner_archive_members.json','checkpoint_selection.json','discovery_summary.json','requests/inspect_requests.py','requests/request_schema.json'}
    allowed_reports={'raw_source.json','replay_status.json','s9a_replay.json','s9a_exact.txt'}
    allowed=base|{'provenance/request_download_manifest.json'}|{f'history/local_inputs/{n}' for n in EXPECTED}|{f'history/local_preparation/{n}' for n in allowed_prep}|{f'provenance/local_verification/{n}' for n in allowed_reports}
    actual=[]
    for p in ROOT.rglob('*'):
        n=p.relative_to(ROOT).as_posix()
        if n.split('/')[0]=='.git' or '__pycache__' in p.parts:continue
        require(not link(p),'Unexpected symbolic link or junction '+n)
        if p.is_dir():continue
        if n=='HANDOVER_SHA256SUMS.txt':continue
        require(n in allowed,'Unreviewed file in staging directory: '+n)
        require(p.stat().st_size<95*1024**2,'File too large for ordinary Git: '+n)
        if p.suffix.lower()=='.zip':
            with zipfile.ZipFile(p) as z:
                require(z.testzip() is None,'CRC failed: '+n)
        actual.append(p)
    dest=ROOT/'HANDOVER_SHA256SUMS.txt';dest.write_text(''.join(f'{digest(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in sorted(actual)),encoding='utf-8',newline='\n')
    print('PASS final manifest',len(actual),'files; human review of contents and permissions still required')
if __name__=='__main__':main()
