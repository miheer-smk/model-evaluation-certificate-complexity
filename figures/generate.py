"""Rebuild the README SVGs from archived results, using only Python's standard library."""
from pathlib import Path
import csv, json, math, argparse
from html import escape

ROOT = Path(__file__).resolve().parent.parent
C = dict(ink='#183047', muted='#506779', grid='#dce5ec', blue='#24658b', teal='#13796d', orange='#9d631b', purple='#65549a', gray='#72869a', light='#f2f6f9', red='#a23b40')

def t(x,y,s,size=14,weight=400,color=None,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color or C["ink"]}" text-anchor="{anchor}">{escape(str(s))}</text>'
def l(x1,y1,x2,y2,stroke=None,sw=1,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke or C["grid"]}" stroke-width="{sw}"{d}/>'
def r(x,y,w,h,fill,stroke='none',rx=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'
def dot(x,y,radius,fill,stroke='none',sw=1):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def diamond(x,y,sz,color):
    return f'<path d="M{x} {y-sz} L{x+sz} {y} L{x} {y+sz} L{x-sz} {y} Z" fill="{color}"/>'
def arrow(x1,y1,x2,y2):
    return l(x1,y1,x2,y2,C['muted'],1.7)+f'<path d="M{x2-7} {y2-5} L{x2} {y2} L{x2-7} {y2+5}" fill="none" stroke="{C["muted"]}" stroke-width="1.7"/>'
def svg(w,h,title,desc,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">\n<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>\n<rect width="{w}" height="{h}" fill="#ffffff"/><g font-family="Arial, Helvetica, sans-serif">\n{body}\n</g></svg>\n'
def head(num,title,sub):
    return t(30,29,f'FIGURE {num}',12,700,C['blue'])+t(30,61,title,25,700)+t(30,85,sub,14,color=C['muted'])
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))

def generate():
    with (ROOT/'replay/astra_final/panel_table.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    p=[{k:v if k in ('size','task','excluded') else float(v) for k,v in row.items()} for row in rows]
    s9=read('replay/s9c/summary.json'); s10=read('replay/s10b/summary.json'); q=read('replay/astra_final/queues.json'); o=read('replay/astra_final/online_bounds.json'); last=read('replay/astra_final/last_cell.json')
    if len(p)!=12 or sum(x['N'] for x in p)!=26652 or sum(x['excluded']=='True' for x in p)!=7: raise ValueError('Panel identity mismatch')
    for key,v in [('joint',s9['macro_joint']),('separate',s9['macro_separate']),('adaptive',s10['methods']['adaptive']['macro_saved']),('queue',q['macro']),('online_upper',o['upper_percent']/100),('oracle_lower',s10['oracle_lower_macro']),('oracle_upper',s10['oracle_upper_macro'])]:
        if not math.isclose(sum(x[key] for x in p)/12,v,rel_tol=1e-9,abs_tol=1e-12): raise ValueError('Cross-source discrepancy: '+key)
    out={}
    # 01: conceptual workflow, no measured values.
    b=head(1,'An exact, one-sided proxy audit','A fixed partition is free; querying a new correctness label has unit cost.')
    b+=r(30,111,352,184,C['light'],C['grid'],10)+t(47,136,'Known before querying',16,700)+t(47,158,'Previous checkpoint correctness',13,color=C['muted'])
    for i,label in enumerate(('Old misses','Old hits')):
        y=174+i*51;b+=t(47,y+20,label,13,700)
        for j in range(2):
            x=154+j*108;col=C['blue'] if i==0 else C['teal'];b+=r(x,y,100,33,'#fff',col,5)+t(x+50,y+21,('Low gap','High gap')[j],12,700,col,'middle')
    b+=t(47,282,'Four fixed cells; no future labels used',12,color=C['muted'])+arrow(382,202,416,202)
    b+=r(418,111,552,184,'#fff',C['grid'],10)+t(438,136,'Sequential transcript',16,700)+t(438,160,'Query one new label; update each feasible count interval.',13,color=C['muted'])
    b+=r(438,174,510,44,C['light'],C['grid'],5)+t(693,201,'Observed flips  ≤  total flips  ≤  observed flips + unread',15,700,anchor='middle')
    b+=t(438,242,'Minimize the gap G over every compatible completion.',13,color=C['muted'])+t(438,266,'For 0 ≤ aₕ ≤ 1, a joint minimum lies at a box corner.',13,color=C['muted'])
    b+=l(693,295,693,315,C['muted'],1.7)+l(258,315,740,315,C['muted'],1.7)+l(258,315,258,334,C['muted'],1.7)+l(740,315,740,334,C['muted'],1.7)
    b+=r(30,334,452,76,'#eaf5f2',C['teal'],8)+t(48,360,'min G > 0  ·  exclude',17,700,C['teal'])+t(48,383,'No compatible completion meets the joint variance target.',13)
    b+=r(518,334,452,76,'#f8f3e9',C['orange'],8)+t(536,360,'min G ≤ 0  ·  continue',17,700,C['orange'])+t(536,383,'Retain the class; unresolved runs pay the census.',13)
    b+=t(30,438,'Scope: variance of a specified estimator family, not the actual regression rate or deployment safety.',12,color=C['muted'])
    out['01_certificate_workflow.svg']=svg(1000,458,'Exact one-sided proxy audit','Four cached cells are queried sequentially. Exclude only when all compatible completions fail the variance target.',b)
    # 02: analytic bounds, not measured outcomes.
    ts=[2,3,5,10,20,50,100,200,500,1000];x0=100;x1=936;y0=370;y1=130
    xx=lambda k:round(x0+(math.log10(k)-math.log10(2))/(math.log10(1000)-math.log10(2))*(x1-x0),4)
    yy=lambda v:round(y0-v/32*(y0-y1),4)
    lo=lambda k:100*(2*k-1)/(7*k)
    up=lambda k:100*2*((3*k-2)/(4*k+3)+(6*k+1)/k)/(28*k)
    b=head(2,'A linear gap in labels saved','Analytic bounds for the constructed four-cell family (N = 28t, integer t ≥ 2).')
    for v in range(0,31,5):b+=l(x0,yy(v),x1,yy(v))+t(x0-12,yy(v)+4,f'{v}%',12,color=C['muted'],anchor='end')
    for k in (2,10,100,1000):b+=l(xx(k),y1,xx(k),y0)+t(xx(k),y0+22,28*k,12,color=C['muted'],anchor='middle')
    b+=l(x0,yy(200/7),x1,yy(200/7),C['purple'],1.4,'5 4')+t(x1-4,yy(200/7)-8,'2/7 asymptotic lower limit',12,700,C['purple'],'end')
    for fn,color in ((lo,C['purple']),(up,C['orange'])):
        points=' '.join(f'{xx(k)},{yy(fn(k))}' for k in ts)
        b+=f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.7" stroke-linejoin="round"/>'
    for k in ts:b+=dot(xx(k),yy(lo(k)),3.5,C['purple'])+dot(xx(k),yy(up(k)),3.5,'#fff',C['orange'],1.8)
    b+=t((x0+x1)/2,y0+46,'Panel size N (log scale)',13,color=C['muted'],anchor='middle')
    b+=l(106,437,135,437,C['purple'],2.5)+dot(120,437,3.5,C['purple'])+t(145,441,'Hindsight: guaranteed lower bound',13)
    b+=l(532,437,561,437,C['orange'],2.5)+dot(546,437,3.5,'#fff',C['orange'],1.8)+t(571,441,'Online: expected upper bound',13)
    b+=t(30,471,'Under uniform within-cell locations, the online fraction vanishes while the hindsight fraction stays positive.',12,color=C['muted'])+t(30,490,'Curves are theorem bounds at selected integer t, not measurements or a total-cost ratio.',12,color=C['muted'])
    out['02_asymptotic_separation.svg']=svg(1000,510,'Theoretical separation in saved labels','Analytic bounds on the fraction of labels saved. Hindsight lower bound tends to 2/7; online expected upper bound tends to zero.',b)
    # 03: macro results, different information models.
    x0=357; xx=lambda v:round(x0+v*28.3,4)
    rr=[('Separate-bound baseline',100*s9['macro_separate'],'policy',C['gray']),('Random order · S9C',100*s9['macro_joint'],'policy',C['blue']),('Balanced order · S10B',100*s10['methods']['balanced']['macro_saved'],'policy',C['teal']),('High-gap order · S10B',100*s10['methods']['adaptive_high_gap']['macro_saved'],'policy',C['teal']),('Random last-cell policy',100*last['macro'],'policy',C['teal']),('Adaptive order · S10B',100*s10['methods']['adaptive']['macro_saved'],'policy',C['teal']),('Fixed-queue hindsight optimum',100*q['macro'],'bound',C['orange']),('Fresh random queues · expected cap',o['upper_percent'],'bound',C['orange']),('Unrestricted hindsight certificate',100*s10['oracle_upper_macro'],'oracle',C['purple'])]
    b=head(3,'Hindsight savings are not online savings','Equal-weight macro average across 12 DataDecide panels; percent of a full validation census avoided.')
    top=130;step=43;bottom=top+len(rr)*step-9
    for v in range(0,21,5):b+=l(xx(v),top-15,xx(v),bottom)+t(xx(v),bottom+21,f'{v}%',12,color=C['muted'],anchor='middle')
    for i,(label,v,typ,color) in enumerate(rr):
        y=top+i*step;b+=t(30,y+18,label,14,700 if i in (1,5) else 400)
        extra='stroke-width="1.6"'+(' stroke-dasharray="5 3"' if typ=='bound' else '')
        b+=r(x0,y,round(xx(v)-x0,4),25,color if typ=='policy' else ('#f1edf8' if typ=='oracle' else '#fbf2df'),'none' if typ=='policy' else color,3,extra if typ!='policy' else '')
        if typ=='oracle':b+=l(xx(100*s10['oracle_lower_macro']),y-3,xx(100*s10['oracle_lower_macro']),y+28,color,2)
        b+=t(952,y+18,f'{100*s10["oracle_lower_macro"]:.2f}–{v:.2f}%' if typ=='oracle' else f'{v:.2f}%',14,700,color)
    b+=l(xx(15),top-19,xx(15),bottom,C['red'],1.6,'5 4')+t(xx(15),top-25,'15% frozen target',12,700,C['red'],'middle')
    b+=t(30,bottom+56,'Solid: replayed policy. Outlined: mathematical or hindsight benchmark with a different information model.',12,color=C['muted'])+t(30,bottom+75,'The expected cap is not an observed policy result or a bound on finite-run pass probability.',12,color=C['muted'])
    out['03_savings_comparison.svg']=svg(1100,bottom+94,'Macro savings and mathematical benchmarks','Random 3.58%, adaptive 5.96%, fixed queue hindsight 10.90%, random-queue expected cap 12.25%, unrestricted hindsight interval 16.75–16.78%. Frozen target 15%.',b)
    # 04: per-panel observations and limits.
    x0=275;xx=lambda v:round(x0+v*19.8,4);top=152;step=35;bottom=top+11*step+17
    b=head(4,'The gap persists across evaluation panels','Each row is one model size × seed × benchmark comparison; 20 recorded orders per panel.')
    def mark(k,x,y,color):
        if k=='circle':return dot(x,y,4,color)
        if k=='square':return r(x-4,y-4,8,8,color,rx=1)
        if k=='diamond':return diamond(x,y,5,color)
        if k=='ring':return dot(x,y,4.5,'#fff',color,1.8)
        return l(x-5,y,x+5,y,color,2)+l(x-5,y-5,x-5,y+5,color,1.7)+l(x+5,y-5,x+5,y+5,color,1.7)
    legends=[('Random',C['blue'],'circle'),('Adaptive',C['teal'],'square'),('Fixed-queue optimum',C['orange'],'diamond'),('Expected cap',C['orange'],'ring'),('Hindsight interval',C['purple'],'interval')]
    for x,(label,color,k) in zip([32,181,333,558,761],legends):b+=mark(k,x,108,color)+t(x+12,112,label,12,color=C['muted'])
    for i in range(len(p)):
        if i%2==0:b+=r(30,top+i*step-15,1035,step,C['light'])
    for v in range(0,36,5):b+=l(xx(v),top-16,xx(v),bottom)+t(xx(v),bottom+22,f'{v}%',12,color=C['muted'],anchor='middle')
    b+=l(xx(15),top-16,xx(15),bottom,C['red'],1.2,'4 4')+t(xx(15),top-22,'15% target',11,color=C['red'],anchor='middle')
    for i,row in enumerate(p):
        y=top+i*step;task='BoolQ' if row['task']=='boolq' else 'ARC-C';b+=t(38,y+4,f'{row["size"]}  ·  seed {int(row["seed"])}  ·  {task}',13,500)
        if row['excluded']!='True':b+=t(x0+12,y+4,'No exclusion at census',12,color=C['muted']);continue
        b+=l(xx(100*row['random']),y,xx(100*row['oracle_upper']),y,'#bfcdd8',1.3)
        for k,key,color,offset in [('circle','random',C['blue'],-6),('square','adaptive',C['teal'],6),('diamond','queue',C['orange'],-6),('ring','online_upper',C['orange'],6)]:b+=mark(k,xx(100*row[key]),y+offset,color)
        lo=xx(100*row['oracle_lower']);hi=xx(100*row['oracle_upper']);b+=l(lo,y,hi,y,C['purple'],2.5)+l(lo,y-7,lo,y+7,C['purple'],1.5)+l(hi,y-7,hi,y+7,C['purple'],1.5)
    b+=t(30,bottom+57,'Five panels remain nonexcludable even at census; no ordering alone changes that decision.',12,color=C['muted'])+t(30,bottom+76,'Purple intervals are certified unrestricted hindsight bounds, not statistical confidence intervals.',12,color=C['muted'])
    out['04_panel_savings.svg']=svg(1090,bottom+94,'Panel-wise savings and bounds','Twelve DataDecide panels, seven excludable and five nonexcludable, comparing random and adaptive replay results to distinct bounds.',b)
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args()
    for name,body in generate().items():
        path=ROOT/'figures'/name;data=body.encode('utf-8')
        if a.check:
            if path.read_bytes()!=data:raise RuntimeError('Figure differs: '+name)
        else:path.write_bytes(data)
        print(('PASS ' if a.check else 'WROTE ')+name)
if __name__=='__main__':main()
