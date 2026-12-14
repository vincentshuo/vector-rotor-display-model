"""Assess the two paper-to-bench CSV templates. Empty observations never count as passes."""
import csv,math,itertools
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'trial'
def read(name,fields):
    with (folder/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f))[1:]
    keys=[tuple(r[:fields]) for r in rows]
    assert len(keys)==len(set(keys)),name+' duplicate'
    return dict(zip(keys,[r[fields:] for r in rows]))
def val(s):
    x=float(s)
    if not math.isfinite(x):raise ValueError(s)
    return x
def run():
    g0=read('G0',3)
    g4=read('G4',4)
    arms=('FR','RR','RL','FL')
    groups=['初测','往返200次后']
    states={'中位':0,'收X':60,'收Z':-60}
    assert set(g0)==set(itertools.product(arms,['0','60','-60'],['正向','反向']))
    assert set(g4)==set(itertools.product(groups,states,['从下方','从上方'],map(str,range(1,11))))
    moments={}; measured={}; deviations=[]
    for idx,r in g0.items():
        if not all(r[:2]):continue
        a,b=map(val,r[:2])
        assert a>0 and b>=0
        moments[idx]=a*b
        if r[2] and abs(val(r[2])-a*b)>.05:deviations.append(('torque',idx))
    for idx,r in g4.items():
        if not all(r[:8]):continue
        a=[(-1)**k*val(x) for k,x in enumerate(r[:4])]
        target=states[idx[1]]
        measured[idx]=a
        assert val(r[5])>=0 and all(r[k] in ['是','否'] for k in (4,6,7))
        if max(abs(y-target) for y in a)>(3 if target else 2):deviations.append(('angle',idx))
        if max(a)-min(a)>4:deviations.append(('spread',idx))
        if r[4]!='否' or val(r[5])>12 or r[6]!='否' or r[7]!='是':deviations.append(('handling',idx))
    print('G0',len(moments),'/ 24, G4',len(measured),'/ 120')
    if len(moments)==24:
        for a in (0,60,-60):
            force=sum(max(moments[(arm,str(a*(-1)**i),k)] for k in ('正向','反向')) for i,arm in enumerate(arms))
            print('angle',a,'joint friction only, N',force/(10*math.cos(math.radians(a))))
    if len(measured)==120:
        for group in groups:
            for i,arm in enumerate(arms):
                x=[p[i] for key,p in measured.items() if key[0]==group]
                if min(x)>-60 or max(x)<60:deviations.append(('travel',group,arm))
    for issue in deviations:print(issue)
    print('INCOMPLETE' if len(moments)!=24 or len(measured)!=120 else
          'REVIEW' if deviations else 'NUMERICAL CHECKS PASS. Inspect wear and print fit manually.')
if __name__=='__main__':run()
