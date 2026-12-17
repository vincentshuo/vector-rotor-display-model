from pathlib import Path
import numpy as np, math,json,glob,os
from PIL import Image
import moderngl as gl
from functools import lru_cache
home=Path(__file__).resolve().parent
os.chdir(home.parents[1])
temp=home/'tmp/pdfs'
temp.mkdir(parents=True,exist_ok=True)
(home/'output/pdf').mkdir(parents=True,exist_ok=True)
a=np.array
I=np.eye(3); O=a([0.,0.,0.]);X,Y,Z=I
def unit(v):return v/np.linalg.norm(v)
def H(i):
 t=np.deg2rad(45+90*i);s,c=np.sin(t),np.cos(t)
 return a([[s,0,c],[0,1,0],[-c,0,s]])
def R(t):
 s,c=math.sin(math.radians(t)), math.cos(math.radians(t))
 return a([[1,0,0],[0,c,s],[0,-s,c]])
D=np.diag([1,-1,-1]);U=a([-Y,X,Z]);L=a([Z,-X,-Y])
box={};M={}
for p in json.load(open('cad/brep-verification.json'))['parts']+[json.load(open(f)) for f in glob.glob('v3/audit/VR3_P*.json')]:
 k=p['part'].split('_')[1][1:].lstrip('0')
 if k.isdigit():k=int(k)
 f=next(Path('v3/trial' if p['part'].startswith('VR3') else 'manufacturing/stl_full').glob(p['part'].split('.')[0]+'.stl'))
 m=np.fromfile(f,dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')]),offset=84)['p'].astype(float)
 mat={3:a([X,Z,-Y]),5:a([Y,Z,X]),6:a([Y,-Z,-X]),13:a([Y,Z,X]),14:a([X,Z,-Y]),15:D,16:I,17:a([Y,-Z,-X]),19:a([X,Z,-Y])}.get(k,a([X,-Z,Y]))
 m=m@mat
 mid=a(p['bbox_mm']).reshape(2,3).mean(0)
 m+=mid-(m.min((0,1))+m.max((0,1)))/2
 if k in ['8A','8B']:
  pts=m.reshape(-1,3);b=pts[np.abs(pts[:,1]-np.median(pts[:,1]))<5];b=pts[(np.abs(pts[:,0]-64)<3)&(np.abs(pts[:,2])<3)]
  j=b[np.abs(b[:,1]-np.min(b[:,1]))<.0001]
  m+=a([64,20.2,0])-(j.min(0)+j.max(0))/2
  print(k,(j.min(0)+j.max(0))/2)
 M[k]=m
retro=home.parent/'pla20'
for key,file,mat in [(20,'VR3_P20_Click_PLA',a([X,-Z,Y]))]:
    audit=json.loads((retro/'click.json').read_text(encoding='utf8'))
    assert audit['status']=='pass'
    box_mm=a(audit['bbox_mm']).reshape(2,3)
    tri=np.fromfile(retro/(file+'.stl'),dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')]),offset=84)['p'].astype(float)@mat
    M[key]=tri+box_mm[0]-tri.min((0,1))
    assert np.allclose(M[key].max((0,1)),box_mm[1],atol=.002)
def tube(r,h,t,l,n=36,j=0,r2=None):
 q=np.arange(n)*np.pi*2/n+np.pi/6
 def rim(rad,y):return np.stack([rad*np.cos(q),q*0+y,rad*np.sin(q)],axis=1)
 rows=[rim(r,h),rim(r if r2 is None else r2,t),rim(l,t),rim(l,h)]
 return np.vstack([np.stack(v,1) for b,d in zip(rows,rows[1:]+rows[:1]) for v in [(b,d,np.roll(d,-1,0)),(b,np.roll(d,-1,0),np.roll(b,-1,0))]])
for length in (8,10,12,16,20,30,35):
 M['s'+str(length)]=np.vstack([tube(1.5,-length,0,0),tube(2.75,0,3,1.45),tube(1.45,0,1.8,0,6)]+[tube(1.52,-i-.18,-i,1.46,r2=1.39) for i in np.arange(0,length,.5)])
M['n']=tube(5.5/np.sqrt(3),0,2.4,1.5,6)
M['l']=np.vstack([tube(5.5/np.sqrt(3),0,3,1.5,6),tube(2.75,3,4,1.5,r2=2.35)])
M['w']=tube(3.5,0,.5,1.6)
def center(k):return (M[k].min((0,1))+M[k].max((0,1)))/2
def color(k):
 return 'ecf2f6' if k in (2,3,14) else 'ff602d' if k in (4,9,20) else '485969' if k in (1,5,6,7,12,13,15,16,17,18,19,'8A','8B') else 'a9bdcc'
def item(k,p=O,r=I,c=None):return k,a(p),r,c or color(k)
def move(items,t=O,r=I,c=None):return [(k,p@r+t,q@r,c or co) for k,p,q,co in items]
def one(k,t=O,c=None):return [item(k,t,I,c)]
def bolts(k,pts,r=I,c=None):return [item(k,p,r,c) for p in pts]
def radial(items,i):return move(items,36*H(i)[0],H(i))
def four(items):return sum([radial(items,i) for i in range(4)],[])
def arm():return one(5)+bolts('s12',[(4,0,z) for z in (-10,10)],U)+bolts('n',[(-7.4,0,z) for z in (-10,10)],U)
def shell(k,y,r=I):return bolts(k,[(x,y,z) for x,z in [(0,31.5),(0,-31.5),(31.5,0),(-31.5,0)]],r)
def pair(k,y,x,z=0,r=I):return bolts(k,[(i*x,y,z) for i in (-1,1)],r)
def ear(s,k,d):return bolts(k,[(x,0,s*d) for x in (58,69)],a([X,Z*s,-Y*s]))
def crank(s):return [item(15,O,I if s>0 else D)]
def prop(s):return one('8A' if s<0 else '8B')+one(9)+one('w',[64,23.8,0])+one('s20',[64,24.3,0])
pivot=[item('n',[40,0,0],L),item('w',[69,0,0],U),item('s35',[69.5,0,0],U)]
pod=one(6)+one('n',[64,4.5,0])+one(7)
def rotor(s):return pod+one(14)+ear(-s,'s8',15.5)+ear(s,'s10',17.5)+crank(s)+prop(s)
lower=one(2)+pair('n',-14.5,18,18)+pair('n',-14.5,18,-18)
upper=one(3)+one(4)+pair('s10',17,10.5)+pair('n',9.6,10.5)
core=one(1)+lower+upper+shell('n',-15.9)+shell('s30',13.7)
frame=core+four(arm())
base=one(12)+one(13)+pair('s10',-70,7,-33.5,D)+pair('n',-62.5,7,-33.5)
beam=one(16)+one('s12',[2,-43,0])+one('n',[2,-52,0],None)
beam[-1]=item('n',[2,-52,0],D)
# Check physical interpretation of nut origin against original assembly
slot=one(17)+[item('s12',[84,-46,0],U),item('n',[73.7,-46,0],U)]
pad=one(20)+pair('s10',-44.6,10,42)+pair('n',-52,10,42,D)
slide=one(18)+pad+four(beam)
mount=one(19)+pair('s16',-25,18,18,D)+pair('s10',-19,18,-18,D)
def full(theta=0):
 parts=frame+base+mount+move(slide+four(slot),Y*10*np.sin(np.deg2rad(theta)))
 for i in range(4):
  s=(-1)**(i+1)
  parts+=radial(pivot+move(rotor(s),O,R(-s*theta)),i)
 return parts
if __name__=='__main__':
 from collections import Counter
 print(len(full()),Counter(p[0] for p in full()))
 for k,v in M.items():print(k,v.min((0,1)).round(2),v.max((0,1)).round(2))
