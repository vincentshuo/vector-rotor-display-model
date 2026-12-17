"""PLA flexure for v3. No edits to the released model."""
import sys, tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'scripts'))
from build_joint_parts import *
from inspect_baseline_parts import inspect,ROLLBACK_TARGETS
from export_stls import orient, inspect as mesh_check
from sw_review import run_review
from audit_joint_stack import place, hw, part, IDENTITY, LOCKNUT_CLOCKING, Y_TO_X, native_clearance, get_interference_detection
import math
name="VR3_P20_Click_PLA"
path=here/(name+'.SLDPRT')
stl=path.with_suffix('.stl')
def write(fn,data):
    (here/fn).write_text(json.dumps(data,indent=2,ensure_ascii=False,default=str),encoding='utf8')


rail=here.parent/'cad'/'VR3_P19_Guide.SLDPRT'
carriage=here.parent/'cad'/'VR3_P18_Carriage.SLDPRT'
def make(ss):
    pref=ss.sw.GetUserPreferenceToggle(10)
    try:
        ss.sw.SetUserPreferenceToggle(10,False)
        m=ss.new_part()
        m.ActiveView.EnableGraphicsUpdate=False
        m.FeatureManager.EnableFeatureTree=False
        extrude(m,'Finger pad','Y',-48,-44.6,lambda s:s.polygon([(-14,39),(14,39),(14,44),(12,46),(-12,46),(-14,44)],coordinate_dimensions=True),dense=True)
        extrude(m,'Slide fasteners','Y',-48,-44.6,lambda s:circles(s,[(-10,42),(10,42)],3.3),dense=True,cut=True)
        # Three-segment shoulders. Root width 1.85 at z=38.2, tip width 1.30.
        p=[(6.5,21.5),(7.8,21.5),(8.35,38.2),(8.46,38.60),(8.75,38.89),(9.15,39),(5.70,39),(6.10,38.89),(6.39,38.60),(6.50,38.20)]
        extrude(m,'Tapered PLA fingers with flared roots','Y',-48,-44.6,lambda s:[
            s.polygon([(k*x,z) for x,z in p],coordinate_dimensions=True) for k in (-1,1)],dense=True)
        extrude(m,'Bevelled followers','Y',-48,-44.6,lambda s:[
            s.polygon([(k*6.5,21.5),(k*5.4,22.4),(k*5.4,23.7),(k*6.5,24.6)],coordinate_dimensions=True) for k in (-1,1)],dense=True)
        register_globals(m)
        m.FeatureManager.EnableFeatureTree=True
        m.ActiveView.EnableGraphicsUpdate=True
        require(m.ForceRebuild3(False),'rebuild')
        require(set_document_appearance(m,ORANGE),'color')
        m.ClearSelection2(True)
        m.ShowNamedView2("",7)
        m.ViewZoomtofit2()
        require(ss.save(m,path),'save')
        ss.close(m)
    finally:ss.sw.SetUserPreferenceToggle(10,pref)
def audit(ss):
    m=ss.open(path,read_only=True,silent=True)
    ROLLBACK_TARGETS[name]='Tapered PLA fingers with flared roots'
    q=inspect(m,path)
    write('click.json',q)
    print(q['status'],len(q['standard_features']),q['size_mm'],flush=True)
    require(q['status']=='pass','part inspection')
    m.ViewZoomtofit2()
    with tempfile.TemporaryDirectory() as td:
        raw=Path(td)/stl.name
        old=ss.sw.GetUserPreferenceIntegerValue(78)
        tr=ss.sw.GetUserPreferenceToggle(71)
        prev={i:ss.sw.GetUserPreferenceDoubleValue(i) for i in (2,3)}
        try:
            ss.sw.SetUserPreferenceToggle(71,True)
            ss.sw.SetUserPreferenceIntegerValue(78,3)
            ss.sw.SetUserPreferenceDoubleValue(2,.000006)
            ss.sw.SetUserPreferenceDoubleValue(3,.05235987756)
            require(ss.export(m,raw),'export')
        finally:
            ss.sw.SetUserPreferenceToggle(71,tr)
            for i,v in prev.items():ss.sw.SetUserPreferenceDoubleValue(i,v)
            ss.sw.SetUserPreferenceIntegerValue(78,old)
        orient(raw,stl,'+Y')
        mesh=mesh_check(stl,'+Y',q['volume_mm3'])
        print(mesh,flush=True)
        require(mesh['passed'],'mesh')
        write('click_mesh.json',mesh)
    report,_=run_review(m,here/'review',basename=name,views=['isometric','front','top','right'],expected_outputs=[str(path),str(stl)])
    print(report['evaluation'],flush=True)
    ss.close(m)
def stack(ss):
    anchors=[('rail',rail,(0,0,0),IDENTITY)]
    moving=[('slide',carriage,(0,0,0),IDENTITY),('pad',path,(0,0,0),IDENTITY)]
    for x in [-10,10]:
        moving+=[('screw',hw('M3x10'),(x,-44.6,42),IDENTITY),('nut',hw('nut'),(x,-52,42),(1,0,0,0,-1,0,0,0,-1))]
    for f in dict.fromkeys(row[1] for row in anchors+moving):ss.open(f,silent=True,read_only=True)
    util=com(ss.sw,'GetMathUtility')
    rows=[]
    for dy in [0,5*3**.5,-5*3**.5]:
        m=ss.new_assembly()
        for key,p,(x,y,z),mat in anchors+moving:
            place(m,ss,util,p,(x,y+(0 if key=='rail' else dy),z),mat)
        require(m.ForceRebuild3(False),'stack rebuild')
        result=get_interference_detection(m)
        rows.append(dict(slide_y=dy,interference=result))
        print(dy,result,flush=True)
        write('click_stack.json',rows)
        ss.close(m)
        require(result['interference_count']==0,'stack')
if __name__=='__main__':
    with SolidWorksSession(version=2026,wait_seconds=90,max_documents=50) as ss:
        print(ss.connection_info,flush=True)
        require(not ss._documents(),'requires empty desktop')
        ss.sw.CommandInProgress=True
        try:
            if not path.exists():make(ss)
            audit(ss)
            stack(ss)
        finally:ss.sw.CommandInProgress=False
