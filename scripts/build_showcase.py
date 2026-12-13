"""Create a native explosion and a SOLIDWORKS Animation study for the full assembly."""

import argparse
import json
import math
import time

import pythoncom
from win32com.client import VARIANT

from build_full_assembly import (
    ASSEMBLIES, MAIN, P01, P02, P03, P04, P06, P07, P12, P13, P14, PODS,
    by_path, cylinder, heading, matmul, component_matrix, require, com,
)
from check_full_motion import controls, get_path_stem, radians_x, tilt_angle
from sw_assembly import iter_feature_tree
from sw_motion import (
    create_motion_study, get_motion_study_manager, motion_member, validate_motion_studies,
)
from sw_session import SolidWorksSession


EXPLODE_NAME = "ExplodedView_Main"
STUDY_NAME = "VRQ_V2_Tilt_Spin_Explode"
ANIMATIONS = MAIN.parents[2] / "evidence" / "animations"
DURATION = 16.0


def mark_components(model, components):
    seq=tuple(components)
    require(seq,"An explode step needs at least one physical component")
    model.ClearSelection2(True)
    descriptor=com(model.SelectionManager,"CreateSelectData")
    descriptor.Mark=1
    for i, component in enumerate(seq):
        require(component.Select4(i>0,descriptor,False),f"Cannot select explode component {component.Name2}")


def straight_step(model, config, name, components, distance, direction=1):
    print(f"Explode step: {name}",flush=True)
    mark_components(model,components)
    status=VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4,0)
    config._FlagAsMethod("AddExplodeStep2")
    step=config.AddExplodeStep2(abs(distance)/1000,direction,distance<0,0,0,False,False,False,status)
    require(step is not None and not status.value,f"{name}: regular explode API error {status.value}")
    step.Name=name
    model.ClearSelection2(True)
    com(model,"EditRebuild3")
    return step.Name


def radial_step(model, config, core, name, components, distance):
    print(f"Explode step: {name}",flush=True)
    directional_axis=cylinder(core,28,(0,1,0),(0,0,0))
    mark_components(model,components)
    descriptor=com(model.SelectionManager,"CreateSelectData")
    descriptor.Mark=34
    require(directional_axis.Select4(True,descriptor),"Cannot select enclosure vertical axis for radial explosion")
    status=VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4,0)
    config._FlagAsMethod("AddRadialExplodeStep")
    step=config.AddRadialExplodeStep(distance/1000,0,True,status)
    require(step is not None and not status.value,f"{name}: radial explode API error {status.value}")
    step.Name=name
    model.ClearSelection2(True)
    com(model,"EditRebuild3")
    return step.Name


def components_named(seq, stem):
    return [c for c in seq if get_path_stem(c)==stem]


def find_explosion_name(model, generated):
    candidate=com(model,"FeatureByName",generated)
    if candidate is not None:
        candidate.Name=EXPLODE_NAME
    else:
        for feature,_ in iter_feature_tree(model,True):
            if feature.Name==generated:
                feature.Name=EXPLODE_NAME
                break
    com(model,"EditRebuild3")
    names=tuple(com(model,"GetExplodedViewNames") or ())
    return EXPLODE_NAME if EXPLODE_NAME in names else generated


def create_explosion(model):
    stations=controls(model)
    names=tuple(com(model,"GetExplodedViewNames") or ())
    if names:
        config=model.ConfigurationManager.ActiveConfiguration
        existing=names[-1]
        name=existing if existing==EXPLODE_NAME else find_explosion_name(model,existing)
        require(model.ShowExploded2(True,name),"Cannot open existing exploded view")
        try:
            count=com(config,"GetNumberOfExplodeSteps")
            config._FlagAsMethod("GetExplodeStep")
            indexed=[config.GetExplodeStep(i) for i in range(count)]
            require(all(indexed),"Could not read all the native explosion steps")
            if indexed[0].Name.startswith("\u94fe") and not indexed[0].ExplodeDistance:
                config._FlagAsMethod("DeleteExplodeStep")
                require(config.DeleteExplodeStep(indexed[0].Name),"Default chain removal failed")
                indexed=indexed[1:]
            for step in indexed:
                if step.ExplodeStepType==1:
                    step.DivergeFromAxis=True
            model.ShowExploded2(False,name)
            model.ShowExploded2(True,name)
            for arm,pod,*_ in stations.values():
                for comp,r in ((arm,.067),(pod,.099)):
                    require(abs(math.dist(component_matrix(comp)[9:12],(0,0,0))-r)<.0001,comp.Name2)
            return name,[step.Name for step in indexed]
        finally:
            require(model.ShowExploded2(False,name),"Cannot fold existing exploded view")

    top=tuple(model.GetComponents(True))
    fuselage=components_named(top,"VRQ_SUB_Fuselage")[0]
    gear=components_named(top,"VRQ_SUB_MonolithStand")[0]
    pods=[item[1] for item in stations.values()]
    fuse_children=tuple(com(fuselage,"GetChildren"))
    gear_children=tuple(com(gear,"GetChildren"))
    pod_children=[child for pod in pods for child in com(pod,"GetChildren")]
    arms=[item[0] for item in stations.values()]
    props=[item[2] for item in stations.values()]
    caps=[item[3] for item in stations.values()]
    core=by_path(fuselage,P01)
    config=model.ConfigurationManager.ActiveConfiguration
    require(com(model,"CreateExplodedView"),"Cannot create native explosion")
    original=tuple(com(model,"GetExplodedViewNames"))[-1]
    require(model.ShowExploded2(True,original),"Cannot activate native explosion")
    steps=[]
    linear=(
        ("01 Spinner caps",caps,164),
        ("02 Vertical M3 shafts",components_named(pod_children,"HW_ISO4762_M3x20"),146),
        ("03 Vertical washers",components_named(pod_children,"HW_ISO7089_M3_Washer"),135),
        ("04 Propellers",props,112),
        ("04b Lift four duct carriers",components_named(pod_children,P14)+components_named(pod_children,"HW_ISO4762_M3x8"),67),
        ("05 Motor housings",components_named(pod_children,P07),40),
        ("06 Vertical nuts",components_named(pod_children,"HW_ISO4032_M3_Nut"),26),
    )
    for name,components,distance in linear:
        steps.append(straight_step(model,config,name,components,distance))
    for name,components,distance in (
        ("07 Extract horizontal M3 shafts",components_named(top,"HW_ISO4762_M3x35"),112),
        ("08 Extract horizontal washers",components_named(top,"HW_ISO7089_M3_Washer"),94),
        ("09 Pull out tilt nacelle modules",pods,63),
    ):
        steps.append(radial_step(model,config,core,name,components,distance))
    steps.append(straight_step(model,config,"10 Remove underside locknuts",components_named(top,"HW_DIN985_M3_Locknut"),-29))
    steps.append(radial_step(model,config,core,"11 Release flange bolts",components_named(top,"HW_ISO4762_M3x12"),54))
    steps.append(radial_step(model,config,core,"12 Withdraw four truss arms",arms,31))
    for name,components,distance in (
        ("13 Unscrew cover",components_named(fuse_children,"HW_ISO4762_M3x10"),98),
        ("14 Lift centre cover",components_named(fuse_children,P04),81),
        ("15 Unscrew shell",components_named(fuse_children,"HW_ISO4762_M3x30"),71),
        ("16 Lift upper shell",components_named(fuse_children,P03),47),
        ("17 Remove four tray screws",components_named(top,"HW_ISO4762_M3x10"),-139),
        ("18 Drop cantilever and plinth",[gear],-51),
        ("19 Withdraw plinth bolts",components_named(gear_children,"HW_ISO4762_M3x10"),-66),
        ("20 Release keyed plinth",components_named(gear_children,P12),-33),
        ("21 Remove underside skin",components_named(fuse_children,P02),-26),
    ):
        steps.append(straight_step(model,config,name,components,distance))
    require(model.ShowExploded2(False,original),"Cannot collapse native explosion")
    name=find_explosion_name(model,original)
    require(model.ShowExploded2(True,name) and model.ShowExploded2(False,name),"Cannot reopen and fold explosion")
    print(f"Created native explosion: {name}, {len(steps)} ordered steps",flush=True)
    return create_explosion(model)


def call(obj, method, *parameters):
    if parameters and hasattr(obj,"_FlagAsMethod"):
        obj._FlagAsMethod(method)
    return motion_member(obj, method, *parameters)


def absolute_drag(model, utility, component, matrix, translation):
    values=(*matrix,*translation,1.,0.,0.,0.)
    utility._FlagAsMethod("CreateTransform")
    transform=utility.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,values))
    drag=com(model,"GetDragOperator")
    require(drag.AddComponent(component,False),f"Cannot drive {component.Name2}")
    drag.UseAbsoluteTransform=True
    require(com(drag,"BeginDrag"),f"Cannot start moving {component.Name2}")
    try:
        require(drag.DragAsUI(transform),f"Could not drag {component.Name2} for keyframe")
        drag.DragAsUI(transform)
    finally:
        require(com(drag,"EndDrag"),f"Cannot end move {component.Name2}")


def yaw(angle):
    c,s=math.cos(angle),math.sin(angle)
    return c,0,-s,0,1,0,s,0,c


def key_tilt(model, utility, stations, targets):
    for label,azimuth,_ in PODS:
        current=stations[label][1]
        reference=heading(azimuth)
        trans=tuple(v*.036 for v in reference[:3])
        target=targets[label]
        if abs(tilt_angle(current,azimuth)-target)<1e-6:
            # Briefly move within limits at the same time to create a hold key.
            interior=target-.2 if target>0 else target+.2
            absolute_drag(model,utility,current,matmul(radians_x(math.radians(interior)),reference),trans)
        destination=matmul(radians_x(math.radians(target)),reference)
        absolute_drag(model,utility,current,destination,trans)
        require(abs(tilt_angle(current,azimuth)-targets[label])<.12,f"Bad animation tilt {label}")


def key_spin(model, utility, stations, phase):
    for n,(label,azimuth,_) in enumerate(PODS):
        sign=1 if n%2==0 else -1
        prop=stations[label][2]
        axes=matmul(yaw(math.radians(phase*sign)),heading(azimuth))
        centre=tuple(v*.100 for v in heading(azimuth)[:3])
        trans=tuple(a-.064*b for a,b in zip(centre,axes[:3]))
        absolute_drag(model,utility,prop,axes,trans)


def create_study(model, utility):
    manager=get_motion_study_manager(model)
    names=tuple(call(manager,"GetMotionStudyNames") or ())
    if STUDY_NAME in names:
        require(call(manager,"DeleteMotionStudy",STUDY_NAME),"Cannot replace prior task-owned study")
    model.ShowNamedView2("*Isometric",7)
    require(model.ShowExploded2(True,EXPLODE_NAME),"exploded camera framing")
    model.ViewZoomtofit2()
    require(model.ShowExploded2(False,EXPLODE_NAME),"restore folded model")
    stations=controls(model)
    study=create_motion_study(model,name=STUDY_NAME,duration=DURATION,study_type=1)
    require(call(study,"Activate"),"Cannot activate animation study")
    for timestamp,phase in ((0.5,65),(1.0,130),(1.5,195),(2.0,260)):
        require(call(study,"SetTime",timestamp),f"Cannot set frame {timestamp}")
        key_spin(model,utility,stations,phase)
    for timestamp,value in ((2.1,0),(4,60),(5,60),(6,0),(7,-60),(8,-60),(9,None),(10,0)):
        require(call(study,"SetTime",timestamp),f"Cannot set frame {timestamp}")
        targets={label:value if value is not None else (90 if i%2==0 else -90)
                 for i,(label,*_) in enumerate(PODS)}
        key_tilt(model,utility,stations,targets)
    require(call(study,"CreateByExplode",False,2.60,10.15),"Cannot add explosion to timeline")
    require(call(study,"CreateByCollapse",False,2.6,13.4),"Cannot add collapse to timeline")
    model.ClearSelection2(True)
    require(call(study,"Calculate"),"SOLIDWORKS Animation calculation failed")
    time.sleep(DURATION+.35)
    checks=[]
    for timestamp in (0,2,4,5,7,8,9,10,13.25,16):
        require(call(study,"SetTime",timestamp),f"Cannot read native frame {timestamp}")
        poses={label:tuple(stations[label][1].GetTotalTransform(True).ArrayData) for label,*_ in PODS}
        checks.append({"seconds":timestamp,"tilts_deg":{
            label:math.degrees(math.atan2(sum(u*v for u,v in zip(poses[label][3:6],heading(azimuth)[6:9])),
                                        poses[label][4])) for label,azimuth,_ in PODS},
            "pod_positions_m":{label:pose[9:12] for label,pose in poses.items()},
            "propeller_radials":{label:tuple(stations[label][2].GetTotalTransform(True).ArrayData)[:3]
                                for label, *_ in PODS}})
        print(f"Animation frame {timestamp}: {checks[-1]['tilts_deg']}",flush=True)
    expected={0:0,4:60,5:60,7:-60,8:-60,10:0,16:0}
    for frame in checks:
        timestamp=frame["seconds"]
        if timestamp in expected:
            require(all(abs(theta-expected[timestamp])<1.5 for theta in frame["tilts_deg"].values()),
                    f"Animation frame did not reach the tilt key at {timestamp}s: {frame['tilts_deg']}")
    extrema=next(frame for frame in checks if frame["seconds"]==9)
    require(all(abs(extrema["tilts_deg"][label]-(90 if i%2==0 else -90))<1.5
                for i,(label,*_) in enumerate(PODS)),"The calculated study did not reach the opposing end stops")
    spin_start,spin_end=checks[:2]
    require(all(math.dist(spin_start["propeller_radials"][label],spin_end["propeller_radials"][label])>.1
                for label,*_ in PODS),"The calculated study did not show all four propellers spinning")
    last_expanded=next(frame for frame in checks if frame["seconds"]==13.25)
    require(all(abs(math.hypot(pos[0],pos[2])-.099)<.0001 for pos in last_expanded["pod_positions_m"].values()),
            "The calculated study did not play the radial explosion")
    require(call(study,"SetTime",0.),"Cannot restore animation at t=0")
    return manager,study,checks


def save_native_video(manager, study):
    ANIMATIONS.mkdir(parents=True,exist_ok=True)
    output=ANIMATIONS/"VRQ_V2_Futurist.avi"
    param=call(manager,"CreateAVIParameter")
    require(param is not None,"Cannot create native AVI parameter object")
    param.ScreenRatio=False
    param.PreserveRatio=False
    param.ScreenWidth=1280
    param.ScreenHeight=720
    param.FramePerSecond=30.0
    param.SaveEntireAnimation=True
    print(f"Exporting AVI to {output}",flush=True)
    require(call(study,"SaveToAVI",str(output),param),"Native AVI export did not succeed")
    require(output.is_file() and output.stat().st_size>10000,"AVI missing or incomplete")
    return {"file":str(output),"bytes":output.stat().st_size,"frame_rate_requested":30}


def run(export_only=False, explode_only=False):
    with SolidWorksSession(version=2026,max_documents=42) as session:
        model=session.open(MAIN,silent=True)
        if export_only:
            manager=get_motion_study_manager(model)
            study=call(manager,"GetMotionStudy",STUDY_NAME)
            require(study is not None and call(study,"Activate"),"Saved animation cannot be activated")
            require(call(study,"Calculate"),"Recalculate before AVI export")
            time.sleep(DURATION+.5)
            video=save_native_video(manager,study)
            (ASSEMBLIES/"video-export.json").write_text(json.dumps(video,indent=2),encoding="utf-8")
            call(study,"SetTime",0.)
        else:
            gate=json.loads((ASSEMBLIES/"motion-and-interference.json").read_text(encoding="utf-8"))
            require(gate["status"]=="pass","Motion and interference gate remains open")
            name,steps=create_explosion(model)
            require(session.save(model),"Cannot save the native explosion")
            if explode_only:
                return
            _manager,study,frames=create_study(model,com(session.sw,"GetMathUtility"))
            require(session.save(model),"Cannot save the measured native animation")
            report={"view_name":name,"steps":steps,"study":STUDY_NAME,"seconds":call(study,"GetDuration"),
                    "frame_checks":frames,
                    "study_validation":validate_motion_studies(model,study_name=STUDY_NAME,
                        minimum_duration_seconds=16,minimum_motor_count=0,require_results=False)}
            (ASSEMBLIES/"native-animation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-only",action="store_true")
    parser.add_argument("--explode-only",action="store_true")
    options=parser.parse_args()
    run(options.export_only,options.explode_only)

