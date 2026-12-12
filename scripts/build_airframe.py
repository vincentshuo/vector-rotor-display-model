"""Build the remaining native baseline parts after the tilt-unit gate."""

import argparse
from contextlib import contextmanager
from math import cos, radians, sin, sqrt, tau
from pathlib import Path

from build_hardware import hexagon
from build_joint_parts import (
    GRAPHITE, ORANGE, ROOT, Section, circles, com, extrude, mm,
    parameter_values, register_globals, require,
)
from build_display_rotor import build_prop
from sw_appearance import set_document_appearance
from sw_connect import create_empty_dispatch_variant
from sw_part import _ensure_sketch_selected, end_sketch
from sw_session import SolidWorksSession
from sw_sketch_quality import fully_define_sketch, inspect_model_sketches, inspect_sketch
from verify_joint import JOINT
import json


PARTS = ROOT / "cad" / "parts"
SHELL_BOLT_CENTRES = [(31.5, 0), (0, 31.5), (-31.5, 0), (0, -31.5)]
BASE_BOLT_CENTRES = [(x, z) for x in (-18, 18) for z in (-18, 18)]
BASE_NUT_SEAT_Y = -14.5
CAP_BOLT_CENTRES = [(-10.5, 0), (10.5, 0)]
LOCATOR_CENTRES = [(32.5 * sin(radians(a)), 32.5 * cos(radians(a))) for a in (22.5, 202.5)]


def octagon(flat):
    a = flat / 2
    b = a * (sqrt(2) - 1)
    return [(a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a), (b, -a), (a, -b)]


def hex_pockets(shape, locations, width):
    for x, z in locations:
        shape.polygon([(x + u, z + v) for u, v in hexagon(width)], coordinate_dimensions=True)


def body_lower(model, p):
    flat = p["W_Body_Flat"]
    extrude(model, "Lower shell base plate", "Y", -14.5, -12, lambda s: s.polygon(octagon(flat)))
    extrude(model, "45 degree lower perimeter bevel", "Y", -14.5, -17,
            lambda s: s.polygon(octagon(flat)), draft=radians(45), dense=True)
    extrude(model, "Pair of locating pins", "Y", -12, -10.5, lambda s: circles(s, LOCATOR_CENTRES, 4))
    extrude(model, "Eight M3 through holes", "Y", -17, -12,
            lambda s: circles(s, SHELL_BOLT_CENTRES + BASE_BOLT_CENTRES, p["D_M3_Thru"]), cut=True)
    extrude(model, "Shell nut capture pockets", "Y", -17, -13.5,
            lambda s: hex_pockets(s, SHELL_BOLT_CENTRES, p["W_M3_Nut"]), cut=True, dense=True)
    extrude(model, "36 mm base nut pockets", "Y", -12, BASE_NUT_SEAT_Y,
            lambda s: hex_pockets(s, BASE_BOLT_CENTRES, p["W_M3_Nut"]), cut=True, dense=True)
    extrude(model, "Decorative underside recess", "Y", -17, -16,
            lambda s: s.circle((0, 0), 22), cut=True)


def ribs(shape):
    for angle in (45, 135, 225, 315):
        a = radians(angle)
        shape.polygon([(r * sin(a) + t * cos(a), r * cos(a) - t * sin(a)) for r, t in
                       ((18, -2), (28.5, -2), (28.5, 2), (18, 2))], coordinate_dimensions=True)


def body_upper(model, p):
    flat = p["W_Body_Flat"]
    extrude(model, "Upper shell base plate", "Y", 12, 14, lambda s: s.polygon(octagon(flat)))
    extrude(model, "45 degree upper perimeter bevel", "Y", 14, 17,
            lambda s: s.polygon(octagon(flat)), draft=radians(45), dense=True)
    extrude(model, "Pair of locating pins", "Y", 12, 10.5, lambda s: circles(s, LOCATOR_CENTRES, 4))
    extrude(model, "Centre opening and six M3 through holes", "Y", 17, 12, lambda s: (
        s.circle((0, 0), 12),
        circles(s, CAP_BOLT_CENTRES + SHELL_BOLT_CENTRES, p["D_M3_Thru"]),
    ), cut=True)
    extrude(model, "30 mm cover seat", "Y", 17, 15, lambda s: s.circle((0, 0), 30), cut=True)
    extrude(model, "Four shell screw head seats", "Y", 17, 13.7,
            lambda s: circles(s, SHELL_BOLT_CENTRES, p["D_M3_Head"]), cut=True)
    extrude(model, "Four radial shell ribs", "Y", 17, 18.2, ribs, dense=True)


def engrave_cap(shape):
    a, b = shape.xy((-12, 6.0)), shape.xy((12, 6.0))
    baseline = shape.manager.CreateCenterLine(*a, *b)
    require(baseline is not None, "Cannot create lettering baseline")
    fully_define_sketch(shape.model)
    select_data = com(shape.model.SelectionManager, "CreateSelectData")
    select_data.Mark = 1
    require(baseline.Select4(False, select_data), "Cannot select lettering baseline")
    letters = shape.model.InsertSketchText(*a, "VR-QUAD B1", 1, 0, 0, 100, 100)
    require(letters is not None, "Cannot create native engraving text")
    style = com(letters, "GetTextFormat")
    style.TypeFaceName = "Arial"
    style.CharHeight = mm(4)
    style.Bold = True
    require(letters.SetTextFormat(False, style), "Cannot set the engraving font")


def top_cap(model, p):
    diameter = 30 - p["Tol_Fit"]
    extrude(model, "Decorative centre plate", "Y", 15, 18.5, lambda s: s.circle((0, 0), diameter))
    extrude(model, "45 degree cap bevel", "Y", 18.5, 20, lambda s: s.circle((0, 0), diameter), draft=radians(45), dense=True)
    extrude(model, "Centre-hole locating plug", "Y", 15, 12, lambda s: s.circle((0, 0), 12 - p["Tol_Fit"]))
    extrude(model, "Pair of M3 mounting holes", "Y", 20, 15,
            lambda s: circles(s, CAP_BOLT_CENTRES, p["D_M3_Thru"]), cut=True)
    extrude(model, "Recessed cap screw heads", "Y", 20, 17,
            lambda s: circles(s, CAP_BOLT_CENTRES, p["D_M3_Head"]), cut=True)
    extrude(model, "VR-QUAD B1 engraving", "Y", 20, 19.6, engrave_cap, cut=True)


def skid(model, p):
    outline = [(-20, -23), (-20, 23), (-59, 41.2), (-59, 52), (-57.4, 58),
               (-63.4, 58), (-65, 52), (-65, -52), (-63.4, -58), (-57.4, -58),
               (-59, -52), (-59, -41.2)]
    inside = [(-28, -19), (-28, 19), (-57, 32.52), (-59, 31),
              (-59, -31), (-57, -32.52)]
    extrude(model, "High-clearance ski outline", "X", 39, 45, lambda s: s.polygon(outline, coordinate_dimensions=True), dense=True)
    extrude(model, "Lightening window", "X", 45, 39, lambda s: s.polygon(inside, coordinate_dimensions=True), cut=True, dense=True)
    extrude(model, "Two horizontal M3 mounting holes", "X", 45, 39,
            lambda s: circles(s, [(-24, -16), (-24, 16)], p["D_M3_Thru"]), cut=True)
    extrude(model, "Recessed side-leg screw heads", "X", 45, 41.7,
            lambda s: circles(s, [(-24, -16), (-24, 16)], p["D_M3_Head"]), cut=True)


def bridge(model, p):
    profile = [(-39, -16), (-33, -22), (33, -22), (39, -16), (39, 16),
               (33, 22), (-33, 22), (-39, 16)]
    extrude(model, "Chamfered bridge plate 78 by 44", "Y", -17, -22, lambda s: s.polygon(profile))
    extrude(model, "Pair of downward legs", "Y", -22, -29, lambda s: (
        s.rectangle((-39, -20), (-35, 20)), s.rectangle((35, -20), (39, 20)),
    ))
    extrude(model, "Four holes on a 36 mm square", "Y", -22, -17,
            lambda s: circles(s, BASE_BOLT_CENTRES, p["D_M3_Thru"]), cut=True)
    extrude(model, "Four bridge screw head seats", "Y", -22, -19,
            lambda s: circles(s, BASE_BOLT_CENTRES, p["D_M3_Head"]), cut=True)
    extrude(model, "Two aligned pairs of side screw holes", "X", -39, 39,
            lambda s: circles(s, [(-24, -16), (-24, 16)], p["D_M3_Thru"]), cut=True)
    for sign in (-1, 1):
        extrude(model, f"Side nut pockets {sign:+}", "X", sign * 33.5, sign * 36,
                lambda s: hex_pockets(s, [(-24, -16), (-24, 16)], p["W_M3_Nut"]),
                cut=True, dense=True)


def cylindrical_axis(model):
    for body in model.GetBodies2(0, False):
        for face in com(body, "GetFaces"):
            surface = com(face, "GetSurface")
            if not com(surface, "IsCylinder"):
                continue
            if abs(com(surface, "CylinderParams")[6] - mm(28)) < 1e-7:
                model.ClearSelection2(True)
                require(face.Select4(False, create_empty_dispatch_variant()), "Cannot select centre bore")
                require(model.InsertAxis2(True), "Cannot generate enclosure centre axis")
                feature = com(model.Extension, "GetLastFeatureAdded")
                require(com(feature, "GetTypeName2") == "RefAxis", "Cannot verify enclosure axis")
                feature.Name = "Enclosure vertical centre axis"
                return feature
    raise RuntimeError("Cannot find actual 56 mm bore to define array axis")


def pick_exterior_face(model, direction, offset):
    radial = tuple(map(float, direction))
    hits = []
    for body in model.GetBodies2(0, False):
        for face in com(body, "GetFaces"):
            surface = com(face, "GetSurface")
            if not com(surface, "IsPlane"):
                continue
            normal = list(com(face, "Normal"))
            if sum(a * b for a, b in zip(normal, radial)) < 0.99999:
                continue
            box = list(com(face, "GetBox"))
            midpoint = [(box[i] + box[i+3]) / 2 for i in range(3)]
            if abs(sum(a * b for a, b in zip(midpoint, radial)) - mm(offset)) < 1e-6:
                hits.append(face)
    require(hits, f"Cannot find outer face at r={offset} along {direction}")
    return max(hits, key=lambda f: com(f, "GetArea"))


def radial_cut(model, name, angle, face_radius, start_radius, end_radius, draw, *, dense=False):
    u = (sin(radians(angle)), 0.0, cos(radians(angle)))
    face = pick_exterior_face(model, u, face_radius)
    model.ClearSelection2(True)
    require(face.Select4(False, create_empty_dispatch_variant()), f"Cannot start sketch: {name}")
    mgr = model.SketchManager
    mgr.InsertSketch(True)
    shape = Section(model, 0)

    def project(y_t):
        y, t = map(mm, y_t)
        p = (mm(face_radius) * u[0] + t * u[2],
             y, mm(face_radius) * u[2] - t * u[0])
        matrix = shape.transform
        return (*(sum(p[i] * matrix[i*3+j] for i in range(3)) + matrix[9+j] for j in (0,1)), 0.0)

    shape.xy = project
    normal_sign = sum(u[i] * shape.transform[i * 3 + 2] for i in range(3))
    try:
        mgr.AddToDB = dense
        draw(shape)
        mgr.AddToDB = False
        shape.close_joints()
        if shape.explicit_points:
            shape.dimension_points()
            result = inspect_sketch(com(mgr, "ActiveSketch"))
            require(result["status"] == "pass", str(result))
        else:
            fully_define_sketch(model)
    finally:
        mgr.AddToDB = False
        profile = end_sketch(model)
    _ensure_sketch_selected(model, profile)
    offset = start_radius - face_radius
    cut = model.FeatureManager.FeatureCut4(
        True, False, (end_radius - start_radius) * normal_sign > 0,
        0, 0, mm(abs(end_radius - start_radius)), 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, False, True, True, False,
        False, False, 3 if offset else 0, mm(abs(offset)), offset * normal_sign < 0, False,
    )
    require(cut is not None, f"Cannot create {name}")
    cut.Name = name
    model.ClearSelection2(True)
    print(f"  {name}", flush=True)
    return cut


def array_mounts(model, features, axis):
    model.ClearSelection2(True)
    for index, feature in enumerate(features):
        require(feature.Select2(index > 0, 4), "Cannot select arm mount feature for array")
    require(axis.Select2(True, 1), "Cannot select centre axis for arm mount array")
    result = model.FeatureManager.FeatureCircularPattern4(4, tau, False, "", False, True, False)
    require(result is not None, "Four arm mount array failed")
    result.Name = "Four radial arm mount interfaces"
    model.ClearSelection2(True)


def body_core(model, p):
    radius = p["W_Body_Flat"] / 2
    extrude(model, "24 mm octagonal central frame", "Y", -12, 12,
            lambda s: s.polygon(octagon(p["W_Body_Flat"])))
    extrude(model, "56 mm cavity and shell bolt bores", "Y", 12, -12, lambda s: (
        s.circle((0, 0), 56), circles(s, SHELL_BOLT_CENTRES, p["D_M3_Thru"]),
    ), cut=True)
    for sign in (-1, 1):
        extrude(model, f"Blind locating sockets {sign:+}", "Y", sign*12, sign*10.2,
                lambda s: circles(s, LOCATOR_CENTRES, 4.15), cut=True)
    axis = cylindrical_axis(model)
    lateral = [(0, -10), (0, 10)]
    through = radial_cut(model, "Flange and 10 mm service passage", 45, radius, radius, 24, lambda s: (
        s.circle((0,0),10), circles(s, lateral, p["D_M3_Thru"]),
    ))
    keys = radial_cut(model, "Two flange key pockets", 45, radius, radius, radius-2, lambda s: (
        s.rectangle((8.5-1.575,-3.075),(8.5+1.575,3.075)),
        s.rectangle((-8.5-1.575,-3.075),(-8.5+1.575,3.075)),
    ))
    nuts = radial_cut(model, "Two inner flange nut seats", 45, radius, 31, 24,
                      lambda s: hex_pockets(s, lateral, p["W_M3_Nut"]), dense=True)
    array_mounts(model, (through, keys, nuts), axis)
    radial_cut(model, "Dual forward sensor windows", 0, radius, radius, radius-1.5, lambda s: (
        s.rectangle((-2,-9),(2,-3)), s.rectangle((-2,3),(2,9)),
    ))
    for angle in (90, 180, 270):
        radial_cut(model, f"Twin cooling slots at {angle}", angle, radius, radius, radius-1.5, lambda s: (
            s.polygon([(-4,-10),(-4,-7),(4,-3),(4,-6)], coordinate_dimensions=True),
            s.polygon([(-4,3),(-4,6),(4,10),(4,7)], coordinate_dimensions=True),
        ), dense=True)


PRODUCTS = {
    "lower": ("VRQ_P02_Body_Lower", body_lower, GRAPHITE),
    "upper": ("VRQ_P03_Body_Upper", body_upper, GRAPHITE),
    "cap": ("VRQ_P04_Top_CenterCap", top_cap, ORANGE),
    "skid": ("VRQ_P10_LandingSkid", skid, GRAPHITE),
    "bridge": ("VRQ_P11_Skid_Bridge", bridge, GRAPHITE),
    "core": ("VRQ_P01_Body_CoreFrame", body_core, GRAPHITE),
    "ccw": ("VRQ_P08B_Prop_CCW", lambda m, p: build_prop(m,p,handedness=-1), GRAPHITE),
}


def build(keys):
    stack = json.loads((JOINT / "joint-stack-results.json").read_text(encoding="utf-8"))
    require(stack["native_bolt_clearance_mm"] >= 2.5 and stack["interference"]["interference_count"] == 1,
            "Phase 1 native stack gate has not passed")
    p = parameter_values()
    with SolidWorksSession(version=2026, max_documents=30) as session:
        previous = session.sw.GetUserPreferenceToggle(10)
        session.sw.SetUserPreferenceToggle(10, False)
        try:
            for key in keys:
                name, builder, color = PRODUCTS[key]
                print(name, flush=True)
                output = PARTS / f"{name}.SLDPRT"
                require(not output.exists(), f"File already exists: {output}")
                model = session.new_part()
                builder(model, p)
                register_globals(model)
                require(model.ForceRebuild3(False), f"Rebuild failed for {name}")
                require(len(model.GetBodies2(0, False) or ()) == 1, f"{name} is not a single solid")
                quality = inspect_model_sketches(model)
                require(quality["status"] == "pass", str(quality))
                require(set_document_appearance(model, color), f"Appearance failed for {name}")
                model.ClearSelection2(True)
                model.ShowNamedView2("*Isometric", 7)
                model.ViewZoomtofit2()
                require(session.save(model, output), f"Cannot save {name}")
                (PARTS / f"{name}.json").write_text(json.dumps(quality, ensure_ascii=False, indent=2),
                                                    encoding="utf-8")
                session.close(model)
        finally:
            session.sw.SetUserPreferenceToggle(10, previous)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PRODUCTS)
    build(parser.parse_args().parts)

