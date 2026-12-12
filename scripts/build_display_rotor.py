"""Native motor, demonstration propeller and spinner for Phase 1."""

from math import atan, cos, radians, sin, sqrt, tau

from build_joint_parts import (
    Section, circles, extrude, com, mm, require,
)
from sw_assembly import iter_feature_tree
from sw_connect import create_empty_dispatch_variant
from sw_part import sketch
from sw_pattern import circular_pattern
from sw_sketch_quality import fully_define_sketch


def motor_circle(diameter):
    return lambda shape: shape.circle((64, 0), diameter)


def axis_from_cylinder(model, radius):
    candidates = []
    for body in model.GetBodies2(0, False):
        for face in com(body, "GetFaces"):
            surface = com(face, "GetSurface")
            if com(surface, "IsCylinder"):
                x, _y, z, _a, y_dir, _c, r = com(surface, "CylinderParams")
                if abs(r - mm(radius)) < 1e-7 and abs(x - mm(64)) < 1e-7 and abs(z) < 1e-7 and abs(y_dir) > 0.999:
                    candidates.append(face)
    require(candidates, f"Cannot find axis from radius {radius}")
    face = max(candidates, key=lambda f: com(f, "GetArea"))
    model.ClearSelection2(True)
    require(face.Select4(False, create_empty_dispatch_variant()), "Cannot select cylindrical axis reference")
    require(model.InsertAxis2(True), "Failed to insert cylindrical reference axis")
    axis = next(f for f, _ in iter_feature_tree(model, False) if com(f, "GetTypeName2") == "RefAxis")
    axis.Name = "Rotor drive axis"
    model.ClearSelection2(True)
    return axis.Name


def build_motor(model, values):
    drill = values["D_M3_Thru"]
    spindle = (5 - values["Tol_Slide"]) / 2
    pilot = 10 + values["Tol_Fit"]
    extrude(model, "Cooling can diameter 24", "Y", 9, 16.5, motor_circle(24))
    extrude(model, "45 degree cooling-can shoulder", "Y", 16.5, 18, motor_circle(24), draft=radians(45))
    extrude(model, "Outer drive shoulder diameter 13", "Y", 18, 20, motor_circle(13))
    extrude(model, "Spindle with free-running diameter", "Y", 20, 23.8, motor_circle(2 * spindle))
    extrude(model, "Pilot recess", "Y", 9, 10.5, motor_circle(pilot), cut=True)
    extrude(model, "M3 through bore", "Y", 23.8, 9, motor_circle(drill), cut=True)
    axis = axis_from_cylinder(model, spindle)
    vent = extrude(model, "Single cooling vent", "Y", 18, 9.8,
                   lambda s: s.rectangle((64 - 0.8, 11.2), (64 + 0.8, 13)), cut=True)
    circular_pattern(model, vent.Name, axis, tau, 12).Name = "Twelve cooling vents"
    extrude(model, "Six top recesses", "Y", 18, 17.2, lambda s: circles(
        s, [(64 + 8.6 * cos(tau * n / 6), 8.6 * sin(tau * n / 6)) for n in range(6)], 1.4,
    ), cut=True)


def build_spinner(model, _values):
    extrude(model, "Spinner base", "Y", 23.6, 25.05, motor_circle(12))
    extrude(model, "Snap insert to propeller hub", "Y", 23.6, 22.9, motor_circle(9.7))
    extrude(model, "Spinner shell shoulder", "Y", 25.05, 27.6,
            motor_circle(12), draft=atan((6 - 4.6) / 2.55))
    extrude(model, "Tapered spinner nose", "Y", 27.6, 29.8,
            motor_circle(9.2), draft=atan((4.6 - 1.3) / 2.2))
    extrude(model, "Free-running spindle clearance", "Y", 22.9, 24.4, motor_circle(5.35), cut=True)
    extrude(model, "Free-running cap screw clearance", "Y", 23.6, 27.6, motor_circle(5.9), cut=True)
    extrude(model, "Washer relief", "Y", 23.6, 24.5, motor_circle(7.4), cut=True)
    axis = axis_from_cylinder(model, 6)
    groove = extrude(model, "Single grip recess", "Y", 25.05, 24.05,
                     lambda s: s.rectangle((63.5, 5.6), (64.5, 6.4)), cut=True)
    circular_pattern(model, groove.Name, axis, tau, 6).Name = "Six grip recesses"


def blade_plane(model, z):
    model.ClearSelection2(True)
    blank = create_empty_dispatch_variant()
    selected = any(model.Extension.SelectByID2(name, "PLANE", 0, 0, 0, False, 0, blank, 0)
                   for name in ("Front Plane", "前视基准面"))
    require(selected, "Cannot select Front Plane")
    created = model.FeatureManager.InsertRefPlane(8, mm(z), 0, 0, 0, 0)
    require(created is not None, f"Cannot create blade section at {z} mm")
    feature = com(model.Extension, "GetLastFeatureAdded")
    feature.Name = f"Blade station Z {z:.2f}"
    model.ClearSelection2(True)
    return feature.Name


def foil(model, z, center_x, chord, thickness, pitch, height):
    name = blade_plane(model, z)
    with sketch(model, name) as profile:
        coordinates = Section(model, 2)
        angle = radians(pitch)
        center = (center_x, height)
        major = (center_x + chord / 2 * cos(angle), height + chord / 2 * sin(angle))
        minor = (center_x - thickness / 2 * sin(angle), height + thickness / 2 * cos(angle))
        ellipse = coordinates.manager.CreateEllipse(
            *coordinates.xy(center), *coordinates.xy(major), *coordinates.xy(minor),
        )
        require(ellipse is not None, f"Cannot create wing section {z} mm")
        fully_define_sketch(model)
    features = [feature for feature, _ in iter_feature_tree(model, False)
                if com(feature, "GetTypeName2") == "ProfileFeature"]
    require(features, "Missing native blade sketch")
    feature = features[-1]
    feature.Name = f"Blade foil at Z {z:.2f}"
    return feature


def build_prop(model, values, handedness=1):
    height = values["H_Prop_Mid"]
    scale = values["D_Prop"] / 100
    extrude(model, "Rotor hub diameter 13", "Y", height - 1.7, height + 1.7,
            lambda s: s.circle((64, 0), 13))
    extrude(model, "Centre bore diameter 5.05", "Y", height + 1.7, height - 1.7,
            lambda s: s.circle((64, 0), 5.05), cut=True)
    extrude(model, "Shallow spinner seat", "Y", height + 1.7, height + 0.9,
            lambda s: s.circle((64, 0), 9.65), cut=True)
    axis = axis_from_cylinder(model, 2.525)
    tip = 49.5 * scale
    tangential = sqrt((50 * scale)**2 - tip**2) - 3.75 * cos(radians(12))
    sections = [
        foil(model, 6.2, 64, 10.5, 2.6, 20 * handedness, height),
        foil(model, 28 * scale, 64 - 2.5 * handedness, 13.5, 1.8, 16 * handedness, height),
        foil(model, tip, 64 - tangential * handedness, 7.5, 1.2, 12 * handedness, height),
    ]
    model.ClearSelection2(True)
    for index, profile in enumerate(sections):
        require(profile.Select2(index > 0, 1), "Failed to select loft section")
    fm = model.FeatureManager
    fm._FlagAsMethod("InsertProtrusionBlend2")
    fm.InsertProtrusionBlend2(False, True, False, 1.0, 0, 0, 1.0, 1.0, True, True,
                              False, 0.0, 0.0, 0, True, True, True, 0)
    loft = com(model.Extension, "GetLastFeatureAdded")
    require(com(loft, "GetTypeName2") in {"Blend", "BlendBoss", "BoundaryBoss"}, "Native foil loft was not created")
    loft.Name = "Three-station blade loft"
    circular_pattern(model, loft.Name, axis, tau, 3).Name = "Three equally spaced blades"
    extrude(model, "Blade root running-clearance relief", "Y", 19.0, 20.05,
            lambda s: s.circle((64, 0), 13.1), cut=True)

