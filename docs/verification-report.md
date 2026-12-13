# VR-QUAD v2 · 工程验证记录

**基准**　[已验收的 B1](https://github.com/vincentshuo/vector-rotor-display-model/tree/79260db33dd1c37fdc40dfa5041275f0b1cd8aa4)　　**执行环境**　GEEKBOOK · SOLIDWORKS Design Premium 2026 SP0.0

v2 单独在 `codex/vr-quad-v2-futurist` 分支开发。机械基准沿用 B1 的 [15 条方程](../cad/equations.txt) 和 [装配配合冒烟测试](../cad/smoke_test/phase-0-results.json)。B1 的雪橇、旧爆炸视图和旧截图留在原分支。

## 改型与约束

- 保留 200 mm 轴距、Ø100 桨、21.9 mm 桨盘中面、Ø12 / Ø12.25 止口和 0.25 mm 端面间距。挡块与封闭槽分别覆盖 20° 和 200°。M3×35 阻尼轴、竖直轴、Ø4.75 × 3.8 桨座、桨毂卡扣沿用基线。改变装饰件前复用原 P01、P07、P08A/B、P09 实体，并更新外观与方程路径。
- 上下甲前缘从 Z = 36 延至 47 mm，交界面在原八边形内收 1.8 mm，暗缝层高 1.25 mm。四个视窗最内侧距轴线约 17.47 mm，距中心沉台约 2.47 mm。中央盖采用上下两行 2.5 mm 字高的原生草图文字，深 0.4 mm。底座正面斜面另刻 VR-QUAD // V2。
- P05 上弧 R15、下缘 R12。锥形桁架保留中心孔和两扇透空窗。P06 在配合区外切出四个倾斜面，左右平面合并为一个切除特征，盲孔位置和深度保持。
- P14 内孔 Ø105，轴向位置 17.5 至 26.5 mm。正十六边形在外半径 56.5 mm 时的主壁最薄处约为 2.91 mm。采用十六边形再截角的 32 个切面，内切半径 56 mm，外接半径 56.271 mm。主壁厚 3.50–3.77 mm，双缘 1.2 × 45°，外周四个浅标记。安装采用一体双耳和局部 45° 过渡，长斜撑随可用高度收缓。每环四颗 M3×8，啮合段采用 Ø2.75 芯径简化，原 Ø2.8 盲孔保留，未对螺纹牙形做接触仿真。
- P12 底面 130 × 110 mm，底面 Y = −75 mm，厚 10 mm。P13 柱身宽 26 mm，后掠 45°，顶托 44 × 44 mm。调整立柱后缘，保留榫槽和两颗 M3×10。P02 低脚高 3.5 mm。全角度展示需要安装底座。原始方程 H_Axis_Desk = 65 mm 保留为 B1 参考值，v2 由 P12、P13 的原生特征确定桌面到轴线的 75 mm 距离。

## 原生实体复查

[逐件草图、体积、包围盒、特征和回退数据](../cad/brep-verification.json) 覆盖 13 种自建零件、112 张吸收草图。每件均为单实体，所有草图完全定义，Fix 计数 0，标准特征数 5–12，无特征红黄警告。P05 轴颈、P06 轴孔与 P08A 放样均通过回退、重建和恢复。最大外形尺寸为 130 mm。全部零件均读到 15 条外部方程。尺寸由生成脚本和原生草图共同定义，未对任意外部参数变化后的全机自动重构作保证。

|零件|标准特征数|体积 mm³|
|---|---:|---:|
|P01|12|38466.59|
|P02|8|21041.28|
|P03|8|16520.06|
|P04|8|3500.88|
|P05|12|11834.31|
|P06|12|9412.96|
|P07|9|3972.73|
|P08A|6|2587.24|
|P08B|6|2588.99|
|P09|9|366.92|
|P12|5|117836.09|
|P13|8|21174.48|
|P14|10|13591.79|

## 运动包络

[包络下界计算](../scripts/check_envelope.py) · [计算结果](../cad/envelope-bounds.json)

以短舱转轴为基准，环体位于轴向正半区。在 ±90° 行程内，轴向高度对世界竖直坐标的贡献非负，环体最低点距桌面至少 18.729 mm，距基座顶面至少 8.729 mm。以各自电机中心为球心包络相邻环体，球面间距至少 17.024 mm。对柱身的外轮廓作 0.25 mm 区间包围，结合环面投影，环体到柱身的保守下界为 30.78 mm。宽托盘单独计算，下界为 22.60 mm。这些是几何下界，原生离散姿态检查另列。

## 装配与配合

三种刚性子装配分别为[机身](../cad/assemblies/VRQ_SUB_Fuselage-interference.json)、[底座](../cad/assemblies/VRQ_SUB_MonolithStand-interference.json)和[带涵道短舱](../cad/assemblies/VRQ_SUB_TiltPod-interference.json)，各自原始干涉数均为 0。四组短舱和桨直接连接在总装层，原生件实例共 110 个。含 30 件打印件与 80 件五金，子装配节点不重复计数。[总装中位原始结果和 BOM](../cad/assemblies/initial-assembly-results.json)

[总装原生求解与干涉记录](../cad/assemblies/motion-and-interference.json) 包含以下两类工况。每次拖动后读回四个短舱的姿态和环体变换。目标角与读数差小于 10⁻⁹°，环相对短舱的变换误差记录为 0。

|检查|方法|结果|
|---|---|---|
|同向 5 组|四臂同步 0°、±60°、±90°|每组 0 配合错误、0 结构干涉|
|相向 16 组|依次取 FR/RR、RR/RL、RL/FL、FL/FR，每对取 (+45°, −45°)、(−45°, +45°)、(+90°, −90°)、(−90°, +90°)，其余回中|每组 0 配合错误、0 结构干涉|
|独立桨轴|逐根分六步各转 60°，读回其余轴姿态|四轴各累计 360°，其余轴保持|

各姿态原始结果均有 4 处 P08A/B 与 P09 的设计过盈，每处 0.531911 mm³。仅把这四对归入卡扣，保存配对名称、体积及原始数量。几何检查采用刚体模型，未模拟打印材料变形、表面粗糙度和卡扣寿命。

## 爆炸与视频

[原生视图与时间轴](../cad/assemblies/native-animation.json) 中的 `ExplodedView_Main` 包含 22 步。拆桨后，四个涵道和各自的安装螺钉成组上移，底座向下分离。实际拆装时先退出涵道两侧螺钉。爆炸是分组示意，未逐帧执行拆卸路径碰撞检测。

[16 秒演示视频](../evidence/animations/VRQ_V2_Futurist.mp4) 从重开的 `VRQ_V2_Tilt_Spin_Explode` 原生动画算例按时间取帧，由 SOLIDWORKS 视口输出后编码为 H.264。先自转，4–5 s 停在 +60°，7–8 s 停在 −60°，9 s 两条对角线分别到 +90° 与 −90°，10 s 回中，随后爆炸，16 s 复位。完整解码得到 1920 × 1080、30 fps、480 帧。[视频导出与变换读数](../cad/assemblies/video-export.json)

## Pack and Go

源装配在脚本打开时返回过重建提示 32，执行强制重建、检查配合并保存后，源文件重开仍返回此提示。交付入口为 [Pack and Go 压缩包](../cad/VRQ_V2_Pack_and_Go.zip)。[打包记录](../cad/assemblies/pack-result.json) 的 27 项状态码均为 0。包含 13 个打印件、9 个独立五金文件、3 个子装配、1 个总装和 1 份 equations.txt。

[关闭全部文档后从打包目录重开](../cad/assemblies/pack-reopen.json)，首次与再次打开均为 0 警告。26 个文档和 13 条方程文件引用均在包内，装配实例与源 BOM 一致。通过强制重建、配合检查、22 步爆炸与折叠，读到指定原生算例。逐轴拖动与上述 21 组工况在此副本重测，结果相同。

[同机异目录复测](../cad/assemblies/isolated-rebuild.json) 时，将全部 27 项复制到独立临时目录，暂时移开原打包目录的方程表，在新位置打开总装并强制重建。26 份文档和 13 份零件的方程表均在新目录解析，打开错误、警告、配合错误和中位结构干涉均为 0。测试后还原方程表并核对哈希。本项覆盖同机路径迁移，未在第二台电脑上运行。

## 送印与配色

[送印压缩包](../manufacturing/VRQ_V2_full.zip) 含 13 份二进制 STL、mesh-audit.json 与 PRINT.txt。按[装配清单](bom-and-interfaces.md)分色打印 30 件。逐项验证 ZIP 可解压，压缩包内各 STL 与导出文件逐字节一致。

- [网格检查](../manufacturing/mesh-audit.json) 共 168,328 个三角面。按有向边唯一反向配对检查得到 0 坏边、0 退化面，网格与原生体积最大相对偏差 0.182%。尺寸单位为 mm，打印轴已转至 +Z。
- [顺桨](../manufacturing/P08A-sweep.json)和[逆桨](../manufacturing/P08B-sweep.json)的最大网格半径约 50.0003 mm，与 Ø105 圆孔之间的名义 2.5 mm 余量在网格上约为 2.4997 mm。[涵道](../manufacturing/P14-sweep.json)外半径为 56.271 mm，端点姿态实际网格距桌面 19 mm，R51 内的支撑顶点最高为 14 mm。环带下缘 Y = 17.5，半月弧半径 15，两者在转轴法向截面上有 2.5 mm 余量。
- [完整转动包络](../manufacturing/duct-clearance.json) 将各桨网格的最大半径向外放宽 0.01 mm，最低点下移 0.01 mm。将涵道含双耳的所有三角面裁到这个高度以上，用每个裁剪多边形到轴线的径向投影下界对比整周扫掠圆柱，两种桨均保留至少 2.41 mm 的径向余量。该检查针对数字网格，不包含首件翘曲和轴孔偏心。
- [打印面检查](../manufacturing/print-faces.json) 统计首层平面及与水平面夹角小于 45° 的朝下三角面投影。统计包含可桥接区，不能直接换算成支撑量。P12 平底接触约 13,042 mm²。P13 侧躺时托盘宽于柱身，柱身下方悬空 9 mm。P02 底面由四脚抬高 3.5 mm。两种桨叶最低点接触面均不足 1 mm²。以上区域应布置支撑，并检查 P05 法兰和 P14 双耳斜撑。当前未完成实体试打或具体打印机切片验证，P13 未达到侧躺完全免支撑目标。
- [色彩统计](../manufacturing/palette-audit.json) 按指定零件分为白 6 件、黑 19 件、橙 5 件。65 / 30 / 5 为视觉目标。按含底座、内壁和隐藏面的全部打印表面积，未补漆时白、黑、橙分别约为 33.71%、64.16%、2.13%。每臂再按 80 mm² 估算刻线与指针补色后，橙色约占 2.30%。没有把单个视角的可见色比或线材消耗量作为该指标。

## 单关节与实物首件

[单臂限位试验](../cad/joint_test/joint-motion-results.json) 由中位分别转到 ±60°、±90°，继续给出 ±105° 越程指令时，求解器返回 false，读数停在对应的 ±90°。启用“将重合视为干涉”后，两端各出现一处体积为 0 的接触，正常检测无实体重叠。[紧固件剖面装配](../cad/joint_test/joint-stack-results.json) 中两颗交叉 M3 的原生最小距离为 2.80 mm，高于本次沿用的 2.50 mm 验收门槛。原 B1 规范的阶段清单还写有 3.0 mm，当前实体未达到该数值。名义校核按 Ø3.30 孔包络得 2.65 mm，按 Ø3.00 螺栓实体得 2.80 mm。报告中的一处过盈来自桨毂卡扣。

可先用[缩短轴颈与完整短舱](../manufacturing/stl_test_joint/)做低耗材配合试验。[试件网格检查](../cad/joint_test/stl-test-results.json) 两件均通过。轴颈试样只用于检查止口、限位及阻尼，整机请使用完整 P05。

## 原生窗口截图

[27 张完整截图](../evidence/screenshots/) 均为 SOLIDWORKS 窗口采集，保留工具栏和特征树或对应的检测面板。局部特写使用原生视图缩放。

|检查内容|截图|
|---|---|
|整机|[中位](../evidence/screenshots/01_full_iso_0deg.png) · [斜视](../evidence/screenshots/01b_full_oblique.png) · [高视角](../evidence/screenshots/01c_gallery.png) · [俯视](../evidence/screenshots/14_plan.png)|
|涵道随动|[+60°](../evidence/screenshots/10_iso_pos60.png) · [−60°](../evidence/screenshots/11_iso_neg60.png) · [对角 ±90°](../evidence/screenshots/15_diagonal.png)|
|游标对准|[−60°](../evidence/screenshots/02_axial_tilt_neg60.png) · [0°](../evidence/screenshots/03_axial_tilt_0deg.png) · [+60°](../evidence/screenshots/04_axial_tilt_pos60.png) · [90°](../evidence/screenshots/05_axial_tilt_90deg.png)|
|干涉与装配|[关节剖面](../evidence/screenshots/06_section_joint_stackup.png) · [原始 4 处](../evidence/screenshots/07a_interference_raw.png) · [仅隔离卡扣后](../evidence/screenshots/07_interference_zero.png) · [爆炸](../evidence/screenshots/08_exploded_view.png)|
|机身与底座|[腔体](../evidence/screenshots/09_interface_cavities.png) · [顶甲正视](../evidence/screenshots/12_windows_inscription.png) · [透视窗斜视](../evidence/screenshots/12b_windows_oblique.png) · [字盖](../evidence/screenshots/detail_P04.png) · [侧面](../evidence/screenshots/13_monolith_side.png) · [底座刻字](../evidence/screenshots/detail_P12.png)|
|零件细节|[下甲](../evidence/screenshots/detail_P02.png) · [上甲](../evidence/screenshots/detail_P03.png) · [机臂](../evidence/screenshots/detail_P05.png) · [短舱](../evidence/screenshots/detail_P06.png) · [立柱](../evidence/screenshots/detail_P13.png) · [涵道](../evidence/screenshots/detail_P14.png)|

## 文件核验

[SHA256 清单](SHA256SUMS.txt) 按仓库相对路径列出 CAD、制造、证据、脚本、双语说明、B1 规范和本次两份工程文档。在完整 Git 检出目录运行 [check_delivery.py](../scripts/check_delivery.py) 可离线核对摘要、文档链接、压缩包内容与两次各 21 组姿态的记录。脚本只读取既有证据，重新求解需使用 SOLIDWORKS 2026。
