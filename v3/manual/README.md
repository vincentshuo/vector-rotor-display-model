# VR-QUAD v3 实物组装手册

[下载整套手册](output/VR-QUAD-v3-Manual.zip) · [26 页 PDF](output/pdf/VR-QUAD-v3-Assembly.pdf) · [交互装配图](output/VR-QUAD-v3-3D.html) · [双轴剖面图](output/VR3-steps-11-12-15.png)

解压后用支持 WebGL 2 的浏览器打开 HTML。第 11 步点“演示”看螺母从哪里装入，第 12、15 步点“透视螺丝”看横轴和桨轴。第 18 步可切换三档。

## 实物配置

- 原版 P05 刻度盘底部进螺母。四根水平倾转轴各用 M3×35 和一片平垫。四颗 M3×30 用于机身合壳。
- 手册按普通 M3 螺母装配。与原设计的 DIN 985 相比，普通螺母无自锁作用，试拨后及展示前复查。四根桨轴用 M3×20。
- 已装配的 [PLA 拨片](../pla20/) 用两颗 M3×10 固定在 P18 上。原版 [v3 总装](../README.md) 保留原拨片和防松螺母设计。

## 联动操作

一手扶稳底座，向上托橙色横条下方的黑色板，或向下按两颗螺丝之间的橙色横条。拨片和滑架沿方轨一起移动。中档到任一侧的设计行程约 8.66 mm。遇阻停下，不要强扳涵道。样机已组装，实物联动不明显。下图和[整机联动动画](output/VR3-motion.gif)展示设计预期。

![滑架升降与四环倾转](output/VR3-operation.gif)

## 重建手册

保留仓库完整目录。在 Windows 上使用 Python 3.12、OpenGL、微软雅黑、Arial、Consolas 和 Edge。在本目录依次执行以下命令。重建会更新本目录的输出文件。直接查看成品无需安装这些依赖。

```powershell
python -m pip install -r requirements.txt
python guide.py
python joint_detail.py
python viewer.py
python operation.py
python motion.py
python pack35.py
python verify.py
```
