"""Collect full native window captures. Do not modify pixels or save display changes."""
from build_showcase import *
from verify_joint import JOINT,ROOT,rebuild_and_check
from smoke_tilt import open_checked
from PIL import ImageGrab
import sys
shots=ROOT/'evidence'/'screenshots'

def capture(ss,m,name):
    m.ClearSelection2(True)
    m.GraphicsRedraw2()
    time.sleep(1.1)
    require(com(ss.sw.ActiveDoc,'GetPathName')==com(m,'GetPathName'),'not active')
    window=com(com(ss.sw,'Frame'),'GetHWnd')
    screen=ImageGrab.grab(window=window)
    print(name,screen.size,flush=True)
    screen.save(shots/(name+'.png'))

def pose(m,number,angle=0,scale=1):
    m.ShowNamedView2("",number)
    time.sleep(.5)
    if angle:
        m.ActiveView.RotateAboutAxis(angle,0.,0.,0.,0.,1.,0.)
    m.ViewZoomtofit2()
    m.ActiveView.Scale2*=scale

def dial(ss):
    m=ss.open(JOINT/'VRQ_TEST_TiltJoint.SLDASM',silent=True)
    pod=next(c for c in m.GetComponents(True) if 'P06' in c.Name2)
    for theta,name in [(-60,'02_axial_tilt_neg60'),(0,'03_axial_tilt_0deg'),(60,'04_axial_tilt_pos60'),(90,'05_axial_tilt_90deg')]:
        rebuild_and_check(m,pod,theta,com(ss.sw,'GetMathUtility'),x_translation_mm=0.)
        pose(m,4,scale=.91)
        view=m.ActiveView
        shift=view.Translation3
        shift.ArrayData=VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,(0.,0.,0.))
        view.Translation3=shift
        capture(ss,m,name)
    ss.close(m)

def section(ss):
    m=ss.open(JOINT/'VRQ_TEST_FastenerStack.SLDASM',silent=True)
    m.ForceRebuild3(False)
    mgr=m.ModelViewManager
    data=com(mgr,'CreateSectionViewData')
    plane=next(f for f,_ in iter_feature_tree(m,False) if com(f,'GetTypeName2')=='RefPlane')
    print('cutting plane',plane.Name)
    data.FirstPlane=plane
    data.FirstOffset=0.
    data.ShowSectionCap=True
    data.KeepCapColor=False
    data.GraphicsOnlySection=False
    require(mgr.CreateSectionView(data),'section')
    pose(m,1)
    m.ViewZoomTo2(.013,-.027,0.,.098,.044,0.)
    capture(ss,m,'06_section_joint_stackup')
    com(mgr,'RemoveSectionView')
    ss.close(m)

def assembly(ss):
    m,_=open_checked(ss,ROOT/'cad'/'pack_and_go'/MAIN.name)
    pose(m,7,scale=1.10)
    capture(ss,m,'01_full_iso_0deg')
    pose(m,7,.46,1.18)
    capture(ss,m,'01b_full_oblique')
    from check_full_motion import set_pod_angles
    utility=com(ss.sw,"GetMathUtility")
    arms=controls(m)
    pose(m,5)
    m.ActiveView.RotateAboutCenter(-.51,.18)
    m.ViewZoomtofit2()
    m.ActiveView.Scale2*=1.18
    capture(ss,m,'01c_gallery')
    pose(m,4,scale=1.11)
    capture(ss,m,'13_monolith_side')
    pose(m,5,scale=1.07)
    capture(ss,m,'14_plan')
    m.ViewZoomTo2(-.072,-.05,-.060,.072,.05,.066)
    capture(ss,m,'12_windows_inscription')
    for a,fn in ((60,'10_iso_pos60'),(-60,'11_iso_neg60'),(None,'15_diagonal'),(0,None)):
        cmd={label:a if a!=None else (90 if i%2==0 else -90) for i,(label,*_) in enumerate(PODS)}
        print(set_pod_angles(m,utility,arms,cmd))
        if fn:
            pose(m,7,.39,1.12)
            capture(ss,m,fn)
    require(m.ShowExploded2(True,EXPLODE_NAME),'explode')
    pose(m,7,.46,1.21)
    capture(ss,m,'08_exploded_view')
    require(m.ShowExploded2(False,EXPLODE_NAME),'fold')
    for c in m.GetComponents(False):
        if get_path_stem(c) in (P03,P04,'HW_ISO4762_M3x30') or ('Fuselage' in c.Name2 and '/HW_' in c.Name2):
            c.Visible=0
    pose(m,7,.46)
    m.ViewZoomTo2(-.074,-.042,-.067,.074,.042,.067)
    capture(ss,m,'09_interface_cavities')
    ss.close(m)
if __name__=='__main__':
    with SolidWorksSession(version=2026,max_documents=42) as ss:
        for item in sys.argv[1:]:
            ss.sw.CommandInProgress=True
            try:
                {'section':section,'dial':dial,'assembly':assembly}[item](ss)
            finally:
                ss.sw.CommandInProgress=False
