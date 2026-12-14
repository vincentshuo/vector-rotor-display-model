"""Fixed v2 fuselage, four independent spinners and one common slide."""
from modules import *
from check_full_motion import check_spin,rotate_prop
FUSE=ASSEMBLIES/'VRQ_SUB_Fuselage.SLDASM'
STAND=ASSEMBLIES/'VRQ_SUB_MonolithStand.SLDASM'
FULL=CAD/'VR3_ASM_Synchronizer.SLDASM'
BENCH=CAD/'VR3_TEST_Rail.SLDASM'

def limit(m,guide,slide):
    # Both faces normal to -Y. Displacement from the fixed guide end to the collar.
    a=plane_face(guide,1,-64)
    b=plane_face(by_path(slide,path(18).stem),1,-53)
    select_entities_for_mate(m,a,b,mark=1)
    data=m.CreateMateData(5)
    require(data is not None,'distance mate')
    data.EntitiesToMate=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_DISPATCH,
        [m.SelectionManager.GetSelectedObject6(i,1) for i in (1,2)])
    data.IsAdvancedMate=True
    data.FlipDimension=True
    data.MateAlignment=0
    data.MinimumDistance=mm(1.6)
    data.MaximumDistance=mm(20.4)
    data.Distance=mm(11)
    f=m.CreateMate(data)
    require(f is not None,'stroke')
    f.Name='Travel 9.4 mm each way'
    m.ClearSelection2(True)
    ok=m.ForceRebuild3(False)
    print('limit',ok,component_matrix(slide)[10],mate_errors(m))
    require(ok and abs(component_matrix(slide)[10])<1e-7,'stroke sense')

def base(m,ss,gear):
    guide=place(m,ss,path(19))
    lock(m,'Front rail to tray',gear,guide)
    for x in (-18,18):
        screw=place(m,ss,path(160),(x,-25,18),Y_DOWN)
        lock(m,f'Long tray bolt {x}',gear,screw)
    slider=place(m,ss,SLIDE)
    rail(m,guide,slider)
    limit(m,guide,slider)
    return slider

def rig():
    with session() as ss:
        load_all(ss,[STAND,path(19),path(160),SLIDE])
        m=ss.new_assembly()
        gear=place(m,ss,STAND,fixed=True)
        slide=base(m,ss,gear)
        for u in [0,PEAK,-PEAK,0]:
            ok=drive(m,ss,slide,u)
            require(m.ForceRebuild3(False),'rail rebuild')
            delta=component_matrix(slide)[10]*1000
            errors=mate_errors(m)
            print('slide commanded and actual',u,delta,ok,errors)
            count=raw(m,'rail_'+str(round(u)))
            require(not errors and not count and abs(delta-u)<.01,'rail verification')
        save_model(ss,m,BENCH)

def locate(m):
    top=list(m.GetComponents(True))
    def find(stems,root=(0,0,0)):
        cs=[c for c in top if get_path_stem(c) in stems and math.dist(component_matrix(c)[9:12],root)<.0001]
        require(len(cs)==1,str(stems));return cs[0]
    slide=next(c for c in top if get_path_stem(c)==SLIDE.stem)
    stations={}
    for label,a,blade in PODS:
        root=tuple(.036*v for v in heading(a)[:3])
        stations[label]=tuple(find(names,root) for names in [[P05],[p.stem for p in PODS3.values()],[blade],[P09]])
    return slide,stations

STAGE=CAD/'VR3_TEST_Unlinked.SLDASM'
def make():
    require(BENCH.exists() and not STAGE.exists() and not FULL.exists(),'require rail, protect full')
    with session() as ss:
        load_all(ss,[STAND,FUSE,path(19),path(160),SLIDE,*PODS3.values(),part(P05),part(P09),
                      part(PODS[0][2]),part(PODS[1][2]),*(hw(k) for k in ('nut','M3x10','M3x12','M3x35','washer','locknut'))])
        m=ss.new_assembly()
        m.ActiveView.EnableGraphicsUpdate=False
        try:
            fuse=place(m,ss,FUSE,fixed=True)
            gear=place(m,ss,STAND)
            attach_gear(m,fuse,gear)
            for x,z in BASE_BOLT_CENTRES:
                if z<0:lock(m,'Rear tray screw '+str(x),gear,place(m,ss,hw('M3x10'),(x,-19,z),Y_DOWN))
                lock(m,f'Tray nut {x} {z}',fuse,place(m,ss,hw('nut'),(x,BASE_NUT_SEAT_Y,z)))
            slide=base(m,ss,gear)
            for i,(label,angle,prop) in enumerate(PODS):
                blade_station(m,ss,fuse,PODS3[-1 if i%2==0 else 1],label,angle,prop)
            m.ActiveView.EnableGraphicsUpdate=True
            save_model(ss,m,STAGE)
        finally:m.ActiveView.EnableGraphicsUpdate=True

if __name__=='__main__':
    if not BENCH.exists():rig()
    if 'full' in sys.argv:
        if not STAGE.exists():make()
        from coupling import run
        run()

