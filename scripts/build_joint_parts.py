"""Generate the baseline's native P05 and P06 tilt-joint geometry."""

import argparse
from contextlib import contextmanager
import json
from math import cos, radians, sin, tau
from pathlib import Path
import re

from smoke_tilt import SKILL, com, mm, require
from sw_appearance import material_values, material_variant, set_document_appearance, verify_appearance
from sw_connect import create_empty_dispatch_variant
from sw_part import _ensure_sketch_selected, revolve_boss, sketch
from sw_session import SolidWorksSession
from sw_sketch_quality import fully_define_sketch, inspect_model_sketches, inspect_sketch


ROOT = Path(__file__).resolve().parents[1]
PARAMETERS = ROOT / "cad" / "equations.txt"
AXES = {"X": (0, "Right Plane"), "Y": (1, "Top Plane"), "Z": (2, "Front Plane")}
GRAPHITE = (38, 42, 48)
ORANGE = (240, 80, 30)


def parameter_values():
    values = {}
    for line in PARAMETERS.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r'"(\w+)" = ([\d.]+)mm', line)
        require(match is not None, f"Invalid equation-file line: {line}")
        values[match[1]] = float(match[2])
    return values


def project(matrix, axis, coordinates):
    point = list(map(mm, coordinates))
    point.insert(axis, 0.0)
    return tuple(sum(point[i] * matrix[i * 3 + j] for i in range(3)) + matrix[9 + j] for j in range(2))


class Section:
    def __init__(self, model, axis):
        self.model = model
        self.manager = model.SketchManager
        self.axis = axis
        self.transform = list(com(com(self.manager, "ActiveSketch"), "ModelToSketchTransform").ArrayData)
        self.normal = self.transform[axis * 3 + 2]
        self.pending_links = []
        self.explicit_points = []

    def xy(self, point):
        return (*project(self.transform, self.axis, point), 0.0)

    def polygon(self, points, *, coordinate_dimensions=False):
        edges = []
        for a, b in zip(points, points[1:] + points[:1]):
            edge = self.manager.CreateLine(*self.xy(a), *self.xy(b))
            require(edge is not None, f"Failed to create segment {a} → {b}")
            edges.append(edge)
        if self.manager.AddToDB:
            self.pending_links += list(zip(edges, edges[1:] + edges[:1]))
        if coordinate_dimensions:
            self.explicit_points.extend((com(edge, "GetStartPoint2"), self.xy(point)) for edge, point in zip(edges, points))
        return edges

    def rectangle(self, a, b):
        return self.polygon([a, (b[0], a[1]), b, (a[0], b[1])])

    def circle(self, center, diameter):
        edge = self.manager.CreateCircleByRadius(*self.xy(center), mm(diameter / 2))
        require(edge is not None, f"Failed to create circle Ø{diameter}")
        return edge

    def sector(self, r1, r2, low, high):
        def polar(radius, angle):
            return radius * cos(radians(angle)), radius * sin(radians(angle))

        def arc(radius, begin, end):
            origin = self.xy((0, 0))
            a = self.xy(polar(radius, begin))
            b = self.xy(polar(radius, end))
            basis_a, basis_b = self.xy((1, 0)), self.xy((0, 1))
            sign = basis_a[0] * basis_b[1] - basis_a[1] * basis_b[0]
            direction = 1 if (end - begin) * sign > 0 else -1
            return self.manager.CreateArc(*origin, *a, *b, direction)

        edges = [
            arc(r2, low, high),
            self.manager.CreateLine(*self.xy(polar(r2, high)), *self.xy(polar(r1, high))),
            arc(r1, high, low),
            self.manager.CreateLine(*self.xy(polar(r1, low)), *self.xy(polar(r2, low))),
        ]
        require(all(edge is not None for edge in edges), "Cannot create annular sector")
        if self.manager.AddToDB:
            self.pending_links += list(zip(edges, edges[1:] + edges[:1]))

    def close_joints(self):
        for first, second in self.pending_links:
            a, b = com(first, "GetEndPoint2"), com(second, "GetStartPoint2")
            self.model.ClearSelection2(True)
            require(a.Select4(False, create_empty_dispatch_variant())
                    and b.Select4(True, create_empty_dispatch_variant()), "Cannot select coincident endpoints")
            self.model.SketchAddConstraints("sgCOINCIDENT")
        self.model.ClearSelection2(True)

    def dimension_points(self):
        origin_names = ("点1@原点", "Point1@Origin", "Point1@原点", "点1@Origin")
        blank = create_empty_dispatch_variant()
        reference, _ = next((item for item in self.explicit_points
                             if abs(item[1][0]) > 1e-8 and abs(item[1][1]) > 1e-8))
        for point, (x, y, _z) in self.explicit_points:
            for method, coordinate in (("AddHorizontalDimension2", x), ("AddVerticalDimension2", y)):
                self.model.ClearSelection2(True)
                if abs(coordinate) < 1e-8:
                    selected = reference.Select4(False, blank)
                else:
                    selected = any(self.model.Extension.SelectByID2(
                        name, "EXTSKETCHPOINT", 0, 0, 0, False, 0, blank, 0,
                    ) for name in origin_names)
                require(selected and point.Select4(True, blank), "Cannot select point for coordinate dimension")
                created = com(self.model, method, x + mm(2), y + mm(2), 0)
                require(created is not None, "Failed to add coordinate dimension")
        self.model.ClearSelection2(True)


@contextmanager
def section(model, axis, dense=False):
    coord, plane = AXES[axis]
    with sketch(model, plane) as profile:
        shape = Section(model, coord)
        if dense:
            shape.manager.AddToDB = True
        try:
            yield profile, shape
        finally:
            if dense:
                shape.manager.AddToDB = False
        shape.close_joints()
        if shape.explicit_points:
            shape.dimension_points()
            state = inspect_sketch(com(shape.manager, "ActiveSketch"))
            require(state["status"] == "pass", str(state))
        else:
            fully_define_sketch(model)


def extrude(model, name, axis, start, end, draw, *, cut=False, dense=False, draft=0.0):
    with section(model, axis, dense=dense) as (profile, shape):
        draw(shape)
    _ensure_sketch_selected(model, profile)
    direction = ((end - start) * shape.normal > 0) if cut else ((end - start) * shape.normal < 0)
    start_mode = 0 if start == 0 else 3
    distance = mm(abs(end - start))
    offset = mm(abs(start))
    flip_offset = start * shape.normal < 0
    params = [True, False, direction, 0, 0, distance, 0.0, bool(draft), False, False, False,
              draft, 0.0, False, False, False, False]
    if cut:
        feature = model.FeatureManager.FeatureCut4(
            *params, False, True, True, False, False, False, start_mode, offset, flip_offset, False,
        )
    else:
        feature = model.FeatureManager.FeatureExtrusion3(
            *params, True, False, True, start_mode, offset, flip_offset,
        )
    require(feature is not None, f"Failed to create {name}")
    feature.Name = name
    model.ClearSelection2(True)
    print(f"  {name}", flush=True)
    return feature


def turn(model, name, points):
    with section(model, "Z") as (profile, shape):
        shape.polygon(points)
        axis = shape.manager.CreateCenterLine(*shape.xy((0, 0)), *shape.xy((75, 0)))
        require(axis is not None, "Cannot create lathe axis")
    _ensure_sketch_selected(model, profile)
    feature = revolve_boss(model, profile, tau)
    require(feature is not None, f"Cannot revolve {name}")
    feature.Name = name
    model.ClearSelection2(True)
    print(f"  {name}", flush=True)
    return feature


def circles(s, points, diameter):
    for point in points:
        s.circle(point, diameter)


def keys(s):
    for y in (-8.5, 8.5):
        s.rectangle((y - 1.5, -3), (y + 1.5, 3))


def ticks(section):
    for angle in (-90, -60, -30, 0, 30, 60, 90):
        length, width = {0: (3.4, 1), 30: (2, 0.7), 60: (3.4, 1), 90: (3, 0.8)}[abs(angle)]
        inner, outer = 14.72 - length * .74, 14.72
        u, v = cos(radians(angle)), sin(radians(angle))
        section.polygon([(r * u - t * v, r * v + t * u) for r, t in
                         [(inner, -width / 2), (outer, -width / 2),
                          (outer, width / 2), (inner, width / 2)]])


def shaft_head(model, values):
    bolt_r = values["D_M3_Thru"] / 2
    journal_r = values["D_Journal"] / 2
    turn(model, "Stepped journal and dial blank",
         [(32, bolt_r), (54, bolt_r), (54, journal_r - 0.8), (53.2, journal_r),
          (44, journal_r), (44, 15), (40, 15), (40, 12), (32, 12)])
    extrude(model, "Crescent lower relief R12", "X", 44, 40,
            lambda s: s.sector(12,16,96,264), cut=True, dense=True)
    extrude(model, "20 degree mechanical stop", "X", 44, 47.5,
            lambda s: s.sector(7.5, 10.5, 170, 190))
    nut_half_width = values["W_M3_Nut"] / 2
    extrude(model, "DIN 985 underside insertion channel", "Y", -13, 3.3,
            lambda s: s.rectangle((35.5, -nut_half_width), (40, nut_half_width)), cut=True)
    extrude(model, "Seven engraved dial graduations", "X", 44, 43.6, ticks, cut=True, dense=True)


def truss_windows(shape):
    for start in (9.2, 21.1):
        end = start + 8.7
        shape.polygon([(start + 1.3, -3), (end - 1, -3), (end, 3), (start, 3)], coordinate_dimensions=True)


def build_arm(model, p, *, stub=False):
    if stub:
        shaft_head(model, p)
        return
    extrude(model, "Root flange with clipped corners", "X", 0, 7, lambda s: s.polygon(
        [(-10, -11), (-8, -13), (8, -13), (10, -11),
         (10, 11), (8, 13), (-8, 13), (-10, 11)]))
    extrude(model, "Two root locating keys", "X", 0, -1.8, keys)
    extrude(model, "12 by 16 truss section", "X", 7, 32, lambda s: s.polygon(
        [(-8, -6), (-5, -6), (-5, -2), (5, -2), (5, -6), (8, -6),
         (8, 6), (5, 6), (5, 2), (-5, 2), (-5, 6), (-8, 6)]))
    extrude(model, "Converging spar facets", "Y", -9,9, lambda s: [
        s.polygon([(7.01,sign*6.02),(32,sign*4.15),(32,sign*7),(7.01,sign*7)],coordinate_dimensions=True)
        for sign in (1,-1)],cut=True,dense=True)
    extrude(model, "Two truss web windows", "Z", -6.1, 6.1, truss_windows, cut=True, dense=True)
    shaft_head(model, p)
    extrude(model, "Root access and flange through holes", "X", 0, 32, lambda s: (
        s.circle((0, 0), 5),
        circles(s, [(0, -10), (0, 10)], p["D_M3_Thru"]),
    ), cut=True)
    extrude(model, "Flange screw head seats", "X", 7, 4,
            lambda s: circles(s, [(0, -10), (0, 10)], p["D_M3_Head"]), cut=True)


def pod_nut_slot(s, width):
    x, r = 64, width / 2
    dz = width / (2 * (3 ** 0.5))
    s.polygon([(x - r, 14), (x - r, -dz), (x, -2 * dz),
               (x + r, -dz), (x + r, 14)], coordinate_dimensions=True)


def build_pod(model, p):
    x = 44 + p["Tol_Slide"]
    bore_r = (p["D_Journal"] + p["Tol_Slide"]) / 2
    pivot_r = p["D_M3_Pivot"] / 2
    turn(model, "Nacelle envelope and stepped bearing bore",
         [(x, bore_r), (54.5, bore_r), (54.5, 0), (69, 0), (69, 4.5),
          (74, 4.5), (74, 9.5), (71.5, 12), (x, 12)])
    extrude(model, "Axial M3 pivot bore", "X", 54.5, 69,
            lambda s: s.circle((0, 0), 2 * pivot_r), cut=True, dense=True)
    extrude(model, "200 degree positive-stop channel", "X", x, x + 4,
            lambda s: s.sector(7.25, 10.75, 80, 280), cut=True, dense=True)
    extrude(model, "Dial pointer", "X", x, 47.5,
            lambda s: s.polygon([(11.6, -1.15), (13.5, 0), (11.6, 1.15)]))
    extrude(model, "Horizontal motor mounting seat", "Y", 13, 9,
            lambda s: s.rectangle((52, -15), (75, 15)), cut=True)
    extrude(model, "Motor pilot collar", "Y", 9, 10.2, lambda s: s.circle((64, 0), 10))
    extrude(model, "Blind motor screw seat", "Y", 10.2, 3.9,
            lambda s: s.circle((64, 0), p["D_M3_Thru"]), cut=True)
    extrude(model, "Side-loading hex nut pocket", "Y", 6.9, 4.1,
            lambda s: pod_nut_slot(s, p["W_M3_Nut"]), cut=True, dense=True)
    extrude(model, "Four continuous stealth chines", "X", 51, 75, lambda s: [
        s.polygon([(a*2,b*13),(a*13,b*2),(a*13,b*13)],coordinate_dimensions=True)
        for a in (-1,1) for b in (-1,1)],cut=True,dense=True)
    extrude(model,"Paired interface lands","X",54,75,lambda s: [
        s.rectangle((-12.5,k*11.5),(10,k*14)) for k in (-1,1)],cut=True,dense=True)
    for sign in (-1, 1):
        tag = "left" if sign < 0 else "right"
        extrude(model, f"Two blind pilot holes {tag}", "Z", sign * 11.5, sign * 7.0,
                lambda s: circles(s, [(58, 0), (69, 0)], 2.8), cut=True)


def highlight_dial(model):
    floors = []
    for body in model.GetBodies2(0, False):
        for face in com(body, "GetFaces"):
            if not com(com(face, "GetSurface"), "IsPlane"):
                continue
            box = com(face, "GetBox")
            if max(abs(box[i] - mm(43.6)) for i in (0, 3)) < 1e-7:
                floors.append(face)
    require(len(floors) == 7, f"Expected seven dial floors, got {len(floors)}")
    for face in floors:
        face.MaterialPropertyValues = material_variant(material_values(ORANGE))
        require(verify_appearance(face, ORANGE)["ok"], "Dial contrast did not persist")


def register_globals(model):
    manager = com(model, "GetEquationMgr")
    manager.FilePath = str(PARAMETERS)
    manager.LinkToFile = True
    manager._FlagAsMethod("UpdateValuesFromExternalEquationFile")
    require(manager.UpdateValuesFromExternalEquationFile(), "Failed to import the master equation file")
    count = int(com(manager, "GetCount"))
    require(count >= len(parameter_values()), f"Only {count} master equations present")
    return count


def run(which, output):
    fixture = json.loads((ROOT / "cad" / "smoke_test" / "phase-0-results.json").read_text(encoding="utf-8"))
    require(fixture["status"] == "pass" and fixture["reopen_warnings"] == 0, "Phase 0 has not cleared")
    values = parameter_values()
    output.mkdir(parents=True, exist_ok=True)
    from build_display_rotor import build_motor, build_prop, build_spinner

    products = {
        "arm": ("VRQ_P05_Arm", build_arm, GRAPHITE),
        "motor": ("VRQ_P07_Motor_Dummy", build_motor, GRAPHITE),
        "spinner": ("VRQ_P09_Prop_Spinner", build_spinner, ORANGE),
        "prop": ("VRQ_P08A_Prop_CW", build_prop, GRAPHITE),
        "pod": ("VRQ_P06_TiltPod_Body", build_pod, GRAPHITE),
        "stub": ("VRQ_P05_Arm_Stub", lambda m, p: build_arm(m, p, stub=True), GRAPHITE),
    }
    with SolidWorksSession(version=2026, max_documents=30) as session:
        input_dimension_on_create = 10
        original = session.sw.GetUserPreferenceToggle(input_dimension_on_create)
        session.sw.SetUserPreferenceToggle(input_dimension_on_create, False)
        try:
            for key in which:
                name, operation, color = products[key]
                path = output / f"{name}.SLDPRT"
                require(not path.exists(), f"Output already exists: {path}")
                print(name, flush=True)
                model = session.new_part()
                operation(model, values)
                count = register_globals(model)
                require(model.ForceRebuild3(False), f"{name} did not rebuild")
                bodies = model.GetBodies2(0, False)
                require(len(bodies or ()) == 1, f"{name} contains {len(bodies or ())} solids")
                check = inspect_model_sketches(model)
                require(check["status"] == "pass", str(check))
                require(set_document_appearance(model, color), f"Failed to verify {name} appearance")
                if key=="pod":
                    for face in com(bodies[0],"GetFaces"):
                        b=com(face,"GetBox")
                        if b[4]>.0122 and b[3]<.048 and b[1]>.011:
                            face.MaterialPropertyValues=material_variant(material_values(ORANGE))
                if key in {"arm", "stub"}:
                    highlight_dial(model)
                model.ClearSelection2(True)
                model.ShowNamedView2("*Isometric", 7)
                model.ViewZoomtofit2()
                require(session.save(model, path), f"Cannot save {path}")
                report = {"equation_count": count, "sketches": check,
                          "box_mm": [v * 1000 for v in com(model, "GetPartBox", True)]}
                (output / f"{name}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
                session.close(model)
        finally:
            session.sw.SetUserPreferenceToggle(input_dimension_on_create, original)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("which", nargs="+", choices=("pod", "arm", "stub", "motor", "spinner", "prop"))
    parser.add_argument("--output", type=Path, default=ROOT / "cad" / "parts")
    args = parser.parse_args()
    run(args.which, args.output.resolve())

