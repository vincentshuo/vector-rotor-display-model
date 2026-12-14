"""V3 removable linkage. Keep v2 native inputs read-only."""
from pathlib import Path
import sys, json, os, tempfile
V=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(V.parent/'scripts'))
from build_joint_parts import *
from build_hardware import screw
from inspect_baseline_parts import inspect
from sw_review import run_review
CAD=V/'cad'
AUD=V/'audit'
NAMES={15:'P15_PhaseCrank',16:'P16_Beam',17:'P17_Slot',18:'P18_Carriage',19:'P19_Guide',20:'P20_Click',
       10:'HW_M3x10_Core', 160:'HW_M3x16'}
def path(k):return CAD/('VR3_'+NAMES[k]+'.SLDPRT')
def dump(name,data):(AUD/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
def poly(m,name,ax,a,b,points,cut=False):
    return extrude(m,name,ax,a,b,lambda s:s.polygon(points,coordinate_dimensions=True),dense=True,cut=cut)
def box(m,name,ax,a,b,u,v,w,h,cut=False):
    extrude(m,name,ax,a,b,lambda s:s.rectangle((u,v),(w,h)),cut=cut,dense=True)
def holes(m,name,ax,a,b,pts,d=3.3,cut=True):
    extrude(m,name,ax,a,b,lambda s:circles(s,pts,d),cut=cut,dense=True)
def crank(m):
    poly(m,'Arch over diagonal duct rib','Z',15.5,17.5,
        [(54.7,-2),(56,-3.5),(60,-3.5),(61.2,-2.3),(61.2,7.8),(65.8,7.8),
         (65.8,-2.3),(67,-3.5),(77.5,-3.5),(79,-2),(79,2),(77.5,3.5),(71,3.5),
         (68,6.5),(68,9),(66.8,10.2),(56.2,10.2),(54.7,8.7)])
    holes(m,'Two shared flange screws','Z',15.5,17.5,[(58,0),(69,0)])
    poly(m,'Crank return around nose','X',76,79,[(-3,16),(3,16),(3,9),(1.4,7.4),(-1.4,7.4),(-3,9)])
    holes(m,'Eccentric pin R10','X',79,85,[(0,10)],3.2,False)
    poly(m,'Centre witness for slot plane','X',76,76.45,[(0,10),(-1,12),(1,12)],True)

def slot(m):
    poly(m,'Vertical follower plate','X',80,84,[(-52,-5),(-50,-7),(-12,-4),(-4,-10),
         (-3.5,-13.6),(2,-13.6),(3.5,-12.1),(3.5,12.1),(2,13.6),(-3.5,13.6),(-4,10),
         (-12,4),(-50,7),(-52,5)])
    box(m,'Horizontal pin travel','X',80,84,-1.7,-10.6,1.7,10.6,True)
    holes(m,'Round ends','X',80,84,[(0,-10.6),(0,10.6)],3.4)
    holes(m,'Axial draw screw','X',80,84,[(-46,0)])
    extrude(m,'Anti rotation jaws','X',76.5,80,lambda s:[
        s.rectangle((-50,5.2),(-42,6.6)),s.rectangle((-50,-6.6),(-42,-5.2))],dense=True)

def fastener(m):
    screw(m,6)
    holes(m,'Four millimetre thread core','Y',-6,-10,[(0,0)],2.75,False)

def review_part(m,k):
    record=inspect(m,path(k))
    if k in (10,160):
        record['print_template_status']=record['status']
        record['criteria']='hardware: 1 solid, positive volume, fully defined, healthy features, nominal length'
        passed=(record['solid_bodies']==1 and record['volume_mm3']>0 and
                record['sketches']['status']=='pass' and len(record['standard_features'])>=3 and
                all(not r['warning'] and not r['error'] for r in record['standard_features']) and
                abs(record['bbox_mm'][1]+(10 if k==10 else 16))<.01)
        record['status']='pass' if passed else 'review_required'
    return record

def build(ids):
    jobs={15:crank,17:slot,10:fastener,160:lambda m:screw(m,16)}
    jobs.update(globals().get('extra',{}))
    with SolidWorksSession(version=2026,max_documents=52) as ss:
        require(not ss._documents(),'close project docs first')
        old=ss.sw.GetUserPreferenceToggle(10)
        ss.sw.SetUserPreferenceToggle(10,False)
        ss.sw.CommandInProgress=True
        try:
            for k in ids:
                dest=path(k)
                require(not dest.exists(),str(dest))
                print('BUILD',dest,flush=True)
                m=ss.new_part()
                try:
                    m.ActiveView.EnableGraphicsUpdate=False
                    m.FeatureManager.EnableFeatureTree=False
                    jobs[k](m)
                    if k not in (10,160):register_globals(m)
                    m.FeatureManager.EnableFeatureTree=True
                    m.ActiveView.EnableGraphicsUpdate=True
                    color=(163,172,180) if k in (10,160) else ORANGE if k==20 else GRAPHITE
                    require(set_document_appearance(m,color),'colour')
                    m.ClearSelection2(True)
                    m.ShowNamedView2('',7)
                    m.ViewZoomtofit2()
                    check=review_part(m,k)
                    print('check',check['status'],check['size_mm'],check['volume_mm3'])
                    dump(dest.stem+'.json',check)
                    require(check['status']=='pass','BRep')
                    require(ss.save(m,dest) and dest.stat().st_size>0,'save')
                finally:
                    m.FeatureManager.EnableFeatureTree=True
                    m.ActiveView.EnableGraphicsUpdate=True
                    ss.close(m)
        finally:
            ss.sw.SetUserPreferenceToggle(10,old)
            ss.sw.CommandInProgress=False

def beam(m):
    poly(m,'Load path and stepped tongue','Z',-5,5,[(-6,-48),(14,-48),(14,-52),(80,-52),(80,-40),(14,-40),(14,-43),(-6,-43)])
    holes(m,'Carriage shoulder mounting','Y',-48,-43,[(2,0)])
    holes(m,'Follower fixing bore','X',80,71.5,[(-46,0)])
    box(m,'Nut access across beam','Z',-5,5,73.5,-48.825,76.15,-43.175,True)
    extrude(m,'Paired light wells','Z',-5,5,lambda s:[s.polygon([(x,-49),(x+18,-49),(x+19,-43),(x+1,-43)],coordinate_dimensions=True) for x in [19,44]],cut=True,dense=True)

def carriage(m):
    poly(m,'Open spider around rear spine','Y',-52,-48,[(-35,-30),(-30,-35),(-15,-35),(-15,8),
        (15,8),(15,-35),(30,-35),(35,-30),(35,30),(30,35),(15,35),(15,45),(13,47),
        (-13,47),(-15,45),(-15,35),(-30,35),(-35,30)])
    box(m,'Rear guide sleeve','Y',-53,-39,-10,9,10,20)
    box(m,'Square rail running fit','Y',-53,-39,-6.25,12.75,6.25,25.25,True)
    extrude(m,'Detent tip relief','Y',-52,-48,lambda s:[s.rectangle((k*6,20.5),(k*9.5,26.5)) for k in (1,-1)],dense=True,cut=True)
    holes(m,'Four outrigger seats','Y',-52,-48,[(a*38/2**.5,b*38/2**.5) for a in (-1,1) for b in (-1,1)])
    holes(m,'Detent cartridge holes','Y',-52,-48,[(-10,42),(10,42)])
    # Shoulders limit yaw alongside each tongue, clear of the root bolt.
    def keys(s):
        for ang in (45,135,225,315):
            t=radians(ang)
            s.polygon([(r*sin(t)-z*cos(t),r*cos(t)+z*sin(t)) for r,z in [(31,5.25),(41,5.25),(41,7),(31,7)]],coordinate_dimensions=True)
    extrude(m,'Tongue registration ledges','Y',-48,-45,keys,dense=True)
    feet(m)

def feet(m):
    extrude(m,'Lower travel stop lands','Y',-53,-55.6,lambda s:[
        s.rectangle((k*6.6,9.5),(k*9.7,19.5)) for k in (-1,1)],dense=True)

def guide(m):
    poly(m,'Underslung rail foot','Y',-25,-22,[(-22,15),(-20,13),(-15,13),(-13,15),(13,15),(15,13),(20,13),(22,15),(22,21),(17,26),(-17,26),(-22,21)])
    holes(m,'Front tray fasteners','Y',-25,-22,[(-18,18),(18,18)])
    box(m,'Square linear guide','Y',-25,-64,-6,13,6,25)
    box(m,'Upper carriage stop','Y',-25,-29.6,-8.5,11,8.5,19)
    def indents(s):
        for k in (-1,1):
            for a in (-46.3-5*3**.5,-46.3,-46.3+5*3**.5):
                s.polygon([(k*6.1,a-2.5),(k*5.25,a-1.65),(k*5.25,a+1.65),(k*6.1,a+2.5)],coordinate_dimensions=True)
    extrude(m,'Three opposed detent pairs','Z',25,20.8,indents,cut=True,dense=True)

def click(m):
    poly(m,'Finger pad','Y',-48,-44.6,[(-14,39),(14,39),(14,44),(12,46),(-12,46),(-14,44)])
    holes(m,'Mount to slide','Y',-48,-44.6,[(-10,42),(10,42)])
    extrude(m,'Twin cantilever beams','Y',-48,-44.6,lambda s:[
        s.rectangle((k*6.5,21.5),(k*8.5,39)) for k in (-1,1)],dense=True)
    extrude(m,'Bevelled followers','Y',-48,-44.6,lambda s:[
        s.polygon([(k*6.5,21.5),(k*5.4,22.4),(k*5.4,23.7),(k*6.5,24.6)],coordinate_dimensions=True) for k in (-1,1)],dense=True)
extra={16:beam,18:carriage,19:guide,20:click}

if __name__=='__main__':build(list(map(int,sys.argv[1:])))

