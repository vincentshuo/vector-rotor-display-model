"""Refit four quick-release nuts in the existing native assembly."""
import json
import math

import pythoncom
from win32com.client import VARIANT

from build_airframe import BASE_NUT_SEAT_Y
from build_full_assembly import ASSEMBLIES, MAIN, P02, component_matrix, lock, mate_errors
from build_joint_parts import ROOT, com, mm, require
from check_full_motion import get_path_stem, interference_at
from inspect_baseline_parts import inspect
from sw_session import SolidWorksSession


def refit_pockets(session):
    path = MAIN.parent.parent / "parts" / f"{P02}.SLDPRT"
    model = session.open(path, silent=True)
    feature = com(model, "FeatureByName", "36 mm base nut pockets")
    require(feature is not None, "Base nut pocket feature missing")
    definition = com(feature, "GetDefinition")
    depth = mm(-12 - BASE_NUT_SEAT_Y)
    require(definition is not None, "Cannot access existing nut pocket definition")
    if abs(definition.GetDepth(True) - depth) > 1e-8:
        require(definition.AccessSelections(model, VARIANT(pythoncom.VT_DISPATCH, None)),
                "Cannot edit existing nut pocket cut")
        definition.SetDepth(True, depth)
        require(feature.ModifyDefinition(definition, model, VARIANT(pythoncom.VT_DISPATCH, None)),
                "Cannot save existing nut pocket depth")
    require(abs(com(feature, "GetDefinition").GetDepth(True) - depth) < 1e-8, "Pocket depth readback differs")
    record = inspect(model, path)
    require(record["status"] == "pass", str(record))
    require(session.save(model), "Cannot save corrected base shell")
    session.close(model)
    report_path = ROOT / "cad" / "brep-verification.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["parts"] = [record if item["part"] == path.name else item for item in report["parts"]]
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (path.with_suffix(".json")).write_text(json.dumps(record["sketches"], ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    print(f"Verified all four pockets {depth * 1000:.2f} mm deep", flush=True)


def refit_nuts(session):
    model = session.open(MAIN, silent=True)
    require(model.ForceRebuild3(False), "Cannot rebuild base shell references")
    top = tuple(model.GetComponents(True))
    fuselage = next(c for c in top if get_path_stem(c) == "VRQ_SUB_Fuselage")
    nuts = [c for c in top if get_path_stem(c) == "HW_ISO4032_M3_Nut"
            and all(math.isclose(abs(component_matrix(c)[i]), .018, abs_tol=2e-7) for i in (9, 11))]
    require(len(nuts) == 4, f"Expected four quick-release nuts, found {len(nuts)}")
    utility = com(session.sw, "GetMathUtility")
    utility._FlagAsMethod("CreateTransform")
    for nut in nuts:
        data = list(component_matrix(nut))
        if abs(data[10] - mm(BASE_NUT_SEAT_Y)) < 1e-8:
            continue
        x, z = (round(data[i] * 1000) for i in (9, 11))
        name = f"Gear attach nut {x:+} {z:+}"
        original = com(model, "FeatureByName", name)
        require(original is not None and original.Select2(False, 0), f"Cannot select old {name}")
        require(com(model.Extension, "DeleteSelection2", 0), f"Cannot release old {name}")
        model.ClearSelection2(True)
        data[10] = mm(BASE_NUT_SEAT_Y)
        nut.Transform2 = utility.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data))
        lock(model, name, fuselage, nut)
        require(abs(component_matrix(nut)[10] - data[10]) < 1e-8, f"Incorrect seating for {name}")
        print(f"{name} seated at Y={BASE_NUT_SEAT_Y} mm", flush=True)
    require(model.ForceRebuild3(False), "Cannot rebuild after base nut refit")
    result = interference_at(model)
    require(result["structural_count"] == 0 and not mate_errors(model), str(result))
    require(session.save(model), "Cannot save amended top assembly")
    result_path = ASSEMBLIES / "gear-nut-refit.json"
    result_path.write_text(json.dumps({"nut_seat_y_mm": BASE_NUT_SEAT_Y, "interference": result},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{result['structural_count']} structural interferences and {len(result['retention_fits'])} cap fits", flush=True)


if __name__ == "__main__":
    with SolidWorksSession(version=2026, max_documents=42) as sw_session:
        refit_pockets(sw_session)
        refit_nuts(sw_session)

