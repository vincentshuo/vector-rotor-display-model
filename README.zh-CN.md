# VR-QUAD v3 · 一个滑架，四个涵道

[English](README.md) · [联动机构](v3/) · [交互装配图](v3/manual/) · [下载整套手册](v3/manual/output/VR-QUAD-v3-Manual.zip)

**设计动画** · 看机身下方的橙色拨片。滑架上升时，标有 A 的两个涵道一起倾转，标有 B 的两个朝相反方向转。滑架下降时，两组反向转回。

![左侧展示四个涵道随滑架一起倾转，右侧俯视图展示两组对角涵道如何交替收窄横向和纵向跨度。](v3/manual/output/VR3-motion.gif)

**实物表现** · PLA 样机已完成组装，实际拨动时四个涵道的联动并不明显。上图按装配几何演示理想运动，未计入摩擦、间隙和零件变形。

## 从上方看，为什么一边变窄、一边变宽？

滑架带动四根梁一起升降。每根梁末端的横槽推动一枚偏心销，把直线运动变成短舱的转动。相邻短舱的销装在转轴的相反两侧，所以同一次上推会让它们朝相反方向转。

机身保持水平。中档时，四个涵道的俯视跨度为 **253.4 × 253.4 mm**。滑架上移 **8.66 mm**，两组涵道分别倾转到 **+60° 和 −60°**，横向跨度缩小 **18.1%**，纵向跨度随之增大。把滑架从中档往下移，收窄方向就换成纵向。[计算数据](v3/audit/envelope.json)只覆盖四个涵道，整机能否穿过开口还要看其他部件的尺寸。

[查看拨片动作特写](v3/manual/output/VR3-operation.gif) · [三档几何验证](v3/) · [PLA 拨片](v3/pla20/)

## v2 · 矢量涵道舰

[验收记录](docs/verification-report.md) · [打印和装配](docs/bom-and-interfaces.md)

![四组随动涵道与悬臂底座](evidence/screenshots/01b_full_oblique.png)

《三维造型与工业设计》期末展示模型。沿前伸的白色顶甲看向机头，四个斜窗露出深色中框。刻度、指针、整流帽和中央刻字盖是橙色的读数与识别点。底部采用单根镂空悬臂，机身保持静止，四个涵道可分别倾转，三叶桨可独立手拨。

### 查看 v2 模型

1. 下载 [SOLIDWORKS 2026 压缩包](cad/VRQ_V2_Pack_and_Go.zip)，整包解压到同一文件夹，打开 [VRQ_ASM_Full.SLDASM](cad/pack_and_go/VRQ_ASM_Full.SLDASM)。换位置后执行 Ctrl+Q，并确认方程表指向同目录的 equations.txt。
2. 在模型页拖动短舱和桨叶。在配置管理器内展开或折叠 `ExplodedView_Main`。在 `VRQ_V2_Tilt_Spin_Explode` 算例中先计算，再播放。
3. 可直接查看 [16 秒演示](evidence/animations/VRQ_V2_Futurist.mp4)、[+60°](evidence/screenshots/10_iso_pos60.png)、[−60°](evidence/screenshots/11_iso_neg60.png)、[侧面剪影](evidence/screenshots/13_monolith_side.png) 和 [透视窗与铭牌](evidence/screenshots/12b_windows_oblique.png)。

### v2 参数与文件

|项目|v2|
|---|---|
|机械基准|200 mm 轴距，Ø100 mm 桨，桨盘中面高 21.9 mm|
|手动关节|四组 ±90° 倾转和四组独立自转，Ø12 / Ø12.25 止口|
|涵道|Ø105 内孔，9 mm 高，主壁厚 3.5–3.77 mm|
|悬臂|45° 后掠，36 × 36 四点连接，桌面 Y = −75 mm|
|制造|[13 种打印件](manufacturing/VRQ_V2_full.zip)，共 30 件，另备 80 件 M3 五金|

原生干涉检查保留了 4 处桨毂与整流帽的设计过盈。首件应核对转动阻尼、卡扣和涵道斜撑支撑。[逐文件 SHA256](docs/SHA256SUMS.txt)

工程沿用 [B1 保底版](https://github.com/vincentshuo/vector-rotor-display-model/tree/79260db33dd1c37fdc40dfa5041275f0b1cd8aa4) 的 [15 条参数](cad/equations.txt)，[原始规范](docs/specs/baseline-spec.md) 适用于 B1。本节的验收记录与配料表适用于 v2。模型仅用于无动力桌面展示。
