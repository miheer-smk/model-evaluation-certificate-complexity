"""Collect exact historical evidence only; inventory other candidates outside Git."""
import argparse,hashlib,json,os,re,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED={
'Paper1-S9A-Review-20261214-115120.zip':'815cd27be5b73b9732060743de27d8f68c3401b80c102fb4c9ebe02912d4c5d1',
'Paper1-S7-Consolidated-20261214-111013.zip':'7e4c1bbe6dce1aaa9b02bb39174bf3945fa873e795937442bdaeb69279b7bbed',
'Paper1-S8D-Evidence-20261214-114840.zip':'a81a2e473bc8b035db00c6a1499574727c5c3104f81c5de6816e772f9c500210',
'Paper1-S7A-Evidence-20261210-171023.zip':'d771efa52f61f964cb6d899b64e0ff37b5be38a5c2dfa123453aa5e91e10a3c4',
'Paper1-S7B-Evidence-20261210-172842.zip':'f8c9c1456c8de087813aac470c3180f708929a4145b6370e1bc539c027f7dcce',
'Paper1-S7C-Evidence-20261210-173422.zip':'06c339f91338e3c5e11736f3a53aeb84c668e5567f8ccba875afed9cc0695f7a',
'Paper1-S7D-Evidence-20261210-175409.zip':'9ab2381584b5751d6a96f223f2f2b6725fb4145a9731ccece6b5bf49780ec814',
'Paper1-S7E-Evidence-20261214-105436.zip':'a63dd9bf4de5da2cb1f22a4c551a43754409a0036892a5b2cb619d30b32d7aac',
}
# These are reported historical digests; actual bytes must match before staging.
# Correct casing is immaterial, exact hex length is not.
PAT=re.compile(r'(?:paper[-_ ]?1|^p1[-_]|astra[-_ ]?(?:final|independent)|stage(?:17a|18b|20a[34]))',re.I)
SKIP={'.git','.venv','venv','__pycache__','cache','caches','models','node_modules','site-packages','selected_checkpoints','huggingface','qwen35-runtime'}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def link(p):return p.is_symlink() or bool(getattr(p,'is_junction',lambda:False)()) or bool(getattr(p.lstat(),'st_file_attributes',0)&1024)
def main():
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--downloads',type=Path,required=True);a.add_argument('--inventory',type=Path,required=True);x=a.parse_args()
    if x.inventory.resolve().is_relative_to(ROOT):raise RuntimeError('Keep local absolute-path inventory outside Git repository')
    if any(len(v)!=64 or not re.fullmatch('[0-9a-f]{64}',v) for v in EXPECTED.values()):raise RuntimeError('Malformed expected digest')
    dest=ROOT/'history/local_inputs';dest.mkdir(parents=True,exist_ok=True);found={};candidates=[];errors=[]
    def err(e):errors.append(str(e))
    for root in (x.root,x.downloads):
        if not root.is_dir():raise RuntimeError('Missing search root: '+str(root))
        for d,dirs,files in os.walk(root,followlinks=False,onerror=err):
            base=Path(d);dirs[:]=[v for v in dirs if v.lower() not in SKIP and not link(base/v) and not (base/v).resolve().is_relative_to(ROOT)]
            scoped=bool(PAT.search(str(base.relative_to(root))))
            for name in files:
                p=base/name
                if not (scoped or PAT.search(name)):continue
                if link(p):continue
                candidates.append(dict(path=str(p),bytes=p.stat().st_size,disposition='not automatically staged'))
                if name in EXPECTED:
                    digest=sha(p)
                    if digest==EXPECTED[name]:found.setdefault(name,p)
                    else:candidates[-1]['disposition']='known name, wrong hash'
    for name,p in found.items():
        target=dest/name
        if target.exists() and sha(target)!=EXPECTED[name]:raise RuntimeError('existing target differs '+name)
        if not target.exists():shutil.copy2(p,target)
        if sha(target)!=EXPECTED[name]:raise RuntimeError('copy mismatch '+name)
        with zipfile.ZipFile(target) as z:
            if z.testzip() is not None:raise RuntimeError('ZIP CRC failure '+name)
        print('PASS',name,flush=True)
    for r in candidates:
        if Path(r['path']).name in found and Path(r['path'])==found[Path(r['path']).name]:r['disposition']='copied to curated history'
    # Preserve request-download manifest (metadata only) for independent raw checking.
    source=x.root/'Paper1-S9B-DataDecide/requests/request_manifest.json'
    if source.is_file():
        m=json.loads(source.read_text(encoding='utf-8-sig'))
        assert {r['Task'] for r in m}=={'arc_challenge','boolq'}
        assert all(r['Revision']=='23f3b2e186ca6c39026e3efa00e4af397680c075' and re.fullmatch('[0-9a-fA-F]{64}',r['SHA256']) for r in m)
        (ROOT/'provenance/request_download_manifest.json').write_text(json.dumps([{k:r[k] for k in ('Task','File','Revision','SHA256','Bytes')} for r in m],indent=2)+'\n',encoding='utf-8')
    prep=x.root/'Paper1-S9B-DataDecide';pd=ROOT/'history/local_preparation';pd.mkdir(exist_ok=True)
    for name in ('discover_nested.py','verify_pairing.py','verify_requests.py','verify_requests_v2.py','patch_request_alignment.py','archive_members.txt','inner_archive_members.json','checkpoint_selection.json','discovery_summary.json','requests/inspect_requests.py','requests/request_schema.json'):
        source=prep/name
        if source.is_file() and not link(source):
            destfile=pd/name;destfile.parent.mkdir(parents=True,exist_ok=True)
            if destfile.exists() and sha(destfile)!=sha(source):raise RuntimeError('Preparation file differs '+name)
            if not destfile.exists():shutil.copy2(source,destfile)
    missing=[n for n in EXPECTED if n not in found and not ((dest/n).is_file() and sha(dest/n)==EXPECTED[n])]
    x.inventory.parent.mkdir(parents=True,exist_ok=True);x.inventory.write_text(json.dumps(dict(scope=[str(x.root),str(x.downloads)],candidate_count=len(candidates),candidates=candidates,scan_errors=errors,missing_expected=missing,skipped_directory_names=sorted(SKIP)),indent=2)+'\n',encoding='utf-8')
    print('Local-only inventory:',x.inventory, 'candidates:',len(candidates),'scan errors:',len(errors))
    if missing:print('Missing standalone archives (may be present nested):',missing)
    if list(EXPECTED)[0] in missing:raise RuntimeError('Required S9A historical review archive missing')
    print('PASS required historical review archive; other originals remain catalogued, not silently published')
if __name__=='__main__':main()
