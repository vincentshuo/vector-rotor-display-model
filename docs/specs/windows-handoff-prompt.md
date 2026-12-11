# Windows 端 Agent 启动接手提示词（`VR-QUAD B1` Baseline 实施）

> 将下方分隔线内的内容直接复制发送给 Windows 端（`GEEKBOOK`）运行中的 Agent 即可启动实施。

---

请在 `GEEKBOOK` 本机依据独立工程仓库 `vincentshuo/vector-rotor-display-model` 中的工程规范 `docs/specs/baseline-spec.md`，完成《三维造型与工业设计》期末大作业矢量旋翼展示模型 **`VR-QUAD B1` Baseline** 的 SOLIDWORKS 2026 全部建模、装配、干涉与运动验证、Pack and Go 打包及截图验收证据归档，做到可供本人直接验收与送交 3D 打印。

### 1. 仓库与 SOLIDWORKS 运行环境核验
1. 定位并检查本机 `vincentshuo/vector-rotor-display-model` 仓库（若尚未拉取则先同步 `origin/main` 或接收 Mac 侧同步的 `docs/specs/baseline-spec.md`），新建独立开发分支（例如 `codex/vr-quad-b1-baseline`），保留已有文件，不做破坏性重置。**验收通过前严禁提交推送至 `main` 或创建 PR。**
2. 完整阅读 `docs/specs/baseline-spec.md`，同时查阅 `Homework/docs/agents/solidworks-tools.md` 与 `C:\Users\shiw2\.codex\skills\solidworks-automation\SKILL.md`。
3. 使用技能独立 Python 环境：`C:\Users\shiw2\.codex\skills\solidworks-automation\.venv\Scripts\python.exe`，SOLIDWORKS 2026 SP0 主程序位于 `D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe`。
4. **交互桌面与 COM 约束**：先在本机交互桌面检查 SOLIDWORKS 启动状态、活动文档与模态弹窗（此前非交互远控会话曾出现 `SW_INSTANCE_NOT_READY`），再运行 `scripts/sw_preflight.py --no-install` 确认 COM 通道就绪。所有 CAD 写操作须严格**串行**执行，API 单位均为米与弧度；绘制刻度线、螺母槽、桁架镂空等密集草图时，先设 `SketchManager.AddToDB = True`，创建完毕再恢复 `False` 补齐几何关系与尺寸。

### 2. 严格按 5 阶段硬门禁推进（上一阶段未通过不进入下一阶段）
- **Phase 0（硬门禁 · `sw_assembly.py` 冒烟测试）**：`sw_assembly.py` 尚未在 `GEEKBOOK` 经过实机装配验证。请先在 `cad/smoke_test/` 用脚本建立最简双件（Ø12 轴颈桩 + Ø12.25 孔短舱）装配 `smoke_tilt.SLDASM`，跑通 `Concentric` + `Distance (0.25 mm)` + `LimitAngle (-90° ~ +90°)` 的 SW 2026 COM 真实调用，实测驱动到 `-60° / 0° / +60° / ±90°`、关闭重开零报错且干涉为 0 后，再固化该配合封装进入 Phase 1。
- **Phase 1（核心倾转单元 + 首件试打 STL）**：先建 `cad/equations.txt` 全局参数表，完成 `P05_Arm`、`P06_TiltPod_Body`、`P07_Motor_Dummy`、`P08A_Prop_CW`、`P09_Prop_Spinner` 及所需 M3 标准件。核验单臂 `±90°` 弧形限位槽（200°）与底部 20° 挡块精确贴合、刻度盘清晰可读、水平与竖直两颗 M3 螺栓净空 ≥ 2.5 mm（理论 2.65 mm）；优先导出单关节试打 STL 至 `manufacturing/stl_test_joint/`。
- **Phase 2（全机其余零件与 B-Rep 体检）**：完成 `P01`–`P04`、`P08B_Prop_CCW`、`P10`、`P11` 与全部 8 种 M3 标准件（存入 `cad/hardware/`，确保脱离本机 Toolbox 绝对路径依赖防移机断链）。对全部 12 个自建零件执行自动化体检：单实体、草图 100% 完全定义、`Fix = 0`、最大尺寸 ≤ 145 mm、特征树简洁（4–12 个课程标准特征，拒绝黑盒堆砌），抽检关键特征回退/恢复正常。
- **Phase 3（总装、全行程干涉检查、爆炸视图与运动算例）**：严格遵循 Spec 第 4.1 节「刚性子装配 + 顶层 8 个独立活动 DOF（4× `±90°` 倾转 + 4× `360°` 自转）」组装 `cad/assemblies/VRQ_ASM_Full.SLDASM`（95 组件）。在 `0° / +60° / -60° / ±90°` 及相邻两桨相向极限态运行原生干涉检查，确认 **0 结构干涉**。创建按真实拆装路径分层的 `ExplodedView_Main` 爆炸视图，以及包含「自转示意 → +60° → −60° → ±90° → 爆炸与复位」的 `Motion Study` 动画并导出视频至 `evidence/animations/`。
- **Phase 4（Pack and Go 移机重开 + 全套交付与真实截图）**：执行 Pack and Go 至 `cad/pack_and_go/`，**彻底关闭所有文档后从 `cad/pack_and_go/` 重新打开总装**复核引用、配合求解、拖动、爆炸折叠与零干涉；按 Spec 第 5 节推荐打印摆放导出 12 件全套 STL 至 `manufacturing/stl_full/`；补齐 `docs/bom-and-interfaces.md` 与 `docs/verification-report.md`（附文件清单与 SHA256 摘要）；按 Spec 第 8 节清单采集全套**真实完整 SOLIDWORKS 窗口截图**（保留标题栏、菜单工具栏、特征/配合树与清晰模型，去除任何远控/代理浮层）存入 `evidence/screenshots/`。

### 3. 异常边界与交付规范
- 所有尺寸、4 处二期论文预留接口（Ø56 中央空腔与 Ø12 顶孔、机臂双 M3 法兰、短舱两侧扩展耳、机底 36×36 快拆阵）和双色外观划分均以 `docs/specs/baseline-spec.md` 为唯一准绳。若在 SOLIDWORKS 2026 实操中遇到 API 限制或微公差冲突，允许按第一性原理做局部最小修正，但必须同步回写 `docs/verification-report.md` 说明原因与实测结果，不得静默偏离。
- 任务结束后仅关闭本次自主打开的 SOLIDWORKS 文档与窗口，不得关闭用户原有窗口。全部验收材料就绪后向我汇报检查结论，等待本人明确验收后再处理提交、推送或 PR。
