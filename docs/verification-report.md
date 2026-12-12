# VR-QUAD B1 工程验收记录

工程基线为 `origin/main` 的 `691f06fb89c3a6b98bde8316b81ea49c9a13c4c3`。执行分支为 `codex/vr-quad-b1-baseline`。本机为 GEEKBOOK，SOLIDWORKS 2026 SP0.0 的 COM 修订号为 `34.0.0`。

## Phase 0 · 双件冒烟测试通过

- Ø12 轴颈与 Ø12.25 短舱孔以原生 `MateConcentric` 定轴，保留同心旋转。原生 `MateDistanceDim` 将两端面保持在 0.25 mm。
- 使用 `CreateMateData(swMateANGLE)` 与 `CreateMate` 写入 `MateLimitPlanarAngleDim`。两张测量基准面在中位垂直，沿轴线指定方向参考。原生 0° 至 180° 对应实体姿态 −90° 至 +90°。
- 以 `IDragOperator.Drag` 驱动短舱并回读组件变换。关闭重开后实达 −90°、−60°、0°、+60°、+90°，请求 ±105° 时止于 ±90°。各测试姿态的轴向平移为 0.25 mm，横向平移为 0，原生干涉均为 0。
- 初次静默加载曾报 `NeedsRegen (32)`。重建并保存引用后关闭测试装配和两件零件，再以完全解析模式重开。最终加载错误 0、警告 0，三条配合回读均无错误或警告。
- [生成及验收脚本](../scripts/smoke_tilt.py) · [实测 JSON](../cad/smoke_test/phase-0-results.json) · [原生装配](../cad/smoke_test/smoke_tilt.SLDASM)
- [限位角配合 API](https://help.solidworks.com/2022/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IAngleMateFeatureData.html) · [原生拖动求解 API](https://help.solidworks.com/2023/english/api/sldworksapi/rotate_assembly_component_on_axis_example_vb.htm)

| 测试文件 | SHA256 |
| --- | --- |
| `smoke_tilt.SLDASM` | `83c1f99905fa458f6e34f1138f2cf59d7173d95c76a3a19a63c50a030d435185` |
| `smoke_journal.SLDPRT` | `4b2006083fb933882f3a0c71e8bb213118417206368bf33caace639390b42db6` |
| `smoke_pod.SLDPRT` | `e70cc6ce8e342c43b93be5b5b014f9fa728d8d7bfe318fdc023cca05d9b0591c` |
| `phase-0-results.json` | `e6a006ba7e0579689a05876cb91652f7095f4da657aee96532a2caaf45d1f4b2` |

## Phase 1 · 核心倾转单元通过

采用任务给出的两螺栓最低净空 2.50 mm。规范第 8 节另列 3.00 mm，第 3.2 节与第 6.1 节的名义堆叠为 2.65 mm。最终以单臂实测值及适用阈值记录结果。

P05 与 P06 的双件验证装配记录 9 次原生拖动检查。到达两侧端点时，含接触面的干涉计算各识别 1 处体积为 0.000000 mm³ 的接触。关闭面重合计入后，各姿态结构干涉为 0。该验收覆盖机臂和短舱两件。[单臂验证记录](../cad/joint_test/joint-motion-results.json)

初次导出后在 Phase 4 采用与整机相同的网格参数重新导出 P05 刻度头试件和完整 P06 的 SOLIDWORKS 二进制 STL。按各自端面朝下旋转网格并移至打印床。P05 试件有 2,918 个三角面，P06 有 6,268 个。两份网格按 0.00001 mm 分辨率检查边邻接，均无非流形边或退化三角面。当前为数字试打件，实际配合间隙待打印实测。[试打 STL](../manufacturing/stl_test_joint/) · [导出记录](../cad/joint_test/stl-test-results.json)

修订后，SOLIDWORKS 净空验证回读两颗螺栓最短实体间距 2.800 mm。区别于 2.65 mm 名义校核，该测量直接用螺钉实体直径，水平侧按螺钉半径 1.50 mm 计算。11 组件堆叠仅检出 P09 卡环与 M3×20 螺钉头之间的设计过盈 0.103296 mm³。卡环夹持螺钉头与随桨同转存在机械冲突，已在 Phase 2 改为卡持桨毂。[全堆叠原生结果](../cad/joint_test/joint-stack-results.json)

- 发现短舱旋转体的轴向孔段未成形。改用独立 Ø3.20 mm 轴孔切除，保留 X=54.50 至 69.00 mm 的起止界面。电机座向臂根延至 X=52.00 mm，接纳 Ø24 mm 电机向内伸出的 2 mm。复跑中原有两处穿模均消失。
- 防松螺母旋转 90°，以对边与槽侧壁对齐。桨叶放样从 R6.20 mm 启动以合并进桨毂，保留三站的弦长、厚度和桨距角，在叶根下方加了 Ø13.10 mm 微量避让。实测电机与桨叶穿模消失。
- P07 与 P09 用原生拉伸、拔模和切除形成阶梯与锥面。Toolbox 安装了原始模板，已检查的螺钉和垫圈模板仅含 Default / PreviewCfg。M3 零件采用独立 ISO/DIN 名义外廓，Toolbox 标记为 0，螺纹以名义包络表示。
- 实窗复核可辨认上半周七条亮橙凹刻和中位指针，图片含标题栏、工具栏和左侧装配树。[中位刻度截图](../evidence/screenshots/phase-1/dial-0deg.png)

| 试打文件 | SHA256 |
| --- | --- |
| `VRQ_P05_Arm_Stub.stl` | `bacd9e1319b7e862e15188c74b373b1100dd779e182e1291325b4bf7a5742403` |
| `VRQ_P06_TiltPod_Body.stl` | `7fc8a324bd0a923590db43058fa036bb278077eb4e3e68e8c7c5546518a3c4db` |

## Phase 2 · 原生零件体检通过

12 件自建零件重开并强制重建通过。每件为 1 个 B-Rep 实体，草图均完全定义且 Fix 为 0，标准特征为 4–12 个。最大单件为 P10，包络 116.00 × 45.00 × 6.00 mm，雪橇接地面为 Y = −65.00 mm。八种 M3 五金均为独立原生文件。P05 轴颈、P06 轴孔和 P08A 放样已经过回退和恢复。[原生检查数据](../cad/brep-verification.json)

P08A/P08B 桨毂新增 Ø9.65 × 0.80 mm 浅座，P09 以 Ø9.70 mm 插环扣在桨毂上。P09 顶面高度和 Ø12 最大外径保持，内部避空让螺钉固定在电机侧时桨盖仍随桨自转。Phase 1 堆叠记录对应螺钉头卡环旧构造，最终以整机动检为准。P10 将两端和接地段用独立坐标尺寸约束，消除了草图自动推断引起的 1.60 mm 离地偏差。

## Phase 3 · 总装验证

总装含 95 个实体叶件，包括 27 件自建零件实例与 68 件 M3 五金，分为 3 种原生刚性子装配。机臂、短舱及桨座的同轴和端面配合使用最接近初始摆位的对齐分支，避免机臂求解后朝内。已回读四臂轴向，机身、机臂均保持在正确的径向位置。[总装](../cad/assemblies/VRQ_ASM_Full.SLDASM)

- 起落架子装配初测有四处侧腿螺母穿入 P11，各约 3.79 mm³。P11 螺母入口沿 X 从 ±35.00 mm 延至 ±33.50 mm，座面仍在 ±36.00 mm。原生复检为 0 干涉。[起落架复检](../cad/assemblies/VRQ_SUB_LandingGear-interference.json)
- 初次总装中位曾检出四处机底螺母与 P01 骨架重叠，各 0.604920 mm³。P02 的 36 mm 方阵螺母槽由 1.50 mm 加深为 2.50 mm，螺母座移至 Y = −14.50 mm，上沿为 −12.10 mm。P02 重建、B-Rep 和草图复检通过。修正后中位结构干涉为 0，仅余四处 P08/P09 卡扣的设计过盈，各 0.531911 mm³。[修正前](../cad/assemblies/initial-assembly-results.json) · [修正后](../cad/assemblies/gear-nut-refit.json)
- 将 P09 原来的整体锁定替换为桨毂浅座同心、肩面贴合和相位基准面平行三个配合。以 60° 为测量步长，逐桨实测六次连续拖动，总转角均为 360.000°。每次桨帽跟随桨叶，其余三桨位置与四个短舱角度均保持。
- 中央骨架几何包含 Ø56 × 24 mm 环腔。在安装名义 M3×10 五金的 Baseline 构型中，顶盖螺钉伸至 Y = +7.00 mm，起落架快拆螺钉伸至 Y = −9.00 mm。装入后这些可拆紧固件局部进入环腔，拆下这两组紧固件才能腾出对应区域。
- 外观细节有简化。P01 的传感器窗和散热槽为直边切口，未单独建周边 1 mm 倒角。P08A/B 用放样轮廓形成圆顺边界，未单独建叶根 R1 圆角。P10 端部用上翘折线轮廓，未单独建 R3 圆角和 0.8 mm 外棱倒角。P11 用裁角桥板，未单独建加强肋圆角。
- 12 件原生零件各自保留 15 条外部全局方程及可编辑的尺寸约束。本次核对已读取方程值，尚未证明任意修改方程表后所有派生特征会同步更新。
- 逐次回读四个短舱在同一姿态下的实际角度。中位、同步 ±60°、同步 ±90° 共 5 组，加上四组相邻桨各两种相向方向和两个角度（±45°、±90°），共 21 组。21 组均为 **0 结构干涉、0 配合警告或错误**。原生结果分别保留四处卡扣过盈的体积与组件名。[整机原生动检](../cad/assemblies/motion-and-interference.json)

### 原生爆炸视图与动画

`ExplodedView_Main` 包含 20 个拆装步骤。实测发现自动生成的首个空链使组件偏离，初次径向爆炸也未沿各机臂展开。移除该空链并启用 `DivergeFromAxis` 后，四臂参考点半径由 36 mm 变为 67 mm，四短舱变为 99 mm。四副桨上移 58 mm，四个整流帽上移 100 mm。末两步分别释放左右雪橇腿。

[原生时间线与关键帧读数](../cad/assemblies/native-animation.json) 记录了 `VRQ_B1_Tilt_Spin_Explode` 的 16 s Animation 算例。查看时先激活该算例并计算。0–2 s 四桨转动，4–5 s 和 7–8 s 停在 +60° 和 −60°，9 s 对角两组分别到达 ±90°，10 s 回中，13.25 s 完全展开，16 s 折叠。各姿态由同一算例的时间键保存。采用原生拖动关键帧，无动力马达。技能初检默认要求 1 台马达，因此初检 JSON 保留了一项不适用于本动画的失败记录。重开检查将此项设为 0，同时核对时长和组件变换。


`SaveToAVI` 重开后直接调用返回失败。重新计算后按 `IMotionStudy.SetTime` 采样，使用 `SaveBMP` 保存原生视口，最后一帧取折叠终点。以 FFmpeg 编码 H.264，完整解码为 1920 × 1080、30 fps、480 帧、16.00 s。抽看了自转、正负倾转、极限位、展开和折叠画面。动画用于展示，干涉结论来自上述 21 组原生静态姿态检查，未对每一帧做动态接触求解。[视频](../evidence/animations/VRQ_B1_Baseline.mp4) · [导出与算例复查](../cad/assemblies/video-export.json)

## Phase 4 · 打包与复验

[原生打包记录](../cad/assemblies/pack-result.json) · [包内总装](../cad/pack_and_go/VRQ_ASM_Full.SLDASM) · [关闭重开记录](../cad/assemblies/pack-reopen.json)

- pywin32 直接取得 IPackAndGo 失败，comtypes 生成文件的编码声明与本机解码不符。在临时目录修正生成副本的 UTF-8 声明，用技能的早绑定实现执行原生 SavePackAndGo。25 份输出包含 20 个零件、3 个子装配、1 个总装和 equations.txt。无漏项，返回码全为 0。
- 开发目录总装打开时曾报 NeedsRegen (32)，重新逐件强制重建另存的一份测试包也复现此警告，该副本已隔离。交付采用重新打包的原始输出，复测只读回和拖动，未将测试状态写回。请从包内总装验收，移动时保留整个目录。
- 在 GEEKBOOK 本机跨目录验证。关闭本次工程所有文档、确认文档数为 0，再从包内完全解析打开。首次错误 0、警告 0，24 个原生文件全在包内且初始 NeedsRebuild2 全为 0，12 件方程均解析到包内同一文件。95 个叶件汇总与原始清单一致。展开 20 步并折叠，检查原生算例名称。四桨各独立旋转一周，21 姿态复查均为 0 结构干涉、0 配合问题。再次关档重开仍为 0 警告。未在第二台物理计算机上验证。


### 换目录与方程重连

将 25 份文件复制到临时目录后，24 个原生文档均从新位置载入。旧位置仍可访问时，外部方程优先保留旧表路径。原位置不可访问时，刚打开的路径字段也可能仍是旧值。执行一次 **Ctrl+Q 强制重建** 后，实测 12 项链接均指向新目录的 equations.txt，外部引用计数为 0。逐件调用 UpdateValuesFromExternalEquationFile 同样通过。已恢复原包方程表并比对其哈希。若在同一台电脑上保留多份副本并需分别改参数，请对新副本重新执行 Pack and Go，修改前核对方程文件位置。[直接复制](../cad/assemblies/relocation.json) · [旧表不可访问时初始读数](../cad/assemblies/isolated-relocation.json) · [强制重建后](../cad/assemblies/isolated-rebuild.json) · [逐项刷新](../cad/assemblies/isolated-update.json)

### 网格与首件

[打印清单与接口](bom-and-interfaces.md) · [12 件网格检查](../manufacturing/mesh-audit.json) · [试打两件](../manufacturing/stl_test_joint/) · [整机 12 种文件](../manufacturing/stl_full/)

原生默认网格的最大体积偏差约 1.52%。重新导出时请求弦高偏差 0.006 mm、角度公差 3°，随后还原用户导出设置。仅对导出的点和法向做刚体旋转，平移顶点使最低点位于 Z = 0。按落盘二进制数据重新核对，每条边有且只有一条反向共边，退化三角面为 0，整机各件与原实体体积偏差绝对值均小于 0.183%。P06 试打与整机文件相同。未做实体打印，阻尼、悬垂支撑及卡扣松紧尚待首件确认。

### 真实窗口截图

以下 15 张均为 SOLIDWORKS 完整窗口，分辨率 2240 × 1328。按图号逐张目视核对，保留原始界面。干涉检查时左侧为原生检查面板。

|图号|内容|
|---|---|
|[01](../evidence/screenshots/01_full_iso_0deg.png) · [01b](../evidence/screenshots/01b_full_oblique.png)|中位总装等轴测与斜视|
|[02](../evidence/screenshots/02_axial_tilt_neg60.png) · [03](../evidence/screenshots/03_axial_tilt_0deg.png) · [04](../evidence/screenshots/04_axial_tilt_pos60.png) · [05](../evidence/screenshots/05_axial_tilt_90deg.png)|沿机臂轴观察 −60°、0°、+60° 和 +90°|
|[06](../evidence/screenshots/06_section_joint_stackup.png)|通过两根轴线的前视剖面|
|[07a 原始](../evidence/screenshots/07a_interference_raw.png) · [07 结构](../evidence/screenshots/07_interference_zero.png)|四处桨帽过盈各约 0.53 mm³。仅在面板临时忽略这四处后显示无干涉，保留“4 忽略的干涉”计数，未保存排除状态|
|[08](../evidence/screenshots/08_exploded_view.png)|整机展开|
|[09](../evidence/screenshots/09_interface_cavities.png) · [09b](../evidence/screenshots/09b_top_port.png) · [09c](../evidence/screenshots/09c_base_pattern.png) · [09d](../evidence/screenshots/09d_pod_ears.png) · [09e](../evidence/screenshots/09e_arm_flange.png)|中央腔、顶孔、底面方阵、侧向孔和机臂法兰|

### 交付核对

[文件清单和逐文件 SHA256](SHA256SUMS.txt) 以仓库根目录为基准，覆盖 CAD、制造文件、证据、脚本、工程基线和两份交付文档，排除清单本身、临时文件和缓存。打包文件的原生导出摘要另见 [pack-result.json](../cad/assemblies/pack-result.json)。分支保留在本地，待验收。

[Pack and Go 压缩包](../cad/VRQ_B1_Pack_and_Go.zip) · [单关节试打包](../manufacturing/VRQ_B1_test_joint.zip) · [整机送印包](../manufacturing/VRQ_B1_full.zip)。两个送印包各含独立的 PRINT.txt，按文件名列出件数和颜色。
