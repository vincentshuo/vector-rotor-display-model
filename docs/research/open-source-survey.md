# 矢量旋翼展示模型 · 开源项目调研报告（定稿）

2026 年 12 月 10 日 · 三维造型与工业设计期末大作业 · 小组内部选型

> 本稿整合并取代此前两份独立调研。条目事实在 2026-12-10 通过 GitHub API、仓库文件树、README 与 Hackaday/Crossref 页面重新核对。SOLIDWORKS 中的装配加载、配合与干涉**尚未**实测。

## 一、结论

1. **本题的机械核心只有一个：一个“固定侧 → 活动侧”的旋转副，桨盘相对机身从中位向两侧各偏转 ≥ 60°，并能在 −60° / 0° / +60° 读得出、停得住。** 双轴、联动、环形外圈都是加分项，不是及格条件。
2. **参照组合（各取所长，不选单一整机）：**

| 角色 | 项目 | 取什么 |
| --- | --- | --- |
| 结构与 SW 参照（主） | **OmniRotor**（奥克兰大学 New Dexterity） | 原生 SOLIDWORKS 总装、固定外架 / 外轴 / 内轴 / 桨组托架的分层方式，以及外圈笼架造型。 |
| 打印铰链规则 | **MiniHawk VTOL** | 同一根销轴上“哪一侧过盈、哪一侧间隙”的实测装配规则，轴承版与无轴承版对照。 |
| 轴承支承转动副 | **OmniQuad**（`omniquad-research/omniquad`，BSD-3） | 两片耦合件夹持机臂并为轴承定位的打印结构，件数少、可拆装。 |
| 备选 · 轻量双轴 | **OpenGimbal**（代尔夫特理工） | 打印嵌套环 + 小轴承的双轴，STEP / SLDASM 均有。 |
| 可选 · 联动 | **Hackaday：Tilt Rotor VTOL RC aircraft** | 电机座一体齿轮 + 1:1 驱动齿轮，实现 90° 倾转。去掉舵机即可改成手拨旋钮联动。 |

3. **推荐路线：先做单轴倾转模块并打印试件，再复制成双旋翼（左右镜像）；联动机构与第二转轴作为后续升级。** 评分看零件精细度、装配件数量、配合逻辑和动作是否实现，联动与双轴恰好增加后两项，但必须建立在单模块已稳定之后。
4. **许可注意：** OmniRotor 仓库无许可证声明，只作学习与对照，不直接把其几何搬进交付件；本课要求自主设计零件，二者一致。

## 二、从第一性原理拆需求

| 问题 | 结论 |
| --- | --- |
| 交付物是什么 | 桌面展示模型 + SW 装配 + FDM 打印件 + PPT（11 月 20 日课堂字幕，见[期末大作业说明](../project-brief.md)）。不要求飞行、动力、飞控、减重。 |
| 动作的物理本质 | 一个旋转副 + 两端限位 + 三档读数。机身固定，桨盘朝向改变。 |
| 参照项目对我们的价值 | ①关节分件与配合逻辑能读懂；②有打印成功的证据；③能进 SOLIDWORKS；④带公差或装配规则。 |
| 因此**不重要**的 | Star 数（只作旁证）；飞控与控制律；URDF / Gazebo 仿真；构型优化算法；整机气动外形；舵机与电子系统（展示模型里可做假件）。 |
| 因此**要警惕**的 | 原项目为飞行而存在的结构（滑环、电池、Dynamixel、笼架）占大头，而与 ±60° 展示无关；原项目的行程和限位不等于我们的行程。 |

## 三、入选项目（已核对）

Star 为 2026-12-10 GitHub API 快照。“原生 CAD”指上游设计软件文件；STEP 跨软件导入后须重新核对配合；STL 只能看外形，改轴位需重建。

| 项目 | Star | 许可 | 实际可取资产 | 对我们的用途与边界 |
| --- | ---: | --- | --- | --- |
| **OmniRotor** [仓库](https://github.com/newdexterity/OmniRotor) · [项目页](https://newdexterity.org/omnirotor) | 11 | 未声明 | `OmniRotorV2_CAD.zip`（19.2 MB，45 个文件：9 个 SLDASM、34 个 SLDPRT、STEP）、`OmnirotorV2.STEP`（18.0 MB）、`BOM Omnirotor v2.xlsx`。论文：[IROS 2021](https://doi.org/10.1109/IROS51168.2021.9635995)、[IEEE Access 2023](https://doi.org/10.1109/ACCESS.2023.3258401)。 | 共轴桨组装在两条垂直轴的万向架上，不限转角。入口 `Full Assembly V6.SLDASM`，关键件 `Arc Mount`、`Center shaft and gear wheel mount`、`Outer Mount CFR mount`、`Gear and Pinion Assembly V2`（发布包名 V2，总装名 V6，勿混用）。原机含滑环、电池、Dynamixel、笼架，只取“机构层级”。 |
| **MiniHawk VTOL** [仓库](https://github.com/StephenCarlson/MiniHawk-VTOL) | 340 | CC BY-NC-SA 4.0 | MH7 的 STL / 3MF（含带轴承与无轴承的 Nacelle、TiltMount）、装配图文、物料表。无原生 CAD，仅有一个机舱盖 `.stp`。 | 前两桨倾转，可转过 90°。铰链实测规则见下节。行程由舵机臂决定（约 90–95°），与我们要的“桨盘相对机身两侧行程”不是同一个量，限位需重做。 |
| **OmniQuad** [omniquad](https://github.com/omniquad-research/omniquad) | 6 | BSD-3 | `parts/` 内 `coupling-arm-up / down` 等 STL 与碳板 STEP；README 列出 PETG、61704-2Z 轴承 ×8、M3 螺栓、各件数量。 | 以“少件数、易拆装”为设计目标，转动副由上下两片耦合件夹碳板并托住轴承。注意：`Haptic-OmniQuad` 仓库里的 `parts/` 是**手持摇杆**的件，机体件在子模块 `omniquad` 中。 |
| **OpenGimbal** [CAD](https://github.com/tristandijkstra/OpenGimbal/tree/46b3a6764bcf66b79c7f77fcaef6f02cc6ccc6d4/CAD) | 65 | GPL-3.0 | 桌面版 `assembly.SLDASM` + 分件 STL；三脚架版 `assembly v45.step` + Prusa 3MF。论文 [arXiv 2310.02678](https://arxiv.org/abs/2310.02678)。 | 嵌套环 + 小轴承（内轴 3×9×5，底座 6×12×4）+ M3 螺丝与垫片，一次打印。载荷是 Crazyflie，换成展示桨盘后要重查内外环与邻近机臂的干涉。 |
| **Hackaday 倾转 VTOL** [页面](https://hackaday.io/project/163509-tilt-rotor-vtol-rc-aircraft) | — | 页面未明示 | 打印的电机座与舵机齿轮图文，铝管作轴承。 | 电机座上一体齿轮，与舵机齿轮 1:1，倾转 90°；作者曾考虑更大传动比但担心齿轮传扭。可作旋钮联动的原理参照，无可下载 CAD。 |

次级的双旋翼打印件参照（仅在需要双旋翼布局时再看）：[Viking Robotics Bicopter](https://github.com/pdx-robotics/bicopter-drone)（2★，GPL，多为 STL，无总装配合）、[Arduino-based Bi-Copter](https://github.com/eenikov/Arduino-based-bi-copter-experiments)（38★，有 SLDASM / SLDPRT，横梁整体摆动）。

## 四、可直接用于设计的机械要点

**1. MiniHawk 的铰链装配规则（原 README 步骤 11–14，数值为其 FDM 小尺寸实测，我们按实验室打印机重测）**

| 方案 | 做法 | 规则 |
| --- | --- | --- |
| 无轴承 | Φ1.84 mm 销杆（长 ≤ 40 mm）穿过机舱叉臂和电机座 | 先用 1.58 mm（杆径的 85–90%）钻孔，再铰到 1.84 mm，叉臂**夹紧销**；转动件单独扩到 1.95 mm（不超过杆径 107%），**销在孔内转**。太松有旷量，太紧会卡。 |
| 带轴承 | 3 mm 轴 + MR63ZZ（3×6×2.5）压入叉臂 | 转动件与轴过盈，轴承提供转动面；防脱件要同时挡住两侧轴承；**不要给叉臂施加压缩**，否则卡滞。 |

可迁移的原则：每个旋转副必须明确“哪一件夹紧销、哪一件绕销转”；有轴向防脱；先打只含关节的小试件再冻结尺寸。尺寸放大到展示模型后，销径、孔隙和限位尺寸需用实验室打印机重新取值。

**2. 对 ±60° 的直接设计含义（项目建议，非上游数据）**

- 限位件放在 ±60° 之外少量余量处，让“到达 60°”有物理依据，具体余量由试件确定。
- 三档读数（−60° / 0° / +60°）可用摩擦关节加刻度，也可加棘轮或弹簧球头；先摩擦 + 刻度，必要再升级。
- 活动侧要为桨盘（或环形外圈）整圈扫过的包络留空，外圈归属固定侧还是活动侧会改变整机运动包络，建模前先画清楚。
- 最大件的位置应同时满足打印机成型空间与摆放稳定性，展示支撑不得挡住行程。

**3. 联动升级路径（可选）：** 各旋翼活动侧各带一段齿轮，经中间齿轮或连杆接到机身旋钮，实现手拨一处、全体同步偏转。重点验证齿隙是否破坏三档读数，以及打印齿轮的承载。这也是最容易形成原创设计的地方。

## 五、构型取舍

| 构型 | 原创件与装配逻辑 | 风险 | 评价 |
| --- | --- | --- | --- |
| **双旋翼**，横梁两端各一模块 | 一对镜像模块 + 机身 + 底座 | 低 | 最稳妥的主线，Viking / Bi-Copter 可对照布局。 |
| 四旋翼，四臂各一模块 | 同一模块阵列，件数多、外观对称 | 中，需检查镜像件与邻臂净距，试件成本相同但打印量增 | 单模块验证后再扩展。 |
| 前双倾转 + 后固定（MiniHawk 式） | 有“动静对比”，叙事好 | 中，机翼机身体量大 | 可作外观主题，不必整机复刻。 |
| 共轴 + 双轴万向 + 外圈（OmniRotor 式，对应课堂 docx 的环形旋翼） | 层级丰富，视觉冲击强 | 高，嵌套层多，间隙与壁厚需反复试打，外圈受成型空间限制 | 作为第二阶段或外观方向，先保证单轴。 |

具体旋翼数、外观与尺寸由小组决定，应在定案前完成总布置草图和接口表。

## 六、未入选及原因

| 项目 | 原因 |
| --- | --- |
| DBF-VTOL（0★） | 非倾转构型，只能看 SW 装配组织，且无社区验证，不专门取用。 |
| OmniNxt（596★，GPL） | 固定桨，需口令取 Fusion 文件，仅能作机身外壳风格参考，与关节无关。 |
| jsk_aerial_robot、ETH tiltrotor_morphology_optimization、PX4-gazebo-models、dRehmFlight、ArduPilot / PX4 文档 | 仿真、控制、构型优化，无可打印的转动副。只用于术语核对或 PPT 背景，不进入设计输入。 |
| BCN3D Moveo（2040★）、OpenAstroTracker | 机械臂 / 赤道仪，只有“轴承底座”这一泛用概念，OpenGimbal 与 OmniRotor 已覆盖，不再单列。 |
| Tdrone、eXplora Tailsitter、GeneralVader Tilt Rotor、Dierumox Y6、InputBlackBoxOutput Bicopter | 变距 / 尾坐 / 整机体量大 / 无机械 CAD / 单件托架，与课堂动作不重合。 |
| Kestrel Mini R4（±25°）、Black Panther（±22°） | 行程不足，用作起点需整体重做。 |

## 七、两份旧稿的裁定

| 分歧 | 裁定 |
| --- | --- |
| MiniHawk Star 335 / 340 | 340（当前 API）。 |
| MiniHawk “部分 STEP” | 仅机舱盖有 `.stp`，倾转件只有 STL / 3MF，不能当可编辑 CAD。 |
| Haptic-OmniQuad 的 `parts/` | 那是摇杆件；机体耦合件在 `omniquad` 子模块。 |
| OmniRotor 论文 | 两篇都对：IROS 2021 是首发，IEEE Access 2023 是扩展。 |
| “OmniRotor 可直接导入 SW 看干涉与壁厚” | 仅文件清单与格式确认，配合与可拖动角度尚未实测。 |
| 旧稿含的 DBF-VTOL、OmniNxt、仿真类、“Top 100 榜名次”、Vorian、“全拿来拼凑” 路线星级 | 无助于本题机构，或未核实，已删除或降为次要。 |
| “万向节 360° 轻松覆盖 ±60°，天然最佳” | 不成立：行程能力不等于展示效果，双轴增加间隙与打印成本，故降为第二阶段。 |

## 八、下一步

1. 在能运行 SOLIDWORKS 的环境打开 `Full Assembly V6.SLDASM`：确认引用完整、配合保留，实测内轴能否拖动，并记录各转动副的固定侧、转动侧、轴向定位。
2. 打印一个最小旋转副试件（叉臂 + 销或轴承 + 限位），实测配合间隙、转动手感和 ±60° 限位；将数值写入接口表。
3. 定总布置草图与接口表（旋翼数、倾转轴位置、0° 基准、正负方向、销孔与挡位）。
4. 单模块通过后，选择是否升级旋钮联动或第二转轴。

**交给论文调研的问题**

- 如何在保证 ±60° 包络的前提下减少外架遮挡？
- 单轴与双轴组合，哪种在静态展示中更易读角？
- 怎样用可拆防脱、手拨定位和限位让实体在三档停稳？

文献入口：[elegant-aerial-robotics](https://github.com/JaimeParker/elegant-aerial-robotics)（18★）与 [awesome-tech-designs / Omnicopter](https://github.com/bpodchezertsev/awesome-tech-designs/blob/main/Omnicopter.md)（10★）为论文清单。

## 九、核对范围与局限

- 已核对：十余个仓库的 Star、许可与文件树，OmniRotor 压缩包清单，MiniHawk README 的铰链步骤与许可，OmniQuad README，OpenGimbal CAD 文件，两个 OmniRotor 论文的 DOI，Hackaday 页面。
- 未核对：SOLIDWORKS 中的实际装配行为；各项目件的实际打印效果；老师后续对旋翼数量或独立操控的补充要求；课程提交格式。
- 许可：OpenGimbal、Viking 为 GPL-3.0，OmniQuad 为 BSD-3，MiniHawk 为 CC BY-NC-SA 4.0，OmniRotor 未声明。借用任何结构都要在 PPT 和接口表中标注来源。
