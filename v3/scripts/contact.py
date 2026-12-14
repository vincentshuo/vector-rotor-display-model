"""Sectional contact cross-check. Units mm. No constitutive model, no FEA."""
from pathlib import Path
import json,numpy as np
audit=Path(__file__).resolve().parents[1]/'audit'
pitch=5*np.sqrt(3)
def contact(u,ramp=2.4):
    # Rail and detent are prismatic over z=21.5..24.6. Midpoint quadrature through Y.
    dy=0.001
    yy=u-1.7+dy*(np.arange(3400)+.5)
    def rail(y):
        closest=np.minimum(abs(y),abs(abs(y)-pitch))
        return 6.-np.clip(ramp-closest,0.,.75)
    h=np.maximum(rail(yy)-5.4,0.)
    # One flat 1.3 mm land plus two triangular 0.9:1.1 approach ramps.
    volume=2*dy*np.sum(1.3*h+(.9/1.1)*h*h)
    # Translate each beam cross section according to an end load at the proximal edge of the land.
    length=39.-23.7
    z=np.linspace(21.5,39.,1751)
    t=(39.-z)/length
    shape=np.where(t<=1.,t*t*(3.-t)*.5,1.+1.5*(t-1.))
    x0=np.interp(z,[21.5,22.4,23.7,24.6,39.],[6.5,5.4,5.4,6.5,6.5])
    wall=max(rail(u-1.7),rail(u+1.7))
    travel=max(0.,wall-5.4)
    x=x0+travel*shape
    return dict(u=u,rigid_volume_mm3=volume,load_point_shift_mm=travel,
                free_tip_shift_mm=travel*max(shape),flex_gap_mm=min(x)-wall,
                relief_margin_mm=9.5-max(8.5+travel*shape[z<=26.5]),
                nominal_root_strain=3*2*travel/(2*length**2))
def check_dense(name,ramp):
    records=json.loads((audit/name).read_text(encoding='utf8'))['poses']
    assert len(records)==143
    assert all(not r['other_count'] and not r['errors'] and r['drag'] and r['max_error_deg']<.04 for r in records)
    diff=[abs(r['spring_overlap_mm3']-contact(r['mm'],ramp)['rigid_volume_mm3']) for r in records]
    return dict(n=len(records),max_error_mm3=max(diff),max_angle_error_deg=max(r['max_error_deg'] for r in records),
                spring_contacts=sum(r['spring_overlap_mm3']>0 for r in records))
rows=[contact(k) for k in sorted(set([i/10 for i in range(-94,95)]+[pitch,-pitch]))]
m=json.loads((audit/'motion.json').read_text())['poses']
checks=[]
for r in m:
    ref=contact(r['mm'])['rigid_volume_mm3']
    obs=r['spring_overlap_mm3']
    checks.append(dict(u=r['command'],predicted=ref,native=obs,error=abs(obs-ref)))
out=dict(model='Mirrored prismatic tips. Imposed cantilever deflection. No friction or load prediction.',
         sections=len(rows),raw_native_comparisons=checks,
         ranges={k:[min(p[k] for p in rows),max(p[k] for p in rows)] for k in rows[0]})
if (audit/'sweep.json').exists():
    out['sweep']=check_dense('sweep.json',2.4)
    assert out['sweep']['max_error_mm3']<.002
print(out)
(audit/'contact.json').write_text(json.dumps(out,indent=2)+'\n')
assert max(r['error'] for r in checks)<.001
assert min(p['flex_gap_mm'] for p in rows)>-1e-8 and min(p['relief_margin_mm'] for p in rows)>.25
