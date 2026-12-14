"""Read-only, offline single-checkpoint timing pilot. No outcome scores or model updates."""
import argparse, hashlib, json, random, time, platform
from pathlib import Path

def make_items(seed, count):
    rng=random.Random(seed); items=[]
    for i in range(count):
        if i%2==0:
            x=rng.randint(2,20); a=rng.randint(2,7); b=rng.randint(1,15)
            q=f'Find the integer x satisfying {a}*x + {b} = {a*x+b}.'; answer=x
        else:
            A=sorted(rng.sample(range(1,16),rng.randint(4,8))); B=sorted(rng.sample(range(1,16),rng.randint(4,8)))
            q=f'How many distinct integers belong to both sets {A} and {B}?'; answer=len(set(A)&set(B))
        alternatives=[j for j in range(max(0,answer-3),answer+4) if j!=answer]; opts=[answer]+rng.sample(alternatives,3); rng.shuffle(opts)
        items.append((q,opts))
    return items

def prompts(items):
    # Orthogonal four-view schedule from the review, zero-based content/position/label.
    maps=(0,2,3,1); out={'gold':[], 'mcq_one':[], 'mcq_four':[]}
    for q,opts in items:
        out['gold'].append(q+'\nReturn only the integer answer.')
        for v in range(4):
            ordered=sorted([(c^v,c^maps[v],opts[c]) for c in range(4)])
            s=q+'\n'+'\n'.join(f'{chr(65+l)}. {val}' for _,l,val in ordered)+'\nReturn only the letter of the correct answer.'
            out['mcq_four'].append(s)
            if v==0: out['mcq_one'].append(s)
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    import torch, transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM
    if not a.model.is_dir(): raise SystemExit('Local checkpoint directory missing. No download attempted.')
    if not torch.cuda.is_available(): raise SystemExit('CUDA not available in selected Python runtime.')
    if not torch.cuda.is_bf16_supported(): raise SystemExit('BF16 unavailable; do not silently change timing precision.')
    config=a.model/'config.json'
    if not config.is_file(): raise SystemExit('Missing local config.json.')
    print('Loading local fixed checkpoint, evaluation only',flush=True)
    start=time.perf_counter()
    tok=AutoTokenizer.from_pretrained(str(a.model),local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(str(a.model),local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16).to('cuda').eval()
    torch.cuda.synchronize(); load=time.perf_counter()-start
    def run(kind, seq):
        times=[]; inp=0; generated=0
        for prompt in seq:
            torch.cuda.synchronize(); t=time.perf_counter()
            msg=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
            batch=tok(msg,return_tensors='pt',add_special_tokens=False).to('cuda')
            length=batch['input_ids'].shape[1]; inp+=length
            with torch.inference_mode():
                if kind=='gold':
                    output=model.generate(**batch,do_sample=False,max_new_tokens=32,pad_token_id=tok.eos_token_id)
                    generated+=output.shape[1]-length
                    del output
                else:
                    output=model(**batch,use_cache=False)
                    # Materialize final position; no answer selection or scoring.
                    _=output.logits[0,-1,:].float().cpu()
                    del output
            torch.cuda.synchronize(); times.append(time.perf_counter()-t)
        return {'views':len(seq),'wall_seconds':sum(times),'seconds_per_view':sum(times)/len(seq),'input_tokens':inp,'generated_tokens':generated}
    warm=prompts(make_items(781501,2)); run('gold',warm['gold']);run('mcq_one',warm['mcq_one'])
    panel=prompts(make_items(781502,32)); results=[]
    for order in [('gold','mcq_one','mcq_four'),('mcq_four','mcq_one','gold')]:
        row={};torch.cuda.reset_peak_memory_stats()
        for kind in order:
            print('Timing',kind, 'views',len(panel[kind]),flush=True);row[kind]=run(kind,panel[kind])
        row['peak_cuda_allocated_bytes']=torch.cuda.max_memory_allocated();results.append(row)
    res={'scope':'Development timing only; single state, batch size 1, no answer scores, no weights modified. Not actual paired update cost or prospective evidence.','model_path':str(a.model),'config_sha256':hashlib.sha256(config.read_bytes()).hexdigest(),'torch':torch.__version__,'transformers':transformers.__version__,'python':platform.python_version(),'gpu':torch.cuda.get_device_name(0),'dtype':'bfloat16','load_seconds':load,'development_items':32,'seed':781502,'warmup_seed':781501,'max_new_tokens':32,'rounds':results}
    a.output.write_text(json.dumps(res,indent=2),encoding='utf-8');print(json.dumps(res,indent=2))
if __name__=='__main__': main()
