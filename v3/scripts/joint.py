"""Single-input crank to horizontal slot, tested without controlling the output."""
from parts import *
from build_full_assembly import *
from smoke_tilt import flat_x_face,open_checked
from check_full_motion import tilt_angle,interference_at,get_path_stem
from contextlib import contextmanager
import time
JIG=CAD/'VR3_TEST_Slot.SLDASM'
PEAK=5*math.sqrt(3)
FLIP=(1,0,0,0,-1,0,0,0,-1)

@contextmanager
def session():
    with SolidWorksSession(version=2026,max_documents=65) as ss:
        require(not ss._documents(),'require an empty CAD desktop')
        ss.sw.CommandInProgress=True
        try:yield ss
        finally:ss.sw.CommandInProgress=False

def load_all(ss,paths):
    for dest in dict.fromkeys(paths):
        require(dest.exists(),str(dest))
        ss.open(dest,silent=True,read_only=True)

def vertex(c):
    body=get_component_model(c,resolve=False).GetBodies2(0,False)[0]
    hit=[v for v in com(body,'GetVertices') if math.dist(com(v,'GetPoint'),(.076,0.,.010))<1e-7]
    require(len(hit)==1,'Pin centre witness '+str(len(hit)))
    return get_assembly_entity(c,hit[0])

def slotmate(m,crank,slot,name):
    # One point-to-plane equation leaves the pin free to slide transversely.
    mate(m,name+' pin centre in slot',0,vertex(crank),reference_plane(slot,'Top Plane'))

def rail(m,ground,slider):
    for key in ['Right Plane','Front Plane']:
        mate(m,'Slider '+key,0,reference_plane(ground,key),reference_plane(slider,key),align=0)

def drive(m,ss,slider,goal,mode=2,*,virtual_stop_probe=False):
    require(abs(goal)<=(9.5 if virtual_stop_probe else 9.4),'trial stroke exceeded')
    diff=goal*.001-component_matrix(slider)[10]
    if abs(diff)<1e-8:return True
    n=max(3,math.ceil(abs(diff)/.0008))
    utility=com(ss.sw,'GetMathUtility')
    utility._FlagAsMethod('CreateTransform')
    delta=utility.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,(*IDENTITY,0.,diff/n,0.,1.,0.,0.,0.)))
    d=com(m,'GetDragOperator')
    require(d.AddComponent(slider,False),'drag selection')
    d.TransformType=0
    d.DragMode=mode
    d.CollisionDetectionEnabled=False
    d.DynamicClearanceEnabled=False
    d.UseAbsoluteTransform=False
    d._FlagAsMethod('Drag')
    require(com(d,'BeginDrag'),'begin')
    try:
        for _ in range(n):ok=bool(d.Drag(delta))
    finally:require(com(d,'EndDrag'),'end')
    return ok

def set_up(m):
    m.ClearSelection2(True)
    m.ShowNamedView2('',7)
    m.ViewZoomtofit2()
    m.GraphicsRedraw2()

def prove(m,ss):
    cs={get_path_stem(c):c for c in m.GetComponents(True)}
    slot=cs[path(17).stem];pod=cs[P06]
    data=[]
    for u in [0,5,PEAK,0,-5,-PEAK,0]:
        ok=drive(m,ss,slot,u)
        require(m.ForceRebuild3(False),'rebuild')
        y=component_matrix(slot)[10]*1000
        ang=tilt_angle(pod,90)
        err=mate_errors(m)
        report=interference_at(m)
        print('command, readback, tilt, drag, mate, contact',u,y,ang,ok,err,report['structural_count'])
        data.append(dict(u=u,mm=y,angle=ang,drag=ok,errors=err,contacts=report))
        dump('joint.json',data)
        require(abs(u-y)<.001 and abs(ang+math.degrees(math.asin(u/10)))<.01 and not err and not report['structural_count'],'joint motion')
    return data

def build(ss):
    load_all(ss,[part(P05),part(P06),part(P14),path(15),path(17),path(10),hw('M3x8')])
    m=ss.new_assembly()
    arm=place(m,ss,part(P05),fixed=True)
    pod=place(m,ss,part(P06))
    mate(m,'Journal',1,cylinder(arm,6,(1,0,0)),cylinder(pod,6.125,(1,0,0)))
    mate(m,'End play',5,flat_x_face(arm,44),flat_x_face(pod,44.25),distance=.25,align=1)
    add_centered_limit_angle(m,reference_plane(arm,'Front Plane'),reference_plane(pod,'Top Plane'),reference_plane(arm,'Right Plane'),'Bearing limits')
    ring=place(m,ss,part(P14)); lock(m,'Shroud',pod,ring)
    crank=place(m,ss,path(15));lock(m,'Crank',pod,crank)
    for k in (-1,1):
        for x in (58,69):
            bolt=place(m,ss,path(10) if k==1 else hw('M3x8'),(x,0,17.5 if k==1 else -15.5),(1,0,0,0,0,k,0,-k,0))
            lock(m,f'Ear {k} {x}',pod,bolt)
    slot=place(m,ss,path(17))
    rail(m,arm,slot)
    slotmate(m,crank,slot,'Bench')
    prove(m,ss)
    set_up(m)
    require(not JIG.exists() and ss.save(m,JIG),'save fixture')

if __name__=='__main__':
    if not JIG.exists():
        with session() as ss:build(ss)
    with session() as ss:
        m,w=open_checked(ss,JIG,allow_needs_regen=True)
        print('reopen',w)
        report=prove(m,ss)
        dump('joint-reopen.json',dict(warnings=w,errors=0,readbacks=report))

