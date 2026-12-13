"""V2 upper/lower skins, display plinth, cantilever and removable duct."""
from build_airframe import *
from build_joint_parts import highlight_dial,material_variant,material_values
from build_hardware import hexagon
import sys,os,math,traceback
WHITE=(235,238,242)
OLD=Path(os.environ['TEMP'])/'VRQ-v2-b1-79260db'/'parts'

def poly(points):
    return lambda s:s.polygon(points,coordinate_dimensions=True)

def armor(m,p,side):
    # Interface lands are inset 1.8 mm. Pins still register directly in P01.
    a,b,c,d=[side*t for t in (12,13.25,15.4,17)]
    rim=[(-36,-13),(-16,-34),(-9,-36),(9,-36),(16,-34),(36,-13),(36,14),
         (17,34),(5,47),(-5,47),(-17,34),(-36,14)]
    extrude(m,'Recessed shadow reveal','Y',a,b,lambda s:s.polygon(octagon(68.4)),dense=True)
    extrude(m,'Swept arrow skin','Y',b,c,poly(rim),dense=True)
    extrude(m,'Perimeter light break','Y',c,d,poly(rim),dense=True,draft=radians(36))
    extrude(m,'Pair of locating pins','Y',a,side*10.5,lambda s:circles(s,LOCATOR_CENTRES,4))
    if side==1:
        extrude(m,'Central port and fasteners','Y',d,a,lambda s:(
            s.circle((0,0),12),circles(s,CAP_BOLT_CENTRES+SHELL_BOLT_CENTRES,3.3)),cut=True,dense=True)
        extrude(m,'Recess for identity disc','Y',17,15,lambda s:s.circle((0,0),30),cut=True)
        extrude(m,'Shell counterbores','Y',17,13.7,lambda s:circles(s,SHELL_BOLT_CENTRES,6.2),cut=True)
        def windows(s):
            for x in (-1,1):
                for z in (-1,1):
                    s.polygon([(x*i,z*j) for i,j in [(5,18),(20,7),(24,8),(10,24),(5,23)]], coordinate_dimensions=True)
        extrude(m,'Four diagonal observation apertures','Y',17,12,windows,cut=True,dense=True)
    else:
        extrude(m,'Eight through holes','Y',d,a,lambda s:circles(s,SHELL_BOLT_CENTRES+BASE_BOLT_CENTRES,3.3),cut=True)
        for name,start,end,pts in [('Shell',-17,-13.5,SHELL_BOLT_CENTRES),('Quick release',-12,-14.5,BASE_BOLT_CENTRES)]:
            extrude(m,name+' nut seats','Y',start,end,lambda s:hex_pockets(s,pts,5.65),cut=True,dense=True)
        def feet(s):
            for x in (-1,1):
                for z in (-1,1):
                    s.polygon([(x*i,z*j) for i,j in [(24,5),(31,5),(31,10),(26,14),(24,14)]],coordinate_dimensions=True)
        extrude(m,'Four low skid pads','Y',-17,-20.5,feet,dense=True,draft=radians(15))

def lettering(s,txt,start,end,h):
    a,b=s.xy(start),s.xy(end)
    line=s.manager.CreateCenterLine(*a,*b)
    fully_define_sketch(s.model)
    sel=com(s.model.SelectionManager,'CreateSelectData')
    sel.Mark=1
    require(line.Select4(False,sel),'select text path')
    letters=s.model.InsertSketchText(*a,txt,1,0,0,100,100)
    require(letters is not None,'text')
    fmt=com(letters,'GetTextFormat')
    fmt.TypeFaceName='Arial'
    fmt.CharHeight=mm(h)
    fmt.Bold=True
    require(letters.SetTextFormat(False,fmt),'font')

def cap(m,p):
    import build_airframe as air
    air.engrave_cap=lambda s:lettering(s,'VR-QUAD',(-10,-3.7),(10,-3.7),2.5)
    air.top_cap(m,p)
    extrude(m,'Series V2','Y',20,19.6,lambda s:lettering(s,'V2',(-6,6.2),(6,6.2),2.5),cut=True)
    extrude(m,'Flanking index cuts','Y',20,19.6,lambda s:[
        s.polygon([(k*x,z) for x,z in [(3.6,5.4),(4.3,4.5),(8.3,4.5),(7.6,5.4)]],
            coordinate_dimensions=True) for k in (-1,1)],dense=True,cut=True)

def shroud(m,p):
    # Intersect a regular 16-gon with a second, rotated clipping polygon.
    # 32 tangent lands, apothem 56 mm. Outer vertex R=56.27.
    def outer(s):
        rad=56/math.cos(math.pi/32)
        pts=[(64+rad*math.cos((2*i+1)*math.pi/32),rad*math.sin((2*i+1)*math.pi/32)) for i in range(32)]
        s.polygon(pts,coordinate_dimensions=True)
    extrude(m,'Faceted duct belt','Y',18.7,25.3,outer,dense=True)
    for name,u,v in [('Inlet',25.3,26.5),('Exit',18.7,17.5)]:
        extrude(m,name+' 45 degree facet','Y',u,v,outer,dense=True,draft=radians(45))
    extrude(m,'105 mm cylindrical aperture','Y',17.5,26.5,lambda s:s.circle((64,0),105),cut=True)
    def marks(s):
        for k in (-1,1):
            s.rectangle((62,k*55.45),(66,k*57))
            s.rectangle((64+k*55.45,-2),(64+k*57,2))
    extrude(m,'Four recessed flow marks','Y',20.3,23.7,marks,dense=True,cut=True)
    def struts(s):
        for k in (-1,1):
            s.polygon([(y,k*z) for y,z in [(17.9,55),(14,55),(1,22),(-5,16),(-5,12),(4,12),(14,39),(14,51),(17.9,53)]],coordinate_dimensions=True)
    extrude(m,'Swept yoke blades','X',61.55,65.45,struts,dense=True)
    for k,label in [(1,'Right'),(-1,'Left')]:
        extrude(m,label+' interface pad','Z',k*11.5,k*15.5,poly([(54,-3),(56,-5),(71,-5),(73,-3),(73,3),(71,5),(56,5),(54,3)]),dense=True)
        extrude(m,label+' M3 mount holes','Z',k*11.5,k*15.5,lambda s:circles(s,[(58,0),(69,0)],3.3),cut=True,dense=True)

def pillar(m,p):
    side=[(-65,-41),(-60,-38),(-22,0),(-22,14),(-60,-24),(-65,-24)]
    extrude(m,'Swept 45 degree spine','X',-13,13,poly(side),dense=True)
    extrude(m,'Daylight slot','X',-13,13,poly([(-55,-29),(-27,-1),(-27,5),(-55,-23)]),cut=True,dense=True)
    extrude(m,'Tray with raked corners','Y',-22,-17,lambda s:s.polygon([(22,20),(20,22),(-20,22),(-22,20),(-22,-20),(-20,-22),(20,-22),(22,-20)]),dense=True)
    extrude(m,'Square quick-release pattern','Y',-22,-17,lambda s:circles(s,BASE_BOLT_CENTRES,3.3),cut=True,dense=True)
    extrude(m,'Flush fastener clearances','Y',-22,-19,lambda s:circles(s,BASE_BOLT_CENTRES,6.2),cut=True,dense=True)
    extrude(m,'Rectangular locating tenon','Y',-65,-68,lambda s:s.rectangle((-11,-40),(11,-27)))
    extrude(m,'Two anchor bores','Y',-68,-58.5,lambda s:circles(s,[(-7,-33.5),(7,-33.5)],3.3),cut=True)
    extrude(m,'Sliding nut access','Y',-62.5,-59.85,lambda s:[s.rectangle((x-2.825,-45),(x+2.825,-30.2)) for x in [-7,7]],cut=True,dense=True)

def plinth(m,p):
    outline=[(-65,-31),(-45,-55),(38,-55),(65,-27),(65,27),(35,55),(-49,55),(-65,35)]
    extrude(m,'Asymmetric 30 degree plinth','Y',-75,-65,poly(outline),dense=True,draft=radians(30))
    extrude(m,'Spine mortise','Y',-65,-68.2,lambda s:s.rectangle((-11.15,-40.15),(11.15,-26.85)),cut=True)
    pts=[(-7,-33.5),(7,-33.5)]
    extrude(m,'Two anchor holes','Y',-75,-68.2,lambda s:circles(s,pts,3.3),cut=True)
    extrude(m,'Deep anchor counterbores','Y',-75,-70,lambda s:circles(s,pts,6.2),cut=True)
    face=pick_exterior_face(m,(0,.5,math.cos(math.pi/6)),55*math.cos(math.pi/6)-37.5)
    require(face.Select4(False,create_empty_dispatch_variant()),'front')
    mgr=m.SketchManager
    mgr.InsertSketch(True)
    s=Section(m,2)
    def proj(pt):
        x,t=pt
        pos=[mm(x),mm(-70+t*math.cos(math.pi/6)),mm(55-5/math.sqrt(3)-t*.5)]
        return (*(sum(pos[i]*s.transform[i*3+j] for i in range(3))+s.transform[9+j] for j in (0,1)),0.)
    s.xy=proj
    lettering(s,'VR-QUAD // V2',(-34,-2.1),(34,-2.1),4.2)
    fully_define_sketch(m)
    prof=end_sketch(m)
    _ensure_sketch_selected(m,prof)
    f=m.FeatureManager.FeatureCut4(True,False,False,0,0,.00055,0.,False,False,False,False,0.,0.,False,False,False,False,False,True,True,False,False,False,0,0.,False,False)
    require(f is not None,'plinth engraving')
    f.Name='Front face V2 engraving'

def main():
    from sw_part import _ensure_sketch_selected
    tasks={'02':('Body_Lower',lambda m,p:armor(m,p,-1),WHITE),'03':('Body_Upper',lambda m,p:armor(m,p,1),WHITE),
       '04':('Top_CenterCap',cap,ORANGE),'12':('Stand_Base',plinth,GRAPHITE),'13':('Stand_Pillar',pillar,GRAPHITE),
       '14':('Shroud_Ring',shroud,WHITE)}
    with SolidWorksSession(version=2026,max_documents=38) as ss:
        from build_joint_parts import build_pod,build_arm
        tasks['05']=('Arm',build_arm,GRAPHITE)
        tasks['06']=('TiltPod_Body',build_pod,GRAPHITE)
        old=ss.sw.GetUserPreferenceToggle(10)
        ss.sw.SetUserPreferenceToggle(10,False)
        ss.sw.CommandInProgress=True
        try:
            for key in sys.argv[1:]:
                m=None
                try:
                    if key in tasks:
                        suffix,fn,col=tasks[key]
                        name='VRQ_P'+key+'_'+suffix
                        path=PARTS/(name+'.SLDPRT')
                        m=ss.new_part()
                        m.ActiveView.EnableGraphicsUpdate=False
                        m.FeatureManager.EnableFeatureTree=False
                        fn(m,parameter_values())
                        register_globals(m)
                        m.FeatureManager.EnableFeatureTree=True
                        m.ActiveView.EnableGraphicsUpdate=True
                    else:
                        import subprocess
                        match='cad/parts/VRQ_P'+key+'_*.SLDPRT'
                        src=subprocess.check_output(['git','ls-tree','-r','--name-only','79260db','--', 'cad/parts']).decode().splitlines()
                        full=next(f for f in src if Path(f).match(match))
                        OLD.mkdir(parents=True,exist_ok=True)
                        prev=OLD/Path(full).name
                        if not prev.exists():
                            prev.write_bytes(subprocess.check_output(['git','show','79260db:'+full]))
                        name=prev.stem
                        path=PARTS/prev.name
                        m=ss.open(prev,silent=True)
                        register_globals(m)
                        col=ORANGE if key=='09' else GRAPHITE
                    require(m.ForceRebuild3(False),'rebuild')
                    require(len(m.GetBodies2(0,False) or [])==1,'multiple solids')
                    q=inspect_model_sketches(m)
                    require(q['status']=='pass',str([i for i in q['sketches'] if i['status']!='pass'])[:1000])
                    require(set_document_appearance(m,col),'material')
                    m.ClearSelection2(True)
                    m.ShowNamedView2('',7)
                    m.ViewZoomtofit2()
                    require(ss.save(m,path),'save')
                    path.with_suffix('.json').write_text(json.dumps({'part':name,'rgb':col,'sketches':q},indent=2),encoding='utf8')
                    print('PASS',key,flush=True)
                except Exception:
                    traceback.print_exc()
                    raise
                finally:
                    if m is not None:
                        m.FeatureManager.EnableFeatureTree=True
                        m.ActiveView.EnableGraphicsUpdate=True
                        ss.close(m)
        finally:
            ss.sw.CommandInProgress=False
            ss.sw.SetUserPreferenceToggle(10,old)

if __name__=='__main__':
    from sw_part import _ensure_sketch_selected
    main()
