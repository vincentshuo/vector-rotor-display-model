"""Export the Phase 1 print coupons and exercise the arm/pod mechanical joint."""

import argparse
import json
from pathlib import Path
from struct import Struct

import pythoncom
from win32com.client import VARIANT

from smoke_tilt import (
    add_centered_limit_angle, build_transform_data_x, com, flat_x_face,
    get_interference_detection, mm, require,
)
from sw_assembly import (
    SW_MATE_DISTANCE, add_component, add_concentric_mate_by_cylinders, add_mate5_checked,
    get_component_feature_entity, select_entities_for_mate,
)
from sw_measure import inspect_interference
from sw_session import SolidWorksSession
from smoke_tilt import rebuild_and_check


ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "cad" / "parts"
JOINT = ROOT / "cad" / "joint_test"
STLS = ROOT / "manufacturing" / "stl_test_joint"
FACET = Struct("<12fH")


def align_for_print(raw_path, destination, nose_down):
    contents = raw_path.read_bytes()
    count = int.from_bytes(contents[80:84], "little")
    require(count > 0 and len(contents) == 84 + count * FACET.size, "Expected SolidWorks binary STL")
    extent_min = [float("inf")] * 3
    extent_max = [float("-inf")] * 3
    oriented = []

    def rotate(triple):
        x, y, z = triple
        return (y, -z, -x) if nose_down else (y, z, x)

    for offset in range(84, len(contents), FACET.size):
        values = FACET.unpack_from(contents, offset)
        normal = rotate(values[:3])
        points = [rotate(values[i:i+3]) for i in (3, 6, 9)]
        for point in points:
            extent_min = [min(before, value) for before, value in zip(extent_min, point)]
            extent_max = [max(before, value) for before, value in zip(extent_max, point)]
        oriented.append((normal, points, values[12]))
    with destination.open("wb") as output:
        output.write(contents[:84])
        for normal, points, flags in oriented:
            vertices = [v - minimum for point in points for v, minimum in zip(point, extent_min)]
            output.write(FACET.pack(*normal, *vertices, flags))
    return {"file": destination.name, "triangles": count,
            "envelope_mm": [hi - lo for lo, hi in zip(extent_min, extent_max)]}


def export_coupons(session):
    STLS.mkdir(parents=True, exist_ok=True)
    result = []
    for path, nose_down in [
        (JOINT / "VRQ_P05_Arm_Stub.SLDPRT", False),
        (PARTS / "VRQ_P06_TiltPod_Body.SLDPRT", True),
    ]:
        doc = session.open(path, silent=True, read_only=True)
        raw = JOINT / f"{path.stem}-native.stl"
        require(session.export(doc, raw), f"Native STL export failed for {path.name}")
        result.append(align_for_print(raw, STLS / path.with_suffix(".stl").name, nose_down))
        raw.unlink()
        session.close(doc)
    (JOINT / "stl-test-results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def component_origin(assembly, component, utility, ground):
    select_data = com(assembly.SelectionManager, "CreateSelectData")
    require(component.Select4(False, select_data, False), "Cannot select component")
    if com(component, "IsFixed"):
        com(assembly, "UnfixComponent")
    array = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, build_transform_data_x(0, 0, 0))
    utility._FlagAsMethod("CreateTransform")
    component.Transform2 = utility.CreateTransform(array)
    if ground:
        require(component.Select4(False, select_data, False), "Cannot reselect anchor component")
        com(assembly, "FixComponent")
    assembly.ClearSelection2(True)


def exercise_joint(session):
    arm_path = PARTS / "VRQ_P05_Arm.SLDPRT"
    pod_path = PARTS / "VRQ_P06_TiltPod_Body.SLDPRT"
    for path in (arm_path, pod_path):
        session.open(path, silent=True)
    assembly = session.new_assembly()
    utility = com(session.sw, "GetMathUtility")
    arm = add_component(assembly, arm_path, sw=session.sw)
    pod = add_component(assembly, pod_path, sw=session.sw)
    require(arm is not None and pod is not None, "Cannot populate arm and pod")
    component_origin(assembly, arm, utility, ground=True)
    component_origin(assembly, pod, utility, ground=False)
    add_concentric_mate_by_cylinders(
        assembly, arm, pod, (mm(5.999), mm(6.001)), (mm(6.124), mm(6.126)),
        name="Joint bearing",
    )
    select_entities_for_mate(assembly, flat_x_face(arm, 44), flat_x_face(pod, 44.25))
    add_mate5_checked(assembly, SW_MATE_DISTANCE, align=1, distance=mm(0.25), name="0.25 mm joint gap")
    add_centered_limit_angle(
        assembly,
        get_component_feature_entity(arm, "Front Plane", resolve=False),
        get_component_feature_entity(pod, "Top Plane", resolve=False),
        get_component_feature_entity(arm, "Right Plane", resolve=False),
        "Tilt limit",
    )
    poses = []
    for theta in (0, -60, -90, -105, 0, 60, 90, 105, 0):
        results = rebuild_and_check(assembly, pod, theta, utility, x_translation_mm=0.0)
        if abs(theta) == 90:
            results["native_contact_evidence"] = inspect_interference(assembly, treat_coincidence_as_interference=True)
        poses.append(results)
    require(get_interference_detection(assembly)["interference_count"] == 0, "Neutral pose overlaps")
    assembly.ShowNamedView2("*Isometric", 7)
    assembly.ViewZoomtofit2()
    result = JOINT / "VRQ_TEST_TiltJoint.SLDASM"
    require(not result.exists(), f"Assembly already exists: {result}")
    require(session.save(assembly, result), "Cannot save joint fixture")
    (JOINT / "joint-motion-results.json").write_text(json.dumps(poses, indent=2, ensure_ascii=False) + "\n",
                                                   encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("print", "motion"))
    args = parser.parse_args()
    with SolidWorksSession(version=2026, max_documents=30) as session:
        if args.action == "print":
            print(json.dumps(export_coupons(session), indent=2))
        else:
            session.sw.CommandInProgress=True
            try:
                exercise_joint(session)
            finally:
                session.sw.CommandInProgress=False

