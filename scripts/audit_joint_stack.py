"""Check the complete Phase 1 component stack and bolt-to-bolt clearance."""

import json
from pathlib import Path

import pythoncom
from win32com.client import VARIANT

from build_hardware import HARDWARE, OUTPUT as HARDWARE_DIR
from smoke_tilt import com, mm, require
from sw_assembly import add_component, get_interference_detection
from sw_session import SolidWorksSession
from verify_joint import JOINT, PARTS


IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1)
Y_TO_X = (0, -1, 0, 1, 0, 0, 0, 0, 1)
LOCKNUT_CLOCKING = (0, 0, 1, -1, 0, 0, 0, -1, 0)


def hw(key):
    return HARDWARE_DIR / (HARDWARE[key][0] + ".SLDPRT")


def part(name):
    return PARTS / (name + ".SLDPRT")


def place(assembly, session, utility, path, position, rotation):
    component = add_component(assembly, path, sw=session.sw)
    require(component is not None, f"Cannot insert {path}")
    data = com(assembly.SelectionManager, "CreateSelectData")
    require(component.Select4(False, data, False), f"Cannot select {component.Name2}")
    if com(component, "IsFixed"):
        com(assembly, "UnfixComponent")
    utility._FlagAsMethod("CreateTransform")
    array = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    (*rotation, *map(mm, position), 1.0, 0.0, 0.0, 0.0))
    component.Transform2 = utility.CreateTransform(array)
    require(component.Select4(False, data, False), "Cannot select component for grounding")
    com(assembly, "FixComponent")
    require(com(component, "IsFixed"), "Component did not stay fixed for static stack check")
    assembly.ClearSelection2(True)
    actual = component.Transform2.ArrayData
    require(max(abs(a - b) for a, b in zip(actual[:12], array.value[:12])) < 1e-7,
            f"Incorrect placement on {component.Name2}: {actual}")
    return component


def native_clearance(assembly, a, b):
    manager = com(assembly, "ClearanceVerificationManager")
    require(manager is not None, "Cannot get native clearance manager")
    manager.CheckClearanceBetween = 0
    manager.IgnoreClearanceEqualToSpecifiedValue = False
    manager.TreatSubAssembliesAsComponents = False
    require(manager.SetMinimumAcceptableClearance(mm(5)), "Cannot set clearance test threshold")
    items = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [a, b])
    err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    manager._FlagAsMethod("SetComponentsOrFacesToCheck")
    require(manager.SetComponentsOrFacesToCheck(items, None, err),
            f"Cannot set components for native clearance verification: {err.value}")
    result = list(com(manager, "CalculateClearances") or [])
    require(result, "Expected bolt clearance within 5 mm")
    return min(float(item.ClearanceValue) * 1000 for item in result)


def run():
    placement = [
        ("arm", part("VRQ_P05_Arm"), (0, 0, 0), IDENTITY),
        ("pod", part("VRQ_P06_TiltPod_Body"), (0, 0, 0), IDENTITY),
        ("motor", part("VRQ_P07_Motor_Dummy"), (0, 0, 0), IDENTITY),
        ("prop", part("VRQ_P08A_Prop_CW"), (0, 0, 0), IDENTITY),
        ("spinner", part("VRQ_P09_Prop_Spinner"), (0, 0, 0), IDENTITY),
        ("horizontal", hw("M3x35"), (69.5, 0, 0), Y_TO_X),
        ("horizontal washer", hw("washer"), (69, 0, 0), Y_TO_X),
        ("horizontal nut", hw("locknut"), (40, 0, 0), LOCKNUT_CLOCKING),
        ("vertical", hw("M3x20"), (64, 24.3, 0), IDENTITY),
        ("vertical washer", hw("washer"), (64, 23.8, 0), IDENTITY),
        ("vertical nut", hw("nut"), (64, 4.5, 0), IDENTITY),
    ]
    with SolidWorksSession(version=2026, max_documents=30) as session:
        for path in dict.fromkeys(row[1] for row in placement):
            session.open(path, silent=True)
        model = session.new_assembly()
        math_utility = com(session.sw, "GetMathUtility")
        components = {}
        for name, path, position, orientation in placement:
            components[name] = place(model, session, math_utility, path, position, orientation)
        require(model.ForceRebuild3(False), "Cannot rebuild stack")
        clearance = native_clearance(model, components["horizontal"], components["vertical"])
        record = {"native_bolt_clearance_mm": clearance, "acceptance_threshold_mm": 2.5,
                  "interference": get_interference_detection(model)}
        print(json.dumps(record, ensure_ascii=False, indent=2), flush=True)
        require(clearance >= 2.5 - 1e-6, "Insufficient bolt clearance")
        model.ShowNamedView2("*Isometric", 7)
        model.ViewZoomtofit2()
        path = JOINT / "VRQ_TEST_FastenerStack.SLDASM"
        require(not path.exists(), str(path))
        require(session.save(model, path), "Cannot save stack evidence")
        (JOINT / "joint-stack-results.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )


if __name__ == "__main__":
    run()

