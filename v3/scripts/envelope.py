"""Independent support function of four v2 ducts and conservative slot checks, mm."""
from pathlib import Path
import numpy as np,json
v=Path(__file__).resolve().parents[1]
src=v.parent/'manufacturing'
dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')])
mesh=np.fromfile(next((src/'stl_full').glob('*P14*.stl')),dtype=dtype,offset=84)
x,z,ny=np.unique(mesh['p'].reshape(-1,3),axis=0).astype(float).T
x+=44; z-=56; y=26.5-ny
peak=5*np.sqrt(3)
def measure(u):
    s=u/10;c=np.sqrt(1-s*s)
    axes=[];top=-100;low=100
    for i,azimuth in enumerate((45,135,225,315)):
        a=np.deg2rad(azimuth)
        q=s*(-1)**i
        tangent=z*c+y*q
        vertical=y*c-z*q
        axes.append([np.sin(a)*x-np.cos(a)*tangent,np.cos(a)*x+np.sin(a)*tangent])
        top=max(top,np.max(vertical));low=min(low,np.min(vertical))
    dx,dz=np.ptp(np.stack(axes),axis=(0,2))
    # Both tips. Farthest edge of finite 3.4 mm tip from the closest groove centre.
    edge=min(abs(u),abs(u-peak),abs(u+peak))+1.7
    required=max(0.,.60-np.clip(2.40-edge,0.,.75))
    # Upper bound for P17 in its own pod frame. P16 always below.
    upper=(u+3.5)*c+abs(s)*13.6
    return dict(u=u,ring_span_X=dx,ring_span_Z=dz,ring_top=top,ring_bottom=low,
        height_including_base_max=75+max(top,29.8*c+6*abs(s),20),
        slot_high_in_pod_upper=upper,blade_gap_lower=19.70-upper,
        P20_tip_outward_required=required,lower_stop_gap=9.4+u,upper_stop_gap=9.4-u,clearance_below_screw=10+u)
samples=[measure(u) for u in sorted(set([i/10 for i in range(-94,95)]+[peak,-peak]))]
limits={k:[min(r[k] for r in samples),max(r[k] for r in samples)] for k in samples[0]}
out=dict(source='P14 v2 STL, all four transform signs + - + -, not a whole-assembly collision check',
         samples=len(samples),extrema=limits,detents=[measure(k) for k in (peak,0.,-peak)])
print(out)
(v/'audit'/'envelope.json').write_text(json.dumps(out,indent=2)+'\n')

