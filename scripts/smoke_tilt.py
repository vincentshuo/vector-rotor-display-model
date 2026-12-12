"""Build and verify the native SOLIDWORKS Phase 0 tilt-joint fixture."""

import argparse
import json
import math
import os
from pathlib import Path
import sys

SKILL = Path(os.environ.get("VRQ_SOLIDWORKS_SKILL", r"C:\Users\shiw2\.codex\skills\solidworks-automation"))
sys.path.insert(0, str(SKILL / "scripts"))

import pythoncom
from win32com.client import VARIANT, dynamic

from sw_assembly import (
    SW_MATE_DISTANCE,
    add_component,
    add_concentric_mate_by_cylinders,
    add_mate5_checked,
    build_transform_data_x,
    collect_mate_feature_summary,
    get_assembly_entity,
    get_component_feature_entity,
    get_component_model,
    get_interference_detection,
    iter_feature_tree,
    select_entities_for_mate,
)
from sw_connect import get_com_member as com, mm
from sw_part import extrude_boss, sketch, sketch_circle, sketch_rectangle
from sw_session import SolidWorksSession
from sw_sketch_quality import fully_define_sketch, inspect_model_sketches

SW_MATE_ANGLE = 6
ANGLE_DIRECTION_MARK = 67108864
PHYSICAL_ANGLES = (0, -60, -90, -105, -60, 0, 60, 90, 105, 60, 0)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def add_centered_limit_angle(assembly, fixed_quadrature, moving_zero, axis, name):
    """Constrain physical ±90° with an oriented native 0…180° angle centered at 90°.

    fixed_quadrature and moving_zero are perpendicular at the physical zero.
    axis is a plane normal or reference axis along the joint.
    """
    select_entities_for_mate(assembly, fixed_quadrature, moving_zero, mark=1)
    require(axis.Select2(True, ANGLE_DIRECTION_MARK), "Cannot select the angle direction reference")
    data = assembly.CreateMateData(SW_MATE_ANGLE)
    require(data is not None, "CreateMateData(swMateANGLE) returned no definition")
    selected = assembly.SelectionManager
    data.EntitiesToMate = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [
        selected.GetSelectedObject6(1, 1), selected.GetSelectedObject6(2, 1),
    ])
    data.ReferenceEntity = selected.GetSelectedObject6(1, ANGLE_DIRECTION_MARK)
    data.MateAlignment = 0
    data.FlipDimension = True
    data.IsAdvancedMate = True
    data.MinimumAngle = 0.0
    data.MaximumAngle = math.pi
    data.Angle = math.pi / 2
    feature = assembly.CreateMate(data)
    require(feature is not None, "No advanced angle feature")
    feature.Name = name
    assembly.ClearSelection2(True)
    return feature


def flat_x_face(component, x_mm):
    x = mm(x_mm)
    part = get_component_model(component, resolve=False)
    faces = [
        face
        for body in part.GetBodies2(0, False)
        for face in com(body, "GetFaces")
        if com(com(face, "GetSurface"), "IsPlane")
    ]
    candidates = [face for face in faces if max(abs(com(face, "GetBox")[index] - x)
                                                for index in (0, 3)) < 1e-7]
    require(len(candidates) == 1, f"Expected a unique axial face at X={x_mm} mm, got {len(candidates)}")
    return get_assembly_entity(component, candidates[0])


def draw_part(session, path, profiles):
    model = session.new_part()
    for name, depth, reverse, draw in profiles:
        with sketch(model, "Right Plane") as profile:
            draw(model)
            fully_define_sketch(model)
        feature = extrude_boss(model, profile, mm(depth), direction=reverse)
        require(feature is not None, f"Feature failed: {name}")
        feature.Name = name
    require(model.ForceRebuild3(False), f"{path.name} did not rebuild")
    bodies = model.GetBodies2(0, False)
    require(len(bodies or ()) == 1, f"{path.name} requires one solid")
    require(model.ForceRebuild3(False), f"{path.name} did not rebuild")
    record = {"bbox_mm": [v * 1000 for v in com(model, "GetPartBox", True)],
              "sketches": inspect_model_sketches(model)}
    require(record["sketches"]["status"] == "pass", str(record))
    require(session.save(model, path), f"Failed to save {path}")
    session.close(model)
    return record


def draw_pod(model):
    sketch_rectangle(model, 0.0, 0.0, mm(18), mm(24))
    sketch_circle(model, 0.0, 0.0, mm(6.125))


def transform(assembly, pod, target_deg):
    requested = pod.Transform2
    requested.ArrayData = VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        build_transform_data_x(mm(0.25), 0.0, 0.0, -math.radians(target_deg)),
    )
    return bool(pod.SetTransformAndSolve2(requested))


def pose(pod):
    values = list(pod.Transform2.ArrayData)
    return math.degrees(math.atan2(values[5], values[4])), [v * 1000 for v in values[9:12]]


def rebuild_and_check(assembly, pod, target, math_utility, x_translation_mm=0.25):
    current, _translation = pose(pod)
    delta = target - current
    accepted = True
    if abs(delta) > 1e-8:
        drag = com(assembly, "GetDragOperator")
        require(drag.AddComponent(pod, False), "Drag operator refused the mobile pod")
        drag.CollisionDetectionEnabled = False
        drag.DynamicClearanceEnabled = False
        drag.TransformType = 1
        drag.DragMode = 2
        steps = math.ceil(abs(delta) / 5)
        math_utility._FlagAsMethod('CreateTransform')
        increment = math_utility.CreateTransform(VARIANT(
            pythoncom.VT_ARRAY | pythoncom.VT_R8,
            build_transform_data_x(0, 0, 0, -math.radians(delta / steps)),
        ))
        require(com(drag, "BeginDrag"), "Cannot begin native drag")
        drag._FlagAsMethod("Drag")
        try:
            for _ in range(steps):
                accepted = bool(drag.Drag(increment))
        finally:
            require(com(drag, "EndDrag"), "Cannot finish native drag")
    require(assembly.ForceRebuild3(False), f"Rebuild failed at {target}°")
    actual, translation = pose(pod)
    expected = min(90, max(-90, target))
    record = {"target_deg": target, "actual_deg": actual, "solver_return": accepted, "translation_mm": translation}
    print(json.dumps(record), flush=True)
    require(abs(actual - expected) < 0.02, f"Expected {expected}°, observed {actual}° at target {target}°")
    require(abs(translation[0] - x_translation_mm) < 1e-5 and max(map(abs, translation[1:])) < 1e-5,
            f"Incorrect axial/radial translation: {translation}")
    interference = get_interference_detection(assembly)
    require(interference["status"] == "pass" and interference["interference_count"] == 0, str(interference))
    return {**record, "native_interference_count": interference["interference_count"]}


def check_mates(assembly):
    records = collect_mate_feature_summary(assembly)
    errors = {}
    limit = None
    for feature, _ in iter_feature_tree(assembly):
        name = str(feature.Name)
        if not name.startswith("VRQ_"):
            continue
        warning = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
        errors[name] = [int(feature.GetErrorCode2(warning)), bool(warning.value)]
        if name == "VRQ_LimitAngle":
            data = com(feature, "GetDefinition")
            limit = {
                "advanced": bool(data.IsAdvancedMate),
                "minimum_deg": math.degrees(data.MinimumAngle),
                "maximum_deg": math.degrees(data.MaximumAngle),
            }
    require(len(errors) == 3 and all(pair == [0, False] for pair in errors.values()), str(errors))
    require(limit and limit["advanced"] and abs(limit["minimum_deg"]) < 1e-9
            and abs(limit["maximum_deg"] - 180) < 1e-9, str(limit))
    return {"features": records, "errors_and_warnings": errors, "limit_angle": limit}


def make_assembly(session, shaft_path, pod_path):
    session.open(shaft_path, silent=True)
    session.open(pod_path, silent=True)
    assembly = session.new_assembly()
    shaft = add_component(assembly, shaft_path, x=mm(2.5), sw=session.sw)
    pod = add_component(assembly, pod_path, x=mm(0.25), sw=session.sw)
    require(shaft is not None and pod is not None, "Unable to add fixture components")
    require(com(shaft, "IsFixed") and not com(pod, "IsFixed"), "Unexpected component grounding")
    transform(assembly, pod, 0)
    add_concentric_mate_by_cylinders(
        assembly, shaft, pod, (mm(5.999), mm(6.001)), (mm(6.124), mm(6.126)),
        name="VRQ_Concentric",
    )
    com(assembly.Extension, "GetLastFeatureAdded").Name = "VRQ_Concentric"
    transform(assembly, pod, 0)
    select_entities_for_mate(assembly, flat_x_face(shaft, 0), flat_x_face(pod, 0))
    add_mate5_checked(assembly, SW_MATE_DISTANCE, align=1, distance=mm(0.25), name="VRQ_AxialGap")
    com(assembly.Extension, "GetLastFeatureAdded").Name = "VRQ_AxialGap"
    add_centered_limit_angle(
        assembly,
        get_component_feature_entity(shaft, "Front Plane", resolve=False),
        get_component_feature_entity(pod, "Top Plane", resolve=False),
        get_component_feature_entity(shaft, "Right Plane", resolve=False),
        "VRQ_LimitAngle",
    )
    return assembly, pod


def open_checked(session, path, *, allow_needs_regen=False):
    errors = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    app = dynamic.Dispatch(session.sw._oleobj_)
    app._FlagAsMethod("OpenDoc6")
    model = app.OpenDoc6(str(path), 2, 1 | 16 | 64, "", errors, warnings)
    if model is not None:
        session._remember(model)
    acceptable_warnings = (0, 32) if allow_needs_regen else (0,)
    require(model is not None and errors.value == 0 and warnings.value in acceptable_warnings,
            f"OpenDoc6 errors={errors.value}, warnings={warnings.value}")
    return model, warnings.value


def close_fixture(session, assembly, paths):
    session.close(assembly)
    for path in paths:
        doc = session.sw.GetOpenDocumentByName(str(path))
        if doc is not None:
            session.close(doc)
    require(all(session.sw.GetOpenDocumentByName(str(path)) is None
                for path in paths), "Fixture still open at reopen gate")


def run(output, reuse_parts=False, verify_existing=False):
    output.mkdir(parents=True, exist_ok=True)
    shaft_path = output / "smoke_journal.SLDPRT"
    pod_path = output / "smoke_pod.SLDPRT"
    asm_path = output / "smoke_tilt.SLDASM"
    with SolidWorksSession(version=2026, max_documents=30) as session:
        active = session.active_doc
        report = {
            "computer": os.environ.get("COMPUTERNAME"),
            "connection": session.connection_info,
            "revision": com(session.sw, "RevisionNumber"),
            "initial_document": com(active, "GetTitle") if active is not None else None,
            "parts": {},
        }
        print(json.dumps(report, ensure_ascii=False), flush=True)
        if not reuse_parts and not verify_existing:
            report["parts"]["journal"] = draw_part(session, shaft_path, [
                ("Mounting flange", 5, True, lambda m: sketch_circle(m, 0, 0, mm(10))),
                ("Journal diameter 12", 10, False, lambda m: sketch_circle(m, 0, 0, mm(6))),
            ])
            report["parts"]["pod"] = draw_part(session, pod_path, [("Pod with diameter 12.25 bore", 12, False, draw_pod)])
        utility = com(session.sw, "GetMathUtility")
        paths = (asm_path, shaft_path, pod_path)
        if verify_existing:
            assembly, warning = open_checked(session, asm_path, allow_needs_regen=True)
            report["initial_reopen_warning"] = warning
            pod = next(c for c in com(assembly, "GetComponents", True) if Path(com(c, "GetPathName")) == pod_path)
        else:
            assembly, pod = make_assembly(session, shaft_path, pod_path)
            warning = 0
        if not verify_existing:
            report["before_reopen"] = [rebuild_and_check(assembly, pod, theta, utility) for theta in PHYSICAL_ANGLES]
        report["mates_before_reopen"] = check_mates(assembly)
        assembly.ShowNamedView2("*Isometric", 7)
        assembly.ViewZoomtofit2()
        com(assembly, "EditRebuild3")
        require(assembly.ForceRebuild3(False), "Final rebuild failed before saving")
        if verify_existing:
            save_errors = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            save_warnings = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            saving = dynamic.Dispatch(assembly._oleobj_)
            saving._FlagAsMethod("Save3")
            saved = saving.Save3(1 | 4, save_errors, save_warnings)
            report["save_codes"] = [save_errors.value, save_warnings.value]
            require(saved and save_errors.value == 0, f"Save3 status: {report['save_codes']}")
        else:
            require(session.save(assembly, asm_path), "Assembly save failed")
        close_fixture(session, assembly, paths)
        assembly, warning = open_checked(session, asm_path, allow_needs_regen=True)
        require(assembly.ForceRebuild3(False), "Rebuild failed after native reopen")
        components = list(com(assembly, "GetComponents", True))
        require(len(components) == 2, "Expected two resolved components after reopen")
        require({Path(com(c, "GetPathName")) for c in components} == {shaft_path, pod_path},
                "Assembly references after reopen do not match the two fixture parts")
        pod = next(c for c in components if Path(com(c, "GetPathName")) == pod_path)
        report["reopen_errors"] = 0
        report["reopen_warnings"] = warning
        report["mates_after_reopen"] = check_mates(assembly)
        report["after_reopen"] = [rebuild_and_check(assembly, pod, theta, utility) for theta in PHYSICAL_ANGLES]
        report["mate_api"] = {"concentric_and_gap": "IAssemblyDoc.AddMate5", "limit": "CreateMateData / CreateMate"}
        report["drive_api"] = "IAssemblyDoc.GetDragOperator / IDragOperator.Drag"
        report["status"] = "pass"
        (output / "phase-0-results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "cad" / "smoke_test")
    parser.add_argument("--reuse-parts", action="store_true")
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    run(args.output.resolve(), args.reuse_parts, args.verify_existing)

