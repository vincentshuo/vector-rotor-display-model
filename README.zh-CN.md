# VR-QUAD B1 · 矢量旋翼无人机展示模型

<p align="center">
  <a href="./README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <em>面向 SOLIDWORKS 2026 原生参数化建模与 FDM 3D 打印组装的模块化全向倾转四旋翼展示基线，兼顾实体机械质感与二期顶会论文组合式创新扩展。</em>
</p>

---

## 项目简介

**VR-QUAD B1** 是《三维造型与工业设计》（`C02200` · 张哲硕）期末小组项目的 Baseline 工程平台。在保持中央机身完全静止的前提下，四组旋翼短舱可通过实体机械旋转副平滑实现 **−90° 至 +90°** 连续倾转（大幅覆盖课程 **±60°** 最低考核要求），并保留每片三叶桨的**独立手拨自转自由度**，直观区分「桨叶自转」与「桨盘矢量倾转」。

本项目从桌面展示模型（对标校史馆陈列水准、免飞控/免动力实飞）的第一性原理出发，主动剔除无助于静态展示的飞控电子件与易导致垂头的高成本微型轴承，以**低成本单规格 M3 紧固件、单喷头友好型分件双色、全行程三维零干涉验算**为核心，同时预留 **4 处标准化机械扩展接口**，为第二阶段的论文精读与组合式创新打好底盘基础。

---

## 核心工程规格

| 工程维度 | 设计基准 | 第一性原理依据 |
| --- | --- | --- |
| **整机拓扑** | 对称 X 型四旋翼模块化全倾转（OMAV 构型） | 4 组短舱沿各自机臂中心轴线径向倾转，4 套机臂与短舱 **100% 旋转同源、零左右镜像件**，集中精力将单模块做到极致。 |
| **整机尺幅** | 对角轴距 `200 mm` · 对角尖到尖 `300 mm` · `Ø100 mm`（4 寸）三叶桨 | 紧凑桌面精品比例；全机最大单零件 **`≤ 145 mm`**，通吃 180×180 mm 以上任意桌面 FDM 打印机。 |
| **倾转限位与读数** | **−90° 至 +90°** 实体硬限位 + `0.4 mm` 凹刻角度刻度盘 | 封闭式 `20°` 挡块 / `200°` 弧形限位槽与 SOLIDWORKS `LimitAngle` 精确匹配；沿臂轴视角清晰直读 `−60° / 0° / +60°`。 |
| **免轴承阻尼转轴** | `Ø12.0 mm` 打印台阶止口承重 + `M3×35` 螺栓与 DIN 985 尼龙防松螺母 | 根治无舵机展示机装轴承后重力垂头痛点；一把 `2.5 mm` 内六角即可随时微调悬停阻尼，全机五金成本 `< 15 元`。 |
| **独立无阻力自转** | `Ø4.75 × 3.8 mm` 电机导向轴领 + `3.4 mm` 桨毂 + `Ø7.0 mm` 防脱垫片 | 垫片压紧轴领而不夹死桨毂，手拨顺滑自转；桨毂 `Ø5.05 mm` 通孔原生兼容市售 4 寸成品航模桨。 |
| **三维防干涉裕度** | 相邻桨净空 `≥ 26.1 mm` · 机身净空 `11.7 mm` · ±90° 距桌面 `+15.0 mm` | 已对全行程 `[-90°, +90°]` × `360°` 自转相位做三维矢量扫描，全姿态零结构穿模。 |
| **装配树架构** | **95 个组件**（12 个唯一自建 `.SLDPRT` / 27 打印件 + 68 件 M3 五金） | 子装配全部刚性，8 个活动自由度（`4× 倾转 + 4× 自转`）全部直挂顶层总装，彻底杜绝柔性子装配求解隐患。 |
| **双色工业风设计** | 精密外露机械风 · 单喷头分件双色 | 哑光黑/深灰固定骨架与亮橙/银灰活动短舱、指针、铭牌盖形成强动静视觉对比，无需多色打印机或喷漆。 |

### 为二期论文组合式创新预留的 4 处标准化接口

1. **中央内腔与顶口（`Interface #1`）**：机身内部全高无遮挡 **`Ø56.0 × 24.0 mm`** 圆柱空腔、顶壳中心 `Ø12.0 mm` 通孔（Baseline 由可拆 `VR-QUAD B1` 铭牌盖封口）及机臂根部 `Ø10.0 mm` 同轴穿孔——无缝承接中央手摇旋钮 + 锥齿轮/拉杆四轴同步联动传动。
2. **机臂快拆法兰（`Interface #2`）**：机身 4 个 `45°` 斜平面采用统一双 M3 螺栓 + 上下防转定位键槽连接——无缝承接主动变形机臂或可折叠臂方案。
3. **短舱侧向扩展耳（`Interface #3`）**：每组倾转短舱两侧预留对称 `2×M3` 挂载孔与平基准面——无缝承接随动环形涵道、矢量导流叶片或二级万向环。
4. **机底标准快拆阵（`Interface #4`）**：底壳预留 `36.0 × 36.0 mm` 正方形 `4×M3` 孔阵——可在高净空雪橇起落架、校史馆铭牌斜台或三栖陆行轮组底盘间一键切换。

---

## 仓库目录结构

```text
vector-rotor-display-model/
├── docs/
│   ├── project-brief.md                  # 课程期末大作业说明与考核口径
│   ├── research/
│   │   └── open-source-survey.md         # 矢量旋翼展示模型开源项目调研报告（定稿）
│   ├── references/
│   │   └── 3栖倾转飞行器.docx            # 教师课堂构型参考原件
│   ├── specs/
│   │   ├── baseline-spec.md              # VR-QUAD B1 完整工程实施规范（唯一准绳）
│   │   └── windows-handoff-prompt.md     # Windows 端 SOLIDWORKS 2026 Agent 接手提示词
│   ├── bom-and-interfaces.md             # 实测 BOM 与接口公差表（Phase 4 产回）
│   └── verification-report.md            # Phase 0–4 B-Rep、干涉检查与移机重开验收报告
├── cad/                                  # 全局参数方程、原生 SLDPRT/SLDASM、M3 五金库与 Pack and Go
├── manufacturing/                        # 首件单关节试打 STL 与全套切片 STL
├── scripts/                              # Windows 端 SOLIDWORKS 2026 COM 自动化与体检脚本
└── evidence/                             # 真实完整 SOLIDWORKS 窗口截图集与 Motion Study 演示视频
```

---

## 工程进度

- [x] **开源项目独立调研与方案收口**：完成多项目 CAD 核验（[`docs/research/open-source-survey.md`](./docs/research/open-source-survey.md)）与 3 轮设计树压力测试（`Q1–Q22` 全量冻结）。
- [x] **工程实施规范与 Windows 移交契约**：定稿 [`docs/specs/baseline-spec.md`](./docs/specs/baseline-spec.md) 与 [`docs/specs/windows-handoff-prompt.md`](./docs/specs/windows-handoff-prompt.md)。
- [ ] **Phase 0 – Phase 4 Windows 端 SOLIDWORKS 2026 实施（`GEEKBOOK`）**：`sw_assembly.py` 最小双件 `LimitAngle` 冒烟测试 → 单关节试打 STL → 95 组件整机总装与零干涉验收 → Pack and Go 重开验证、Motion Study 动画与真实窗口截图。
- [ ] **实验室 FDM 试打印与整机组装**：首件复核 `Tol_Slide = 0.25 mm` 阻尼手感并按需微调全局变量，完成双色全机打印与实物 `−60° / 0° / +60° / ±90°` 角度留证。
- [ ] **二期论文精读与组合式创新**：围绕 `Interface #1–#4` 嫁接顶会论文机构，整理最终 PPT 小组汇报。

---

## 快速开始（Windows 端 SOLIDWORKS 2026 实施）

1. 完整阅读工程规范 [`docs/specs/baseline-spec.md`](./docs/specs/baseline-spec.md)，确认全局参数、12 件原生特征序列与 5 阶段门禁标准。
2. 直接复制 [`docs/specs/windows-handoff-prompt.md`](./docs/specs/windows-handoff-prompt.md) 中的启动提示词发送给 Windows 端 `solidworks-automation` Agent，自 **Phase 0** 冒烟门禁起串行推进。

---

## 开源参考与许可说明

本项目 12 个自建结构与外观件均在 SOLIDWORKS 2026 中 100% 原生参数化建模，**未搬运任何第三方网格或无许可声明的上游 CAD 几何**。机构设计与公差原则主要借鉴自以下公开项目：

- **MiniHawk VTOL**（[StephenCarlson/MiniHawk-VTOL](https://github.com/StephenCarlson/MiniHawk-VTOL)，`CC BY-NC-SA 4.0`）— FDM 打印铰链过盈/间隙配比原则。
- **OmniQuad**（[omniquad-research/omniquad](https://github.com/omniquad-research/omniquad)，`BSD-3-Clause`）— 少件数模块化全向倾转机臂布局思路。
- **OmniRotor**（[newdexterity/OmniRotor](https://github.com/newdexterity/OmniRotor)，未声明许可，仅作机构层级学习对照，不复用其任何 CAD 几何）— 分层矢量旋翼关节构型参考。

课程考核说明、课堂回放索引与教师构型参考均已完整收录于本仓库 [`docs/project-brief.md`](./docs/project-brief.md) 与 [`docs/references/`](./docs/references/)。
