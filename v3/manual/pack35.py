from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
base=Path(__file__).resolve().parent
out=base/'output'
files=[out/'VR-QUAD-v3-3D.html',out/'VR3-steps-11-12-15.png',out/'pdf/VR-QUAD-v3-Assembly.pdf',out/'VR3-operation.gif']
msg="""VR-QUAD v3  |  原版 P05 机臂 · M3×35 倾转轴 · PLA 拨片

先看 VR3-operation.gif。拨片和黑色滑架一起沿方轨升降，两颗固定螺丝无需松开。
解压后打开 VR-QUAD-v3-3D.html。第 11 步可点“演示”或“装配剖面”。PDF 第 5 页可以按实际大小打印核对螺丝，第 16、17、20 页对应第 11、12、15 步。

四根原版机臂无需补打。刻度盘底部装螺母，接横向 M3×35 和一片平垫。短舱侧面装另一颗，接竖向 M3×20 和一片平垫。四颗 M3×30 留给机身合壳。M3×40 不在本版清单内。
按普通 M3 六角螺母对边 5.5 mm、厚 2.4 mm 估算。原槽按防松螺母设计，普通螺母较薄，需扶住对孔。普通螺母没有自锁作用，试拨后及展示前检查松动。若反复松动，横轴换回 DIN 985 M3，尼龙圈朝机身。孔槽公差与阻尼仍需实物确认。
"""
pack=out/'VR-QUAD-v3-Manual.zip'
with ZipFile(pack,'w',ZIP_DEFLATED) as z:
 for p in files:z.write(p,p.name)
 z.writestr('请先阅读.txt',msg.encode('utf-8-sig'))
with ZipFile(pack) as z:
 assert z.testzip() is None and all(z.read(p.name)==p.read_bytes() for p in files)
 print(z.namelist())
