"""Replay the saved Animation and encode real SOLIDWORKS view samples at 30 fps."""
from build_showcase import *
from pathlib import Path
import os
import subprocess

frames=Path(os.environ['TEMP'])/'vrq-v2-frames'
frames.mkdir(exist_ok=True)
with SolidWorksSession(version=2026,max_documents=42) as ss:
    m=ss.open(MAIN,silent=True)
    stations=controls(m)
    st=call(get_motion_study_manager(m),"GetMotionStudy",STUDY_NAME)
    require(call(st,"Activate"),"activate")
    require(call(st,"Calculate"),"Recalculate reopened study")
    time.sleep(DURATION+.5)
    require(call(st,'SetTime',0.),"initial")
    audit=validate_motion_studies(m,study_name=STUDY_NAME,minimum_duration_seconds=16,
                                  minimum_motor_count=0,require_results=False)
    m.ShowNamedView2("",7)
    view=m.ActiveView
    view.RotateAboutAxis(.46,0.,0.,0.,0.,1.,0.)
    m.ViewZoomtofit2()
    orient=view.Orientation3
    zoom=view.Scale2
    base=view.Translation3
    base.ArrayData=VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,(0.,.003,0.))
    print("view",zoom,tuple(base.ArrayData),flush=True)
    trace=[]
    for i in range(480):
        t=i/30. if i<479 else 16.
        if i:
            require(call(st,'SetTime',t),f"Playback {t}")
        smooth=max(0,min(1,(t-9.6)/1.35,(16.-t)/1.35))
        view.Orientation3=orient
        view.Scale2=zoom*(1.12-.53*smooth*smooth*(3-2*smooth))
        view.Translation3=base
        if 7.85<t<10.3:
            view.RotateAboutAxis(.40*math.sin(math.pi*(t-7.85)/2.45)**2,0.,0.,0.,0.,1.,0.)
        m.GraphicsRedraw2()
        require(m.SaveBMP(str(frames/f'{i:04}.bmp'),1920,1080),f"Save frame {i}")
        if i%30==0 or i in (398,479):
            print('frame',i,flush=True)
            trace.append({'frame':i,'time':t,'FR':[tuple(co.GetTotalTransform(True).ArrayData) for co in stations['FR']]})
    call(st,'SetTime',0.)
output=ANIMATIONS/'VRQ_V2_Futurist.mp4'
subprocess.run([os.environ['FFMPEG'],'-v','error','-y','-framerate','30','-i',str(frames/'%04d.bmp'),
    '-frames:v','480','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],check=True)
(ASSEMBLIES/'video-export.json').write_text(json.dumps(dict(file=output.name,bytes=output.stat().st_size,
    method='IMotionStudy.SetTime / IModelDoc2.SaveBMP / H.264',frames=480,fps=30,reopen_checks=trace,
    animation_validation=audit),indent=2),encoding='utf8')
