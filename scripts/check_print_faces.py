"""Flag downward sloping triangles for review. No slicer-specific bridge rules."""
import json
import numpy as np
from export_stls import dtype, out


def main():
    result = {}
    for f in sorted(out.glob("*.stl")):
        a, b, c = np.fromfile(f, dtype=dtype, offset=84)["p"].astype(float).transpose(1, 0, 2)
        n = np.cross(b - a, c - a) / 2
        projected = -n[:, 2]
        base = np.maximum.reduce([a[:, 2], b[:, 2], c[:, 2]]) < .001
        low = projected > np.linalg.norm(n, axis=1) * np.cos(np.deg2rad(45)) + 1e-7
        result[f.stem.split("_")[1]] = {
            "bed_contact_mm2": round(float(projected[base].sum()), 2),
            "downward_under_45_projected_mm2": round(float(projected[low & ~base].sum()), 2)
        }
    assert len(result) == 13
    (out.parent / "print-faces.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(result)


if __name__ == "__main__":
    main()
