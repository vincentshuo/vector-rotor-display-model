"""Drive and measure all eight independent motions in the saved native assembly."""

import argparse
import json
import math
from pathlib import Path

import pythoncom
from win32com.client import VARIANT

from build_full_assembly import (
    MAIN, ASSEMBLIES, PODS, P05, P09, component_matrix, heading, matmul, require, com, mate_errors,
)
from sw_assembly import get_interference_detection
from sw_session import SolidWorksSession


def radians_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    return (1,0,0,0,c,s,0,-s,c)


def get_path_stem(comp):
    return Path(com(comp,"GetPathName")).stem


def controls(model):
    top = tuple(model.GetComponents(True))
    arms = [c for c in top if get_path_stem(c)==P05]
    pods = [c for c in top if get_path_stem(c)=="VRQ_SUB_TiltPod"]
    props = [c for c in top if get_path_stem(c) in {v[2] for v in PODS}]
    spinners = [c for c in top if get_path_stem(c)==P09]
    saved = {}
    for label, angle, _ in PODS:
        unit = heading(angle)[:3]
        target = tuple(v*.036 for v in unit)
        selected = []
        for group in (arms,pods,props,spinners):
            matches = [c for c in group if math.dist(component_matrix(c)[9:12],target)<1e-5]
            require(len(matches)==1,f"{label}: unresolved native instance {[c.Name2 for c in matches]}")
            selected.append(matches[0])
        saved[label]=selected
    require(all(com(pod,"Solving")==0 for pod in pods),"Tilt subassemblies are not all rigid")
    return saved


def tilt_angle(component, angle):
    tangent = heading(angle)[6:9]
    data = component_matrix(component)
    return math.degrees(math.atan2(sum(u*v for u,v in zip(data[3:6],tangent)),data[4]))


def drag_relative(model, utility, component, axis, point, degrees, max_step=12, propagation=2):
    """Let SOLIDWORKS solve incremental motion about a known world-space axis."""
    if abs(degrees)<1e-8:
        return True
    utility._FlagAsMethod("CreatePoint","CreateVector","CreateTransformRotateAxis")
    coordinate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,point)
    direction = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,axis)
    steps = max(1,math.ceil(abs(degrees)/max_step))
    increment = utility.CreateTransformRotateAxis(utility.CreatePoint(coordinate),
                  utility.CreateVector(direction),math.radians(degrees/steps))
    require(increment is not None,"Native rotation increment could not be built")
    drag = com(model,"GetDragOperator")
    require(drag.AddComponent(component,False),f"Native Drag refused {component.Name2}")
    drag.CollisionDetectionEnabled = False
    drag.DynamicClearanceEnabled = False
    drag.TransformType = 1
    drag.DragMode = propagation
    drag.UseAbsoluteTransform = False
    drag._FlagAsMethod("Drag")
    require(com(drag,"BeginDrag"),f"Cannot begin drag {component.Name2}")
    result = False
    try:
        for _ in range(steps):
            result=bool(drag.Drag(increment))
    finally:
        require(com(drag,"EndDrag"),f"Cannot end drag {component.Name2}")
    return result


def set_pod_angles(model, utility, parts, commands):
    accepted={}
    for label,position,_ in PODS:
        pod = parts[label][1]
        current=tilt_angle(pod,position)
        axis=heading(position)[:3]
        accepted[label]=drag_relative(model,utility,pod,axis,(0.,0.,0.),commands[label]-current)
    readback={}
    for label,position,_ in PODS:
        target=commands[label]
        actual=tilt_angle(parts[label][1],position)
        wanted=min(90,max(-90,target))
        require(abs(actual-wanted)<.08,f"{label}: native tilt command {target}, result {actual}")
        readback[label]={"target_deg":target,"actual_deg":actual,"drag_result":accepted[label]}
    return readback


def rotate_prop(model, utility, parts, label, angle):
    _arm,pod,prop,spinner = parts[label]
    pose = component_matrix(pod)
    axis=pose[3:6]
    centre=tuple(pose[i]*.064+pose[9+i] for i in range(3))
    drag_relative(model,utility,prop,axis,centre,angle,max_step=30,propagation=0)
    return component_matrix(prop),component_matrix(spinner)


def intentional_fit(item):
    stems = [Path(entry["path"]).stem for entry in item["components"]]
    return (len(stems)==2 and P09 in stems and any(stem.startswith("VRQ_P08") for stem in stems)
            and item["volume_mm3"] is not None and item["volume_mm3"]<1)


def interference_at(model):
    raw=get_interference_detection(model)
    require(raw["interference_count"] is not None and not raw["errors"],str(raw))
    fits=[item for item in raw["items"] if intentional_fit(item)]
    structure=[item for item in raw["items"] if not intentional_fit(item)]
    return {"raw_count":raw["interference_count"],"retention_fits":fits,
            "structural_count":len(structure),"structural_items":structure}


def checked_poses(model, utility, controls_by_station, verbose=True):
    tests=[(f"all_{angle:+}",{label:angle for label,*_ in PODS}) for angle in (0,60,-60,90,-90)]
    for first,second in (("FR","RR"),("RR","RL"),("RL","FL"),("FL","FR")):
        for angle in (-90, -45, 45, 90):
            tests.append((f"{first}_{second}_{angle:+}",
                          {label:angle if label==first else -angle if label==second else 0
                           for label,*_ in PODS}))
    records={}
    for name, requested in tests:
        pose=set_pod_angles(model,utility,controls_by_station,requested)
        require(model.ForceRebuild3(False),f"Rebuild failed {name}")
        errors=mate_errors(model)
        report=interference_at(model)
        for key,(_,pod,*_) in controls_by_station.items():
            ring=next(child for child in com(pod,"GetChildren") if "P14_" in child.Name2)
            err=max(abs(a-b) for a,b in zip(component_matrix(pod)[:12],component_matrix(ring)[:12]))
            require(err<1e-6,f"{key} duct did not follow {err}")
            pose[key]['duct_transform_error']=err
        records[name]={"angles":pose,"interference":report,"mate_errors":errors}
        if verbose:
            print(f"{name}: {report['structural_count']} structure, {len(report['retention_fits'])} cap fits, {len(errors)} mate issues",flush=True)
    set_pod_angles(model,utility,controls_by_station,{label:0 for label,*_ in PODS})
    return records


def check_spin(model, utility, controls_by_station):
    records={}
    for label, azimuth, _ in PODS:
        own=controls_by_station[label]
        others={k:component_matrix(v[2]) for k,v in controls_by_station.items() if k!=label}
        prior=component_matrix(own[2])
        initial=prior
        rotation=[]
        for step in range(1,7):
            current,cap=rotate_prop(model,utility,controls_by_station,label,60)
            dot=sum(a*b for a,b in zip(prior[:3],current[:3]))
            delta=math.degrees(math.acos(min(1,max(-1,dot))))
            require(abs(delta-60)<.15,f"{label}: spin step {step} achieved {delta}")
            require(max(abs(a-b) for a,b in zip(cap[:12],current[:12]))<1e-6,
                    f"{label}: spinner did not track propeller")
            rotation.append(delta)
            prior=current
        end_error=max(abs(a-b) for a,b in zip(initial[:12],prior[:12]))
        require(end_error<.005,f"{label}: expected the same orientation after 360°: {end_error}")
        for target,matrix in others.items():
            diff=max(abs(a-b) for a,b in zip(matrix[:12],component_matrix(controls_by_station[target][2])[:12]))
            require(diff<1e-7,f"{label} spin unexpectedly moved {target}")
        require(all(abs(tilt_angle(controls_by_station[l][1],a))<.08 for l,a,_ in PODS),
                f"{label}: spin moved a tilt axis")
        records[label]={"degrees":sum(rotation),"step_readback_deg":rotation,"other_axes_held":True}
        print(f"{label}: {sum(rotation):.3f} degrees of independent spin",flush=True)
    return records


def run(assembly_path):
    with SolidWorksSession(version=2026,max_documents=42) as session:
        model=session.open(assembly_path,silent=True,read_only=True)
        require(model.ForceRebuild3(False),"Could not rebuild the original part references")
        stations=controls(model)
        utility=com(session.sw,"GetMathUtility")
        result={"assembly":str(assembly_path),"neutral":interference_at(model)}
        output=ASSEMBLIES/"motion-and-interference.json"
        try:
            session.sw.CommandInProgress=True
            model.ActiveView.EnableGraphicsUpdate=False
            result["spin"]=check_spin(model,utility,stations)
            result["poses"]=checked_poses(model,utility,stations)
        except Exception as exc:
            result["failure"]=str(exc)
            raise
        finally:
            session.sw.CommandInProgress=False
            model.ActiveView.EnableGraphicsUpdate=True
            result["status"]= "pass" if result.get("spin") and result.get("poses") and all(
                item["interference"]["structural_count"]==0 and item["interference"]["raw_count"]==4 and not item["mate_errors"]
                for item in result["poses"].values()) else "review_required"
            output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        require(result["status"]=="pass",f"Motion and interference gate unmet: {output}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assembly",type=Path,default=MAIN)
    run(parser.parse_args().assembly.resolve())

