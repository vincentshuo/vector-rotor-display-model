"""Conservative 360-degree clearance check for each as-exported mesh pair."""
import json
import numpy as np
from export_stls import dtype, out


def read(code):
    return json.loads((out.parent / (code + "-sweep.json")).read_text(encoding="utf8"))


def separation(triangle, floor):
    # Clip each duct triangle to the prop's half-space, including edge interiors.
    points = []
    for a, b in zip(triangle, np.roll(triangle, 1, axis=0)):
        if a[2] >= floor:
            points.append(a[:2])
        if (a[2] < floor) != (b[2] < floor):
            points.append((a + (b - a) * ((floor - a[2]) / (b[2] - a[2])))[:2])
    if not points:
        return float("inf")
    # The minimum projection on any fixed unit vector bounds the entire convex
    # polygon's radial distance below. Use the direction of its mean point.
    direction = np.mean(points, axis=0)
    return float(np.min(np.array(points) @ (direction / np.linalg.norm(direction))))


def main():
    p = np.fromfile(next(out.glob("VRQ_P14_*.stl")), dtype=dtype, offset=84)["p"].astype(float)
    # -Y up. Both horizontal extrema on the sculpted duct are symmetric.
    assert np.allclose(np.ptp(p[:, :, :2], axis=(0, 1)), [112, 112], atol=.001)
    assert abs(read("P14")["max_height_mm"] - 26.5) < .001
    p[:, :, :2] -= [56., 56.]
    p[:, :, 2] = 26.5 - p[:, :, 2]
    results = {}
    for code in ("P08A", "P08B"):
        blade = read(code)
        # Inflate the swept cylinder by 0.01 mm for mesh translation rounding.
        ceiling = blade["max_radius_mm"] + .01
        floor = blade["minimum_y_mm"] - .01
        bound = min(separation(t, floor) for t in p)
        assert bound > ceiling
        results[code] = dict(shaft_rotation_degrees=360, inflated_radius_mm=ceiling,
                             bottom_mm=floor, duct_radial_lower_bound_mm=bound,
                             radial_margin_in_shared_height_mm=bound-ceiling)
    (out.parent / "duct-clearance.json").write_text(json.dumps(results, indent=2), encoding="utf8")
    print(results)


if __name__ == "__main__":
    main()
