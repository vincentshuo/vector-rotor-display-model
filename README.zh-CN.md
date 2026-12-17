# VR-QUAD · 矢量旋翼展示模型

**v3** · [实物组装手册与联动演示](v3/manual/) · [下载完整手册](v3/manual/output/VR-QUAD-v3-Manual.zip) · [四路同步倾转机构](v3/) · [PLA 拨片](v3/pla20/)

## v2 · 矢量涵道舰

[English](README.md) · **简体中文** · [验收记录](docs/verification-report.md) · [打印和装配](docs/bom-and-interfaces.md)

![四组随动涵道与悬臂底座](evidence/screenshots/01b_full_oblique.png)

《三维造型与工业设计》期末展示模型。沿前伸的白色顶甲看向机头，四个斜窗露出深色中框。刻度、指针、整流帽和中央刻字盖是橙色的读数与识别点。底部采用单根镂空悬臂，机身保持静止，四个涵道可分别倾转，三叶桨可独立手拨。

## 查看模型

1. 下载 [SOLIDWORKS 2026 压缩包](cad/VRQ_V2_Pack_and_Go.zip)，整包解压到同一文件夹，打开 [VRQ_ASM_Full.SLDASM](cad/pack_and_go/VRQ_ASM_Full.SLDASM)。换位置后执行 Ctrl+Q，并确认方程表指向同目录的 equations.txt。
2. 在模型页拖动短舱和桨叶。在配置管理器内展开或折叠 `ExplodedView_Main`。在 `VRQ_V2_Tilt_Spin_Explode` 算例中先计算，再播放。
3. 可直接查看 [16 秒演示](evidence/animations/VRQ_V2_Futurist.mp4)、[+60°](evidence/screenshots/10_iso_pos60.png)、[−60°](evidence/screenshots/11_iso_neg60.png)、[侧面剪影](evidence/screenshots/13_monolith_side.png) 和 [透视窗与铭牌](evidence/screenshots/12b_windows_oblique.png)。

## 参数与文件

|项目|v2|
|---|---|
|机械基准|200 mm 轴距，Ø100 mm 桨，桨盘中面高 21.9 mm|
|手动关节|四组 ±90° 倾转和四组独立自转，Ø12 / Ø12.25 止口|
|涵道|Ø105 内孔，9 mm 高，主壁厚 3.5–3.77 mm|
|悬臂|45° 后掠，36 × 36 四点连接，桌面 Y = −75 mm|
|制造|[13 种打印件](manufacturing/VRQ_V2_full.zip)，共 30 件，另备 80 件 M3 五金|

原生干涉检查保留了 4 处桨毂与整流帽的设计过盈。首件应核对转动阻尼、卡扣和涵道斜撑支撑。[逐文件 SHA256](docs/SHA256SUMS.txt)

工程沿用 [B1 保底版](https://github.com/vincentshuo/vector-rotor-display-model/tree/79260db33dd1c37fdc40dfa5041275f0b1cd8aa4) 的 [15 条参数](cad/equations.txt)，[原始规范](docs/specs/baseline-spec.md) 适用于 B1。本分支以 v2 实测记录与配料表为准。模型仅用于无动力桌面展示。
