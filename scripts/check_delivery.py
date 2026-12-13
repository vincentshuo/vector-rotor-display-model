"""Verify a v2 checkout without SOLIDWORKS. Run after extracting the full repository."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile


def check(root):
    root = Path(root).resolve()
    manifest = (root / "docs/SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    for row in manifest:
        digest, path = row.split("  ", 1)
        item = (root / path).resolve()
        assert root in item.parents and hashlib.sha256(item.read_bytes()).hexdigest() == digest, path
    for path in ["README.md", "README.zh-CN.md", "docs/bom-and-interfaces.md", "docs/verification-report.md"]:
        p = root / path
        for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8-sig")):
            if not link.startswith("https://"):
                assert (p.parent / link).exists(), (path, link)
    cad, fab = root / "cad", root / "manufacturing"
    with ZipFile(cad / "VRQ_V2_Pack_and_Go.zip") as z:
        assert len(z.infolist()) == 27 and z.testzip() is None
        for f in z.namelist():
            assert z.read(f) == (cad / "pack_and_go" / f).read_bytes(), f
    with ZipFile(fab / "VRQ_V2_full.zip") as z:
        assert len(z.infolist()) == 15 and z.testzip() is None
        for f in z.namelist():
            if f != "PRINT.txt":
                assert z.read(f) == ((fab / "stl_full" if f.endswith(".stl") else fab) / f).read_bytes(), f
    for path in ("motion-and-interference.json", "pack-reopen.json"):
        report = json.loads((cad / "assemblies" / path).read_text(encoding="utf-8"))
        assert len(report["poses"]) == 21 and len(report["spin"]) == 4
        for state in report["poses"].values():
            contacts = state["interference"]
            assert contacts["structural_count"] == 0 and contacts["raw_count"] == 4
            assert len(contacts["retention_fits"]) == 4 and not state["mate_errors"]
            for angle in state["angles"].values():
                assert abs(angle["actual_deg"] - angle["target_deg"]) < 1e-9
                assert angle["duct_transform_error"] < 1e-9
        for shaft in report["spin"].values():
            assert shaft["other_axes_held"] and abs(shaft["degrees"] - 360) < 1e-9
    print("Verified", len(manifest), "hashes, local links, both archives and 42 recorded poses.")


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])
