from capture_evidence import *
from build_joint_parts import GRAPHITE,ORANGE,material_variant,material_values,highlight_dial,verify_appearance
from build_v2 import WHITE,PARTS
from pathlib import Path
import sys
with SolidWorksSession(version=2026,max_documents=38) as ss:
    ss.sw.CommandInProgress=True
    try:
        for path in sorted(PARTS.glob("VRQ_P*.SLDPRT")):
            code=path.stem.split('_')[1]
            if len(sys.argv)>1 and code not in sys.argv[1:]:continue
            m=ss.open(path,silent=True)
            col=WHITE if code in ('P02','P03','P14') else ORANGE if code in ('P04','P09') else GRAPHITE
            m.MaterialPropertyValues=material_variant(material_values(col,ambient=.47,diffuse=.82,specular=.16,shininess=.16))
            require(verify_appearance(m,col)['ok'],'colour')
            if code in ('P05','P06'):
                count=0
                for face in com(m.GetBodies2(0,False)[0],"GetFaces"):
                    b=com(face,"GetBox")
                    if (code=='P06' and b[4]>.0122 and b[3]<.048 and b[1]>.011) or (code=='P05' and max(abs(b[i]-.0436) for i in (0,3))<1e-7):
                        face.MaterialPropertyValues=material_variant(material_values(ORANGE,ambient=.65,diffuse=.9,specular=.15,shininess=.1))
                        count+=1
                print(code,'orange faces',count)
                require(count>0,'accent')
            if code in ('P04','P12','P14','P13','P03','P05','P06','P02'):
                orient={'P04':5,'P12':1,'P03':7,'P13':4}.get(code,7)
                m.ShowNamedView2('',orient)
                time.sleep(.6)
                m.ViewZoomtofit2()
                if code=='P12':
                    m.ActiveView.RotateAboutCenter(.4,0.)
                    m.ViewZoomtofit2()
                capture(ss,m,'detail_'+code)
            m.ShowNamedView2('',7)
            m.ViewZoomtofit2()
            require(ss.save(m),path.name)
            ss.close(m)
    finally:
        ss.sw.CommandInProgress=False
