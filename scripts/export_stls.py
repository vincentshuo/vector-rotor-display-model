"""Orient native millimetre meshes, then check the actual on-disk triangles."""
import json, tempfile, sys
from pathlib import Path
from collections import Counter
import numpy as np
from verify_joint import ROOT, PARTS, SolidWorksSession, require
out=ROOT/'manufacturing'/'stl_full'
out.mkdir(exist_ok=True)
dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')])
def orient(raw,path,axis):
    data=raw.read_bytes()
    mesh=np.frombuffer(data,dtype=dtype,offset=84).copy()
    require(len(mesh)==int.from_bytes(data[80:84],'little'),'binary STL size')
    order,sign={'+X':([1,2,0],[1,1,1]),'-X':([1,2,0],[1,-1,-1]),
          '+Y':([0,2,1],[1,-1,1]),'-Y':([0,2,1],[1,1,-1])}[axis]
    code=path.stem.split('_')[1]
    if code in ('P08A','P08B','P14'):
        pts=mesh['p'].reshape(-1,3).astype(float)
        x,y,z=pts.T
        radius=np.hypot(x-64,z)
        if code=='P14':
            data2={'max_radius_mm':float(radius.max()),'endpoint_table_gap_mm':float(75-abs(z).max()),
                'max_height_mm':float(y.max()),'min_belt_radius_mm':float(radius[(y>=18)&(abs(x-64)>2)].min()),
                'max_strut_height_inside_R51':float(y[radius<51].max())}
        else:
            data2={'max_radius_mm':float(radius.max()),'minimum_y_mm':float(y.min()),'radial_gap_mm':float(52.5-radius.max())}
        (out.parent/(code+'-sweep.json')).write_text(json.dumps(data2,indent=2),encoding='utf8')
    for f in ['n','p']:
        mesh[f]=mesh[f][...,order]*sign
    mesh['p']-=mesh['p'].min(axis=(0,1))
    path.write_bytes(data[:84]+mesh.tobytes())

def inspect(path,axis,ref):
    p=np.fromfile(path,dtype=dtype,offset=84)['p'].astype(float)
    a,b,c=p.transpose(1,0,2)
    area=np.cross(b-a,c-a)
    v=(a*area).sum()/6
    verts,idx=np.unique(p.reshape(-1,3),return_inverse=True,axis=0)
    edges=Counter((x,y) for i,j,k in idx.reshape(-1,3).tolist() for x,y in [(i,j),(j,k),(k,i)])
    unmatched=sum(n!=1 or edges[y,x]!=1 for (x,y),n in edges.items())
    degenerate=int((np.linalg.norm(area,axis=1)<1e-10).sum())
    size=np.ptp(verts,axis=0)
    return dict(file=path.name,up=axis,triangles=len(p),size_mm=size.tolist(),volume_mm3=float(v),
        delta_percent=float(100*(v/ref-1)),bad_edges=unmatched,degenerate=degenerate,
        passed=bool(not unmatched and not degenerate and size.max()<=150 and abs(v/ref-1)<.02))

def run():
    rows=[]
    with SolidWorksSession(version=2026,max_documents=42) as ss, tempfile.TemporaryDirectory() as temp:
        for info in json.loads((ROOT/'cad/brep-verification.json').read_text())['parts']:
            path=PARTS/info['part']
            axis={'P03':'-Y','P05':'+X','P06':'-X','P12':'+Y','P13':'+X','P14':'-Y'}.get(path.stem.split('_')[1],'+Y')
            dest=out/(path.stem+'.stl')
            if not dest.exists() or '--refresh' in sys.argv:
                m=ss.open(path,silent=True,read_only=True)
                raw=Path(temp)/dest.name
                old=ss.sw.GetUserPreferenceIntegerValue(78)
                translate=ss.sw.GetUserPreferenceToggle(71)
                prev={i:ss.sw.GetUserPreferenceDoubleValue(i) for i in (2,3)}
                try:
                    ss.sw.SetUserPreferenceToggle(71,True)
                    ss.sw.SetUserPreferenceIntegerValue(78,3)
                    ss.sw.SetUserPreferenceDoubleValue(2,0.000006)
                    ss.sw.SetUserPreferenceDoubleValue(3,0.05235987756)
                    require(ss.export(m,raw),path.name)
                finally:
                    ss.sw.SetUserPreferenceToggle(71,translate)
                    for k,v in prev.items():
                        ss.sw.SetUserPreferenceDoubleValue(k,v)
                    ss.sw.SetUserPreferenceIntegerValue(78,old)
                ss.close(m)
                orient(raw,dest,axis)
            rows.append(inspect(dest,axis,info['volume_mm3']))
            print(rows[-1],flush=True)
    (out.parent/'mesh-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    require(len(rows)==13 and all(row['passed'] for row in rows),'Check meshes')

if __name__=='__main__':
    run()
