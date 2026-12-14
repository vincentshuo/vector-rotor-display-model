"""One-time prototype migration. Retain the component IDs used by the first slider assembly."""
from assembly import *
def narrow(m,previous):
    names=previous['sketches']['sketches'][-1]['dimension_names']
    m._FlagAsMethod('Parameter')
    changes=[]
    for name in names:
        d=m.Parameter(name)
        require(d is not None,name)
        now=com(d,'SystemValue')*1000
        for mid in [46.3-PEAK,46.3,46.3+PEAK]:
            off=abs(now)-mid
            if min(abs(abs(off)-a) for a in (1.8,2.65))<.0001:
                changes.append([name,now,math.copysign(abs(now)-math.copysign(.15,off),now)])
    require(len(changes)==24,'guide coordinate count '+str(changes))
    for name,old,new in changes:
        d=m.Parameter(name)
        require(d.SetSystemValue3(mm(new),1,None)==0,name)
    require(m.ForceRebuild3(False),'guide')
    for name,old,new in changes:
        require(abs(com(m.Parameter(name),'SystemValue')*1000-new)<1e-5,name)
    return changes
def migrate():
    with session() as ss:
        pref=ss.sw.GetUserPreferenceToggle(10)
        ss.sw.SetUserPreferenceToggle(10,False)
        try:
            for k,target in [(18,161.2),(19,5.67)]:
                name=path(k).stem
                previous=json.loads((AUD/(name+'.json')).read_text(encoding='utf8'))
                require(path(k).parent==CAD and path(k).name.startswith('VR3_'),'scope')
                m=ss.open(path(k),silent=True)
                try:
                    m.ActiveView.EnableGraphicsUpdate=False
                    before=review_part(m,k)
                    current=before['volume_mm3']
                    base={18:16178.978336,19:7237.867084}[k]
                    if abs(current-base-target)<.0001:
                        print(name,'already revised')
                        continue
                    require(abs(current-base)<.0001 and before['status']=='pass','prototype ID')
                    delta=feet(m) if k==18 else narrow(m,previous)
                    m.ActiveView.EnableGraphicsUpdate=True
                    m.ClearSelection2(True)
                    m.ViewZoomtofit2()
                    after=review_part(m,k)
                    change=after['volume_mm3']-current
                    print('revision',k,change,after['status'],flush=True)
                    require(abs(change-target)<.0001 and after['status']=='pass','expected volume')
                    errors,warnings=[VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0) for _ in range(2)]
                    require(m.Save3(1,errors,warnings) and not errors.value,'persist part')
                    dump('revision-'+str(k)+'.json',dict(before_mm3=current,volume_delta_mm3=change,updates=delta,save_warning=warnings.value))
                finally:
                    m.ActiveView.EnableGraphicsUpdate=True
                    ss.close(m)
        finally:ss.sw.SetUserPreferenceToggle(10,pref)
if __name__=='__main__':migrate()
