# VR-QUAD B1 · Vector-Rotor Drone Display Model

<p align="center">
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <em>A modular, FDM-printable, fully parametric SOLIDWORKS 2026 tilt-quadcopter display baseline engineered for physical articulation, visual precision, and paper-driven mechanical upgrades.</em>
</p>

---

## Overview

**VR-QUAD B1** is the baseline mechanical platform for the **3D Modeling & Industrial Design (`C02200`)** capstone project. While keeping the central fuselage completely stationary, all four rotor pods articulate smoothly through physical revolute joints across **−90° to +90°**—exceeding the **±60°** course threshold—with independent hand-spinnable propellers that clearly separate **propeller spin** from **thrust-vector tilting**.

Designed from first principles as a non-flying desktop display model (built to museum-grade visual and assembly standards), **VR-QUAD B1** eliminates unnecessary flight electronics and fragile press-fit bearings in favor of low-cost, single-tool M3 hardware, single-extruder two-tone part separation, and four standardized mechanical interfaces reserved for Stage-2 robotics paper innovations.

---

## Key Engineering Highlights

| Specification | Design Value | Engineering Rationale |
| --- | --- | --- |
| **Topology** | Symmetrical X-frame Modular Tilt-Quad | Radial arm-axis tilting (OMAV architecture); 4× identical non-mirrored arms & pods maximize craftsmanship reuse. |
| **Envelope & Scale** | `200 mm` diagonal wheelbase · `300 mm` tip-to-tip · `Ø100 mm` 4" 3-blade props | Compact desktop footprint; every single printed part fits within `≤ 145 mm` (compatible with 180×180 mm+ FDM beds). |
| **Articulation & Stops** | **−90° to +90°** physical hard stops + `0.4 mm` engraved angle dial | Enclosed `20°` stop lug / `200°` arcuate slot matches SOLIDWORKS `LimitAngle` mates; clear `−60° / 0° / +60°` readouts. |
| **Damping Pivot** | Bearingless `Ø12.0 mm` printed journal + `M3×35` bolt & DIN 985 nylon locknut | Solves static pod droop without springs or bearings; adjustable hold torque with a single `2.5 mm` hex key; hardware cost `< 15 RMB`. |
| **Independent Spin** | `Ø4.75 × 3.8 mm` motor collar + `3.4 mm` prop hub + `Ø7.0 mm` capture washer | Zero-bind free-spinning propellers; hub bore (`Ø5.05 mm`) natively accepts off-the-shelf 4" FPV propellers. |
| **Verified Clearances** | `≥ 26.1 mm` prop-to-prop · `11.7 mm` prop-to-body · `+15.0 mm` desk clearance at ±90° | Mathematically swept across all `[-90°, +90°]` tilt angles and `360°` blade phases with zero unintended interference. |
| **Assembly Tree** | **95 components** (12 unique custom `.SLDPRT` / 27 printed parts + 68 M3 fasteners) | All subassemblies are rigid; all 8 moving DOFs (`4× tilt + 4× spin`) live cleanly at the top-level assembly. |
| **Aesthetic Split** | Exposed mechanical precision · single-extruder two-tone parts | Matte Black / Dark Grey fixed airframe vs. Vibrant Orange / Silver moving pods, pointer fins, and central badge cap. |

### Reserved Interfaces for Stage-2 Paper Innovations

1. **Central Cavity & Knob Port (`Interface #1`)**: Unobstructed `Ø56.0 × 24.0 mm` internal fuselage cavity, `Ø12.0 mm` top deck bore (capped by removable `VR-QUAD B1` badge), and `Ø10.0 mm` radial arm root pass-throughs—ready for central bevel-gear or linkage synchronized tilting.
2. **Detachable Arm Flanges (`Interface #2`)**: Twin-M3 bolted flanges with dual anti-rotation locating keys on all four `45°` fuselage flats—ready for morphing or foldable arms.
3. **Pod Lateral Mounting Bosses (`Interface #3`)**: Symmetrical `2×M3` mounting pads on both sides of every tilt pod—ready for tilting ring ducts, thrust-vectoring vanes, or a 2nd gimbal axis.
4. **Underbody Quick-Release Pattern (`Interface #4`)**: Standardized `36.0 × 36.0 mm` `4×M3` floor array—swaps seamlessly between the high-clearance landing skids, an angled museum plaque stand, or wheeled amphibious chassis.

---

## Repository Structure

```text
vector-rotor-display-model/
├── docs/
│   ├── project-brief.md                  # Consolidated course brief & grading criteria
│   ├── research/
│   │   └── open-source-survey.md         # Verified open-source mechanical survey (final)
│   ├── references/
│   │   └── 3栖倾转飞行器.docx            # Instructor reference configurations
│   ├── specs/
│   │   ├── baseline-spec.md              # Authoritative VR-QUAD B1 engineering specification
│   │   └── windows-handoff-prompt.md     # Turnkey handoff prompt for Windows SW 2026 agent
│   ├── bom-and-interfaces.md             # Verified BOM & tolerance log (generated in Phase 4)
│   └── verification-report.md            # Phase 0–4 B-Rep, interference & reopen report
├── cad/                                  # Equations, native SLDPRT/SLDASM, hardware & Pack and Go
├── manufacturing/                        # Single-joint test STLs & full print-oriented STL set
├── scripts/                              # SOLIDWORKS 2026 COM automation & audit scripts
└── evidence/                             # Real full-window SW screenshots & Motion Study clips
```

---

## Roadmap & Current Status

- [x] **Open-source mechanical survey & architecture alignment**: Completed multi-project CAD audit ([`docs/research/open-source-survey.md`](./docs/research/open-source-survey.md)) and 3-round Design Tree specification lock (`Q1–Q22`).
- [x] **Engineering specification & Windows handoff contract**: Finalized [`docs/specs/baseline-spec.md`](./docs/specs/baseline-spec.md) and [`docs/specs/windows-handoff-prompt.md`](./docs/specs/windows-handoff-prompt.md).
- [ ] **Phase 0 – Phase 4 SOLIDWORKS 2026 build (`GEEKBOOK`)**: `sw_assembly.py` `LimitAngle` smoke test → single-joint test STL → full 95-part native assembly → Pack and Go reopen check, Motion Study animation & full-window screenshots.
- [ ] **Physical FDM test-print & full assembly**: Validate single-joint friction fit (`Tol_Slide = 0.25 mm`), tune global equations if needed, print full two-tone aircraft, and verify physical `−60° / 0° / +60° / ±90°` articulation.
- [ ] **Stage-2 paper deep research & combinatorial innovation**: Plug literature-backed mechanisms into Interfaces `#1–#4` and prepare final PPT presentation.

---

## Quick Start (Windows SOLIDWORKS 2026 Implementation)

1. Read the complete dimensional, tolerance, and assembly specification in [`docs/specs/baseline-spec.md`](./docs/specs/baseline-spec.md).
2. Copy the prompt inside [`docs/specs/windows-handoff-prompt.md`](./docs/specs/windows-handoff-prompt.md) to launch the Windows-side `solidworks-automation` agent starting from the mandatory **Phase 0** smoke test.

---

## References & License Attribution

All 12 structural and exterior parts are authored natively in SOLIDWORKS 2026; no third-party meshes or unlicensed upstream CAD geometry are copied into the deliverables. Design principles and tolerance rules draw inspiration from:

- **MiniHawk VTOL** ([StephenCarlson/MiniHawk-VTOL](https://github.com/StephenCarlson/MiniHawk-VTOL), `CC BY-NC-SA 4.0`) — FDM hinge interference/clearance pairing rules.
- **OmniQuad** ([omniquad-research/omniquad](https://github.com/omniquad-research/omniquad), `BSD-3-Clause`) — Low-part-count modular OMAV tilting arm topology.
- **OmniRotor** ([newdexterity/OmniRotor](https://github.com/newdexterity/OmniRotor), study reference only — no license declared, zero upstream CAD reused) — Layered vector-rotor articulation concept.

Course brief and instructor references are archived in [`docs/project-brief.md`](./docs/project-brief.md) and [`docs/references/`](./docs/references/).
