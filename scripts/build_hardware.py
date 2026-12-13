"""Independent M3 hardware using the baseline ISO/DIN envelope dimensions."""

import argparse
import json
from math import cos, radians, sin, sqrt

from build_joint_parts import ROOT, extrude as make_feature, com, require
from sw_appearance import set_document_appearance
from sw_session import SolidWorksSession


OUTPUT = ROOT / "cad" / "hardware"


def extrude(*args, **kwargs):
    return make_feature(*args, dense=True, **kwargs)


def hexagon(across_flats):
    distance = across_flats / sqrt(3)
    return [(distance * cos(radians(30 + 60 * index)),
             distance * sin(radians(30 + 60 * index))) for index in range(6)]


def screw(model, length):
    extrude(model, "M3 fastener nominal shank", "Y", 0, -length, lambda s: s.circle((0, 0), 3))
    extrude(model, "ISO 4762 socket head", "Y", 0, 3, lambda s: s.circle((0, 0), 5.5))
    extrude(model, "2.5 mm hex socket", "Y", 3, 1.7,
            lambda s: s.polygon(hexagon(2.5)), cut=True)


def tapped(m):
    # Root diameter in the engaged length, full envelope across the yoke.
    screw(m,4)
    extrude(m,"Tapped M3 engagement core","Y",-4,-8,lambda s:s.circle((0,0),2.75))

def nut(model, lock=False):
    metal_height = 3 if lock else 2.4
    extrude(model, "Hexagon AF 5.5", "Y", 0, metal_height, lambda s: s.polygon(hexagon(5.5)))
    if lock:
        extrude(model, "DIN 985 insert collar", "Y", metal_height, 4, lambda s: s.circle((0, 0), 5.5))
    height = 4 if lock else 2.4
    extrude(model, "M3 nominal thread envelope", "Y", height, 0, lambda s: s.circle((0, 0), 3), cut=True)


def washer(model):
    def annulus(s):
        s.circle((0, 0), 7)
        s.circle((0, 0), 3.2)
    extrude(model, "ISO 7089 flat washer", "Y", 0, 0.5, annulus)


HARDWARE = {
    "M3x8": ("HW_ISO4762_M3x8",lambda m: tapped(m)),
    **{f"M3x{length}": (f"HW_ISO4762_M3x{length}", lambda model, length=length: screw(model, length))
       for length in (10, 12, 20, 30, 35)},
    "nut": ("HW_ISO4032_M3_Nut", nut),
    "locknut": ("HW_DIN985_M3_Locknut", lambda model: nut(model, lock=True)),
    "washer": ("HW_ISO7089_M3_Washer", washer),
}


def build(keys):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with SolidWorksSession(version=2026, max_documents=30) as session:
        for key in keys:
            name, builder = HARDWARE[key]
            path = OUTPUT / f"{name}.SLDPRT"
            require(not path.exists(), str(path))
            model = session.new_part()
            builder(model)
            require(model.ForceRebuild3(False), f"Rebuild failed for {name}")
            require(len(model.GetBodies2(0, False) or ()) == 1, f"{name} requires one solid")
            require(model.Extension.ToolboxPartType == 0, f"Reusable Toolbox link on {name}")
            require(set_document_appearance(model, (163, 172, 180)), f"Appearance failed on {name}")
            model.ClearSelection2(True)
            model.ShowNamedView2("*Isometric", 7)
            model.ViewZoomtofit2()
            require(session.save(model, path), f"Cannot save {name}")
            summary = {"name": name, "bounds_mm": [v * 1000 for v in com(model, "GetPartBox", True)],
                       "source": "Independent ISO/DIN envelope as specified in baseline-spec.md",
                       "toolbox_part_type": model.Extension.ToolboxPartType,
                       "thread_representation": "Nominal envelope" if key != "washer" else None}
            print(json.dumps(summary), flush=True)
            session.close(model)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=HARDWARE)
    build(parser.parse_args().parts)

