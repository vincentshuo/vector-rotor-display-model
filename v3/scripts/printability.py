"""Screen oriented STL faces for bed area and downward facets. No slicing estimate."""
from pathlib import Path
import numpy as np,json
v=Path(__file__).resolve().parents[1]
dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')])
def clearance_grid(tris,n,area,axis,k,pitch=.4):
    # Sample vertical rays, pairing each steep lower face with bed or last solid below.
    axes=[i for i in range(3) if i!=axis]+[axis]
    q=tris[:,:,axes].copy(); q[:,:,2]*=k
    q-=q.min(axis=(0,1))
    hits={}
    for i,(a,b,c) in enumerate(q):
        if abs(n[i,axis])<1e-9:continue
        bounds=q[i,:,:2]
        lo=np.floor(bounds.min(axis=0)/pitch).astype(int)
        hi=np.ceil(bounds.max(axis=0)/pitch).astype(int)
        xx,yy=np.mgrid[lo[0]:hi[0],lo[1]:hi[1]]
        x,y=(xx+.371)*pitch-a[0],(yy+.619)*pitch-a[1]
        b=b-a;c=c-a;det=b[0]*c[1]-c[0]*b[1]
        u=(x*c[1]-y*c[0])/det;w=(y*b[0]-x*b[1])/det
        inside=(u>=0)&(w>=0)&(u+w<=1)
        z=a[2]+u[inside]*b[2]+w[inside]*c[2]
        rising=n[i,axis]*k>0
        steep=-n[i,axis]*k>area[i]*(np.sqrt(.5)+1e-6)
        for a1,b1,z1 in zip(xx[inside],yy[inside],z):
            hits.setdefault((a1,b1),[]).append((z1,rising,steep))
    gaps=[]
    for ray in hits.values():
        last=0.
        for z1,up,steep in sorted(ray):
            if up:last=z1
            if steep and z1-last>.001:gaps.append(z1-last)
    return dict(grid_mm=pitch,vertical_void_cm3=round(float(sum(gaps)*pitch*pitch/1000),3),
                max_gap_mm=round(float(max(gaps,default=0.)),3))

def audit(src):
    tris=np.fromfile(src,dtype=dtype,offset=84)['p'].astype(float)
    a,b,c=tris.transpose(1,0,2)
    normal=np.cross(b-a,c-a)*.5
    area=np.linalg.norm(normal,axis=-1)
    rows={}
    for axis,name in enumerate('XYZ'):
        for k in [1,-1]:
            heights=tris[:,:,axis]*k
            heights-=heights.min()
            bed=(heights.max(axis=1)<.001)
            down=-normal[:,axis]*k
            low=(down>area*(np.sqrt(.5)+1e-6)) & ~bed
            stats=clearance_grid(tris,normal,area,axis,k) if '_P18_' in src.stem else {}
            rows[('+' if k==1 else '-')+name]=dict(**stats,
                bed_mm2=round(float(area[bed].sum()),2),
                steep_projected_mm2=round(float(down[low].sum()),2),
                unsupported_face_height_max_mm=round(float(heights[low].max()),2) if low.any() else 0.,
                build_height_mm=round(float(heights.max()),2))
    return rows
out={p.stem:audit(p) for p in sorted((v/'trial').glob('*.stl'))}
for key,rows in out.items():print(key,[(a,item['bed_mm2'],item['steep_projected_mm2']) for a,item in rows.items()])
(v/'audit/printability.json').write_text(json.dumps(out,indent=2)+'\n')
