# VR-QUAD · Vector rotor display

**v3** · [Assembly manual and interactive guide](v3/manual/) · [Download the manual bundle](v3/manual/output/VR-QUAD-v3-Manual.zip) · [Synchronized tilt mechanism](v3/) · [PLA detent](v3/pla20/) · [简体中文](README.zh-CN.md)

## v2 · Vector duct display

**English** · [简体中文](README.zh-CN.md) · [Verification](docs/verification-report.md) · [Parts and assembly](docs/bom-and-interfaces.md)

![Four tilting ducts on a cantilever stand](evidence/screenshots/01b_full_oblique.png)

An unpowered desktop model for the 3D Modeling and Industrial Design capstone. Four diagonal openings reveal the dark frame beneath the swept ceramic-white shell. A hollow cantilever supports the body while each duct tilts with its pod. Turning a propeller leaves the other seven axes free to hold their positions.

## Open the model

1. Extract the complete [SOLIDWORKS 2026 package](cad/VRQ_V2_Pack_and_Go.zip) into one directory. Open [VRQ_ASM_Full.SLDASM](cad/pack_and_go/VRQ_ASM_Full.SLDASM), press Ctrl+Q after relocation, and verify that the external equation file resolves inside that directory.
2. Drag a pod or propeller in the model tab. Expand and collapse `ExplodedView_Main` in ConfigurationManager. Calculate the `VRQ_V2_Tilt_Spin_Explode` study before playback.
3. See the [16-second film](evidence/animations/VRQ_V2_Futurist.mp4), the [+60°](evidence/screenshots/10_iso_pos60.png) and [−60°](evidence/screenshots/11_iso_neg60.png) views, the [cantilever profile](evidence/screenshots/13_monolith_side.png) and the [engraved cover](evidence/screenshots/12b_windows_oblique.png).

|Item|v2|
|---|---|
|Reference geometry|200 mm wheelbase, Ø100 mm propellers, 21.9 mm rotor midplane|
|Manual joints|Four ±90° tilt axes and four independent spin axes, Ø12 / Ø12.25 journals|
|Duct|Ø105 mm aperture, 9 mm height, 3.5–3.77 mm main wall|
|Stand|45° sweep, 36 × 36 mm tray pattern, desk plane at Y = −75 mm|
|Fabrication|[13 distinct meshes](manufacturing/VRQ_V2_full.zip), 30 printed pieces and 80 M3 hardware items|

Four intentional hub-to-spinner interference fits remain in the raw results. Test joint friction, clip fit and local supports on a first print. See the [SHA256 manifest](docs/SHA256SUMS.txt).

The [B1 fallback](https://github.com/vincentshuo/vector-rotor-display-model/tree/79260db33dd1c37fdc40dfa5041275f0b1cd8aa4) supplies the [15 shared equations](cad/equations.txt). The [original specification](docs/specs/baseline-spec.md) describes B1. Use this branch's verification report and bill of materials for v2.
