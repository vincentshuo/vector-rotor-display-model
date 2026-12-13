"""Check saved V2 parts in native SOLIDWORKS before final assembly."""

import json
from pathlib import Path

import pythoncom
from win32com.client import VARIANT

from build_joint_parts import ROOT, com, require
from sw_assembly import iter_feature_tree
from sw_session import SolidWorksSession
from sw_sketch_quality import inspect_model_sketches


ROLLBACK_TARGETS = {
    "VRQ_P05_Arm": "Stepped journal and dial blank",
    "VRQ_P06_TiltPod_Body": "Axial M3 pivot bore",
    "VRQ_P08A_Prop_CW": "Three-station blade loft",
}
STANDARD_TYPES = {
    "Extrusion", "ICE", "Boss", "BossThin", "Cut", "CutThin", "Revolution", "RevCut", "Blend", "BlendCut",
    "CirPattern", "LocalCirPattern", "Chamfer", "Fillet", "MoveCopyBody", "BoundaryBoss",
}


def features(model):
    rows = []
    for feature, depth in iter_feature_tree(model, False):
        kind = com(feature, "GetTypeName2")
        if kind in STANDARD_TYPES:
            base_kind = com(feature, "GetTypeName") if kind == "ICE" else kind
            warning = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            code = feature.GetErrorCode2(warning)
            rows.append({"name": feature.Name, "native_kind": kind, "kind": base_kind, "error": code, "warning": bool(warning.value)})
    return rows


def rollback(model, target):
    if not target:
        return None
    fm = model.FeatureManager
    fm._FlagAsMethod("EditRollback")
    before = fm.EditRollback(3, target)
    try:
        require(before, f"Cannot roll back before {target}")
        require(model.ForceRebuild3(False), f"Rebuild failed before {target}")
    finally:
        restored = fm.EditRollback(1, "")
    require(restored and model.ForceRebuild3(False), f"Cannot restore {target}")
    return {"feature": target, "before_feature": bool(before), "restored": bool(restored)}


def inspect(model, path):
    require(model.ForceRebuild3(False), "Native forced rebuild failed")
    bodies = list(model.GetBodies2(0, False) or ())
    box = com(model, "GetPartBox", True)
    size = [(box[i + 3] - box[i]) * 1000 for i in range(3)]
    props = com(model.Extension, "CreateMassProperty2")
    props.UseSystemUnits = True
    volume = props.Volume * 1e9
    quality = inspect_model_sketches(model)
    operations = features(model)
    restored = rollback(model, ROLLBACK_TARGETS.get(path.stem))
    after = features(model)
    require(after == operations, "Feature list or status changed after rollback")
    equation_manager = com(model, "GetEquationMgr")
    equations = {"linked": bool(equation_manager.LinkToFile),
                 "file": str(equation_manager.FilePath), "count": com(equation_manager, "GetCount")}
    desk_contact_ok = path.stem != "VRQ_P12_Stand_Base" or abs(box[1] * 1000 + 75.0) < 0.02
    passes = (
        len(bodies) == 1 and max(size) <= 150.0 and volume > 0 and quality["status"] == "pass"
        and desk_contact_ok and equations["linked"] and equations["count"] >= 15
        and 4 <= len(operations) <= 12 and all(not row["error"] and not row["warning"] for row in operations)
    )
    return {"part": path.name, "status": "pass" if passes else "review_required",
            "solid_bodies": len(bodies), "bbox_mm": [v * 1000 for v in box],
            "size_mm": size, "volume_mm3": volume, "sketches": quality,
            "standard_features": operations, "rollback": restored, "equations": equations,
            "desk_contact_ok": desk_contact_ok}


def run():
    parts = sorted((ROOT / "cad" / "parts").glob("VRQ_*.SLDPRT"))
    records = []
    with SolidWorksSession(version=2026, max_documents=30) as session:
        session.sw.CommandInProgress=True
        for path in parts:
            try:
                model = session.open(path, read_only=True, silent=True)
                try:
                    record = inspect(model, path)
                finally:
                    session.close(model)
            except Exception as error:
                record = {"part": path.name, "status": "error", "message": str(error)}
            records.append(record)
            condensed = {key: value for key, value in record.items()
                         if key not in {"sketches", "standard_features", "equations"}}
            if "standard_features" in record:
                condensed["feature_count"] = len(record["standard_features"])
                condensed["bad_features"] = [r for r in record["standard_features"] if r["error"] or r["warning"]]
                condensed["fully_defined"] = record["sketches"]["status"] == "pass"
                condensed["equations_linked"] = record["equations"]["linked"]
            print(json.dumps(condensed, ensure_ascii=False), flush=True)
        session.sw.CommandInProgress=False
    result = {"status": "pass" if len(records) == 13 and all(r["status"] == "pass" for r in records)
              else "review_required", "count": len(records), "parts": records}
    output = ROOT / "cad" / "brep-verification.json"
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    require(result["status"] == "pass", f"B-Rep gate did not pass; see {output}")


if __name__ == "__main__":
    run()

