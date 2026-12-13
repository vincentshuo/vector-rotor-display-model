"""Create the rigid subassemblies and the eight-motion-axis VR-QUAD V2 assembly."""

from collections import Counter
import argparse
import faulthandler
import json
import math

import pythoncom
from win32com.client import VARIANT

from audit_joint_stack import IDENTITY, Y_TO_X, LOCKNUT_CLOCKING, hw, part
from build_airframe import BASE_BOLT_CENTRES, BASE_NUT_SEAT_Y, CAP_BOLT_CENTRES, SHELL_BOLT_CENTRES
from build_joint_parts import ROOT
from smoke_tilt import add_centered_limit_angle, com, mm, require
from sw_assembly import (
    add_component, add_mate5_checked, get_assembly_entity, get_component_feature_entity,
    get_component_model, get_interference_detection, iter_feature_tree, select_entities_for_mate,
)
from sw_session import SolidWorksSession


ASSEMBLIES = ROOT / "cad" / "assemblies"
MAIN = ASSEMBLIES / "VRQ_ASM_Full.SLDASM"
P01 = "VRQ_P01_Body_CoreFrame"
P02 = "VRQ_P02_Body_Lower"
P03 = "VRQ_P03_Body_Upper"
P04 = "VRQ_P04_Top_CenterCap"
P05 = "VRQ_P05_Arm"
P06 = "VRQ_P06_TiltPod_Body"
P07 = "VRQ_P07_Motor_Dummy"
P09 = "VRQ_P09_Prop_Spinner"
P12 = "VRQ_P12_Stand_Base"
P13 = "VRQ_P13_Stand_Pillar"
P14 = "VRQ_P14_Shroud_Ring"
PODS = [("FR", 45, "VRQ_P08A_Prop_CW"), ("RR", 135, "VRQ_P08B_Prop_CCW"),
        ("RL", 225, "VRQ_P08A_Prop_CW"), ("FL", 315, "VRQ_P08B_Prop_CCW")]
Y_DOWN = (1, 0, 0, 0, -1, 0, 0, 0, -1)
TURN_Y_180 = (-1, 0, 0, 0, 1, 0, 0, 0, -1)
Y_TO_NEG_X = (0, 1, 0, -1, 0, 0, 0, 0, 1)


def matmul(a, b):
    return tuple(sum(a[3*i+k]*b[3*k+j] for k in range(3)) for i in range(3) for j in range(3))


def apply_rotation(vector, matrix):
    return tuple(sum(vector[i]*matrix[3*i+j] for i in range(3)) for j in range(3))


def heading(angle):
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    return s, 0, c, 0, 1, 0, -c, 0, s


def shift(a, b):
    return tuple(u+v for u, v in zip(a,b))


def component_matrix(component):
    return tuple(component.Transform2.ArrayData)


def by_path(container, stem):
    require(container is not None, f"Missing parent of {stem}")
    children = [child for child in com(container, "GetChildren") or () if
                str(com(child, "GetPathName")).lower().endswith("\\" + stem.lower() + ".sldprt")]
    require(len(children) == 1, f"Cannot resolve a unique {stem} under {container.Name2}")
    return children[0]


def reference_plane(component, name):
    return get_component_feature_entity(component, name, resolve=False)


_face_indices = {}


def face_index(component):
    path = str(com(component,"GetPathName")).casefold()
    if path not in _face_indices:
        model=get_component_model(component,resolve=False)
        planes,cylinders=[],[]
        extension=model.Extension
        extension._FlagAsMethod("GetPersistReference3")
        for body in model.GetBodies2(0,False):
            for face in com(body,"GetFaces"):
                surface=com(face,"GetSurface")
                if com(surface,"IsPlane"):
                    planes.append((bytes(extension.GetPersistReference3(face)),tuple(com(face,"Normal")),
                                   tuple(com(surface,"PlaneParams")),float(com(face,"GetArea"))))
                elif com(surface,"IsCylinder"):
                    cylinders.append((bytes(extension.GetPersistReference3(face)),tuple(com(surface,"CylinderParams")),
                                      float(com(face,"GetArea")),tuple(com(face,"GetBox"))))
        _face_indices[path] = planes,cylinders
    return _face_indices[path]


def resolve_indexed_face(component, reference):
    extension=get_component_model(component,resolve=False).Extension
    extension._FlagAsMethod("GetObjectByPersistReference3")
    status=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    face=extension.GetObjectByPersistReference3(
        VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_UI1,reference),status)
    require(face is not None and status.value==0,f"Geometry reference no longer resolved on {component.Name2}")
    return get_assembly_entity(component,face)


def plane_face(component, axis, coordinate):
    planes,_=face_index(component)
    hits=[(area,key) for key,normal,params,area in planes
          if abs(normal[axis])>0.9999 and abs(params[3+axis]-mm(coordinate))<3e-7]
    require(hits, f"Cannot identify axial face {component.Name2} {axis}={coordinate}")
    return resolve_indexed_face(component,max(hits,key=lambda row:row[0])[1])


def radial_face(component,direction,offset):
    planes,_=face_index(component)
    hits=[(area,key) for key,normal,params,area in planes
          if sum(a*b for a,b in zip(normal,direction))>0.9999
          and abs(sum(a*b for a,b in zip(params[3:6],direction))-mm(offset))<3e-7]
    require(hits,f"Cannot identify radial attachment face on {component.Name2}, {direction}")
    return resolve_indexed_face(component,max(hits,key=lambda row:row[0])[1])


def cylinder(component, radius, axis, centre=None, side=None):
    _, cylinders=face_index(component)
    hits = []
    for reference, params, area, bounds in cylinders:
        if abs(params[6] - mm(radius)) > 3e-7:
            continue
        if abs(sum(params[3+i]*axis[i] for i in range(3))) < 0.9999:
            continue
        if centre is not None:
            delta = [params[i] - mm(centre[i]) for i in range(3)]
            along = sum(delta[i]*axis[i] for i in range(3))
            if max(abs(delta[i]-along*axis[i]) for i in range(3)) > 3e-7:
                continue
        if side is not None:
            projected = sum((bounds[i]+bounds[i+3])*0.5*axis[i] for i in range(3))
            if projected*side <= 0:
                continue
        hits.append((area,reference))
    require(hits, f"Cannot identify radius {radius} cylinder on {component.Name2}, axis={axis}, centre={centre}")
    return resolve_indexed_face(component, max(hits, key=lambda row: row[0])[1])


def mate(model, name, kind, a, b, *, align=2, distance=0, lock_rotation=False):
    print(f"Adding mate: {name}",flush=True)
    select_entities_for_mate(model, a, b, mark=1)
    return add_mate5_checked(model, kind, align=align, distance=mm(distance), name=name, lock_rotation=lock_rotation)


def lock(model, name, a, b):
    model.ClearSelection2(True)
    selected = com(model.SelectionManager, "CreateSelectData")
    selected.Mark = 1
    require(a.Select4(False, selected, False) and b.Select4(True, selected, False), f"Cannot select {name}")
    return add_mate5_checked(model, 16, name=name)


def place(model, session, path, position=(0,0,0), rotation=IDENTITY, *, fixed=False):
    instance = add_component(model, path, sw=session.sw)
    require(instance is not None, f"Could not load {path}")
    selected = com(model.SelectionManager, "CreateSelectData")
    if com(instance, "IsFixed"):
        require(instance.Select4(False, selected, False), f"Cannot release {instance.Name2}")
        com(model, "UnfixComponent")
        model.ClearSelection2(True)
    util = com(session.sw, "GetMathUtility")
    util._FlagAsMethod("CreateTransform")
    values = (*rotation, *map(mm, position), 1.,0.,0.,0.)
    instance.Transform2 = util.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, values))
    if fixed:
        require(instance.Select4(False, selected, False), f"Cannot ground {instance.Name2}")
        com(model, "FixComponent")
        model.ClearSelection2(True)
    require(bool(com(instance, "IsFixed")) == fixed, f"Unexpected ground state {instance.Name2}")
    require(max(abs(a-b) for a,b in zip(values[:12], component_matrix(instance)[:12])) < 1e-8,
            f"Bad placement for {instance.Name2}")
    return instance


def fuse_stack():
    entries = [(part(name), (0,0,0), IDENTITY) for name in (P01,P02,P03,P04)]
    for x,z in SHELL_BOLT_CENTRES:
        entries.extend([(hw("M3x30"), (x,13.7,z), IDENTITY),
                        (hw("nut"), (x,-15.9,z), IDENTITY)])
    for x,z in CAP_BOLT_CENTRES:
        entries.extend([(hw("M3x10"), (x,17,z), IDENTITY),
                        (hw("nut"), (x,9.6,z), IDENTITY)])
    return entries


def gear_stack():
    entries=[(part(name),(0,0,0),IDENTITY) for name in (P12,P13)]
    for x in (-7,7):
        entries.extend([(hw("M3x10"),(x,-70,-33.5),Y_DOWN),
                        (hw("nut"),(x,-62.5,-33.5),IDENTITY)])
    return entries


def pod_stack():
    entries=[(part(P06),(0,0,0),IDENTITY),(part(P07),(0,0,0),IDENTITY),
             (hw("M3x20"),(64,24.3,0),IDENTITY),(hw("washer"),(64,23.8,0),IDENTITY),
             (hw("nut"),(64,4.5,0),IDENTITY),(part(P14),(0,0,0),IDENTITY)]
    for k in (-1,1):
        for x in (58,69):
            entries.append((hw("M3x8"),(x,0,k*15.5),(1,0,0,0,0,k,0,-k,0)))
    return entries


def save_model(session, model, path):
    require(model.ForceRebuild3(False), f"Rebuild failed: {path.name}")
    model.ClearSelection2(True)
    model.ShowNamedView2("*Isometric", 7)
    model.ViewZoomtofit2()
    require(session.save(model, path), f"Cannot save {path}")
    require(path.stat().st_size > 1000, f"Assembly is missing or incomplete: {path}")


def build_subassembly(session, stem, entries):
    path = ASSEMBLIES / (stem + ".SLDASM")
    if path.exists():
        saved=json.loads((ASSEMBLIES/f"{stem}-interference.json").read_text(encoding="utf8"))
        require(saved["interference_count"]==0 and not saved["errors"],"Resolve "+stem)
        return path
    for dependency in dict.fromkeys(row[0] for row in entries):
        session.open(dependency, silent=True)
    print(f"Building {stem} ({len(entries)} leaf components)", flush=True)
    model = session.new_assembly()
    for dependency, position, rotation in entries:
        place(model, session, dependency, position, rotation, fixed=True)
    save_model(session,model,path)
    result = get_interference_detection(model)
    (ASSEMBLIES / f"{stem}-interference.json").write_text(json.dumps(result, indent=2, ensure_ascii=False),encoding="utf-8")
    print(f"{stem}: {result['interference_count']} raw interferences", flush=True)
    session.close(model)
    require(result["interference_count"]==0,str(result)[:550])
    return path


def attach_gear(model, fuse, gear):
    lower = by_path(fuse,P02)
    bridge = by_path(gear,P13)
    mate(model, "Stand tray seat", 0, plane_face(lower,1,-17), plane_face(bridge,1,-17))
    axis_y = (0,1,0)
    for index, x in enumerate((-18,18),1):
        origin = (x,0,x)
        mate(model, f"Tray pattern diagonal {index}", 1,
             cylinder(lower,1.65,axis_y,origin),cylinder(bridge,1.65,axis_y,origin))


def mate_spinner(model, label, prop, spinner):
    centre = (64, 0, 0)
    axis = (0, 1, 0)
    mate(model, f"{label} spinner retained by hub", 1,
         cylinder(prop, 4.825, axis, centre), cylinder(spinner, 4.85, axis, centre))
    mate(model, f"{label} spinner shoulder", 0, plane_face(prop,1,23.6), plane_face(spinner,1,23.6))
    mate(model, f"{label} spinner clocking", 3,
         reference_plane(prop,"Front Plane"), reference_plane(spinner,"Front Plane"))


def blade_station(model, session, fuse, pod_path, label, angle, prop_stem):
    core = by_path(fuse,P01)
    rotation = heading(angle)
    radial = rotation[:3]
    root = tuple(v*36 for v in radial)

    def there(dependency, loc=(0,0,0), loc_rotation=IDENTITY):
        return place(model, session, dependency, shift(root,apply_rotation(loc,rotation)),
                     matmul(loc_rotation,rotation))

    arm = there(part(P05))
    pod = there(pod_path)
    prop = there(part(prop_stem))
    spinner = there(part(P09))
    print(f"{label}: locating arm root face",flush=True)
    front=radial_face(core,radial,36)
    mate(model, f"{label} root flange face",0,front,plane_face(arm,0,0))
    mate(model, f"{label} root service bore",1,cylinder(core,5,radial,(0,0,0),1),
         cylinder(arm,2.5,(1,0,0),(0,0,0)))
    mate(model, f"{label} root clocking plane",3,reference_plane(arm,"Top Plane"),reference_plane(fuse,"Top Plane"))
    require(sum(a*b for a,b in zip(component_matrix(arm)[:3],radial)) > .9999,
            f"{label}: root mate selected the inward branch: {component_matrix(arm)[:9]}")

    pod_body, motor = by_path(pod,P06), by_path(pod,P07)
    mate(model, f"{label} tilt journal concentric",1,cylinder(arm,6,(1,0,0),(0,0,0)),
         cylinder(pod_body,6.125,(1,0,0),(0,0,0)))
    mate(model, f"{label} tilt axial gap 0.25",5,plane_face(arm,0,44),plane_face(pod_body,0,44.25),distance=.25)
    add_centered_limit_angle(model, reference_plane(arm,"Front Plane"), reference_plane(pod,"Top Plane"),
                             reference_plane(arm,"Right Plane"), f"{label} tilt travel -90 to +90")

    pod_pose=component_matrix(pod)
    require(sum(a*b for a,b in zip(pod_pose[:3],radial))>.9999 and pod_pose[4]>.9999,
            f"{label}: tilt assembly did not remain centred outward: {pod_pose}")

    mate(model, f"{label} propeller spin concentric",1,cylinder(motor,2.375,(0,1,0),(64,0,0)),
         cylinder(prop,2.525,(0,1,0),(64,0,0)))
    mate(model, f"{label} propeller axial gap 0.20",5,plane_face(motor,1,20),plane_face(prop,1,20.2),
         distance=.20)
    blade_pose=component_matrix(prop)
    require(sum(a*b for a,b in zip(blade_pose[:3],radial))>.9999 and blade_pose[4]>.9999,
            f"{label}: rotor bearing changed the blade reference frame: {blade_pose}")
    mate_spinner(model,label,prop,spinner)

    for z in (-10,10):
        for item,x in (("M3x12",4),("nut",-7.4)):
            component = there(hw(item),(x,0,z),Y_TO_X)
            lock(model,f"{label} root {item} {z:+}",arm,component)
    for item,x,orientation,anchor in (
        ("M3x35",69.5,Y_TO_X,pod),("washer",69,Y_TO_X,pod),("locknut",40,LOCKNUT_CLOCKING,arm),
    ):
        component = there(hw(item),(x,0,0),orientation)
        lock(model,f"{label} tilt {item} restraint",anchor,component)
    print(f"{label}: native tilt and spin mates in place", flush=True)


def mate_errors(model):
    problems = []
    groups = [feature for feature, _ in iter_feature_tree(model, False)
              if com(feature, "GetTypeName2") == "MateGroup"]
    require(len(groups) == 1, "The top-level native mate folder was not found")
    feature = com(groups[0], "GetFirstSubFeature")
    while feature is not None:
        if str(com(feature, "GetTypeName2")).startswith("Mate"):
            warning = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            code = feature.GetErrorCode2(warning)
            if code or warning.value:
                problems.append({"name": feature.Name, "error": code, "warning": bool(warning.value)})
        feature = com(feature, "GetNextSubFeature")
    return problems


def create_full(session, subassemblies):
    require(not MAIN.exists(),f"Already delivered {MAIN}")
    fuse_path,gear_path,pod_path = subassemblies
    for dependency in (*subassemblies,part(P05),part(P09),part(PODS[0][2]),part(PODS[1][2]),
                       *(hw(name) for name in ("M3x10","M3x12","nut","M3x35","washer","locknut"))):
        session.open(dependency,silent=True)
    model = session.new_assembly()
    fuse = place(model,session,fuse_path,fixed=True)
    gear = place(model,session,gear_path)
    attach_gear(model,fuse,gear)
    for x,z in BASE_BOLT_CENTRES:
        screw = place(model,session,hw("M3x10"),(x,-19,z),Y_DOWN)
        nut = place(model,session,hw("nut"),(x,BASE_NUT_SEAT_Y,z),IDENTITY)
        lock(model,f"Gear attach screw {x:+} {z:+}",gear,screw)
        lock(model,f"Gear attach nut {x:+} {z:+}",fuse,nut)
    for label,angle,prop in PODS:
        blade_station(model,session,fuse,pod_path,label,angle,prop)

    leaf = Counter()
    for component in model.GetComponents(False):
        path = str(com(component,"GetPathName"))
        require(path,f"Missing native component path: {component.Name2}")
        if path.lower().endswith(".sldprt"):
            leaf[path.rsplit("\\",1)[-1]] += 1
    count = sum(leaf.values())
    require(count==110,f"Expected 110 physical parts, found {count}")
    require(model.ForceRebuild3(False),"Full assembly initial rebuild failed")
    errors = mate_errors(model)
    result = get_interference_detection(model)
    summary = {"leaf_count":count,"leaf_bom":dict(sorted(leaf.items())),
               "mate_errors":errors,"neutral_interference":result}
    (ASSEMBLIES/"initial-assembly-results.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    save_model(session,model,MAIN)
    require(not errors,f"Mate diagnostics: {errors}")
    print(f"Saved {count} leaf components, {result['interference_count']} raw neutral interferences",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subassemblies-only",action="store_true")
    args=parser.parse_args()
    report=json.loads((ROOT/"cad"/"brep-verification.json").read_text(encoding="utf-8"))
    require(report["status"]=="pass" and report["count"]==13,"Phase 2 gate not passed")
    require(all(len(p['standard_features'])<=12 for p in report['parts']),'Refine any feature trees over 12 before assembly')
    ASSEMBLIES.mkdir(exist_ok=True)
    with SolidWorksSession(version=2026,max_documents=45) as session:
        session.sw.CommandInProgress=True
        try:
            stand=build_subassembly(session,"VRQ_SUB_MonolithStand",gear_stack())
            pod=build_subassembly(session,"VRQ_SUB_TiltPod",pod_stack())
            if any(f['name']=='Series V2' for part_report in report['parts'] for f in part_report['standard_features']):
                body=build_subassembly(session,"VRQ_SUB_Fuselage",fuse_stack())
                if not args.subassemblies_only:
                    create_full(session,(body,stand,pod))
            else:
                print('Complete the two-line cap before closing the fuselage.')
        finally:
            session.sw.CommandInProgress=False


if __name__=="__main__":
    faulthandler.dump_traceback_later(90.0,repeat=True)
    try:
        main()
    finally:
        faulthandler.cancel_dump_traceback_later()

