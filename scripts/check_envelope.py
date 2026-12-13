"""Bound clearances of the tilted annulus to axis-aligned interval boxes, in mm."""
from pathlib import Path
import json,math
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
R=56/math.cos(math.pi/32)
def annulus_to_box(xlo,xhi,yhi,zlo,zhi):
    # Local radial u and transverse v, all four arms by reflection.
    u=(xhi+zhi)/math.sqrt(2)
    vmax=np.maximum(abs(xlo-zhi),abs(xhi-zlo))/math.sqrt(2)
    # t = y*cos(theta)+v*sin(theta) <= |v| for y<=0.
    # For t>=0 the in-plane distance to motor is >= hypot(100-u,y).
    # For t<0, distance^2 = (sqrt(D^2-t^2)-R)^2+(17.5-t)^2
    # decreases up to t=0 when the projected point lies outside R.
    radial=np.maximum(0,np.hypot(100-u,yhi)-R)
    return np.hypot(radial,np.maximum(0,17.5-vmax))

def bound(half_width,lower,upper,limits):
    # Absolute X,Z cover all azimuths. Each 0.25 mm box wholly contains its
    # corresponding slice of the outer hull. Holes only increase clearance.
    step=.25
    xx,zz=np.meshgrid(np.arange(0,half_width,step),np.arange(0,44,step))
    result=999
    for y in np.arange(lower,upper,step):
        zmax=limits(y,y+step)
        valid=zz<zmax
        x,z=xx[valid],zz[valid]
        result=min(result,float(annulus_to_box(x,x+step,y+step,z,z+step).min()))
    return result

def evaluate():
    spine=bound(13,-65,-22,lambda a,b:max(abs(a+22) if a>=-60 else 38+(-60-a)*.6,abs(b+36)))
    tray=bound(22,-22,-17,lambda a,b:22)
    return {'outer_radius_mm':R,'main_wall_mm':[3.5,R-52.5],
        'table_clearance_lower_bound_mm':75-R,'plinth_clearance_lower_bound_mm':65-R,
        'spine_clearance_lower_bound_mm':spine,'tray_clearance_lower_bound_mm':tray,
        'yoke_to_spine_lower_bound_mm':98.05-(41+13)/math.sqrt(2),
        'adjacent_ring_conservative_gap_mm':100*math.sqrt(2)-2*math.hypot(R,26.5)}
if __name__=='__main__':
    r=evaluate()
    print(r)
    assert r['spine_clearance_lower_bound_mm']>30 and r['outer_radius_mm']<=56.5
    (ROOT/'cad'/'envelope-bounds.json').write_text(json.dumps(r,indent=2),encoding='utf8')
