"""Native single-input drag. Store all cap contacts and spring overlap separately."""
from assembly import *
def spin(m,ss,g):
    result={}
    for k in g:
        initial={a:component_matrix(c[2]) for a,c in g.items()}
        pods={a:component_matrix(c[1]) for a,c in g.items()}
        prior=initial[k]
        moves=[]
        for step in range(6):
            now,cap=rotate_prop(m,com(ss.sw,'GetMathUtility'),g,k,60)
            angle=math.degrees(math.acos(min(1,max(-1,sum(a*b for a,b in zip(prior[:3],now[:3]))))))
            moves.append(angle)
            require(abs(angle-60)<.15 and math.dist(cap[:12],now[:12])<1e-5,'spin step')
            prior=now
        err=max(math.dist(component_matrix(c[2])[:12],initial[a][:12]) for a,c in g.items())
        shift=max(math.dist(component_matrix(c[1])[:12],pods[a][:12]) for a,c in g.items())
        print('spin',k,sum(moves),err,shift,flush=True)
        require(err<.005 and shift<1e-5,'spin moved another axis')
        result[k]=dict(steps_deg=moves,final_matrix_norm=err,pod_change=shift)
    return result

def mate_objects(m):
    group=next(x for x,_ in iter_feature_tree(m,False) if com(x,'GetTypeName2')=='MateGroup')
    f=com(group,'GetFirstSubFeature')
    while f is not None:
        if str(com(f,'GetTypeName2')).startswith('Mate'):yield f
        f=com(f,'GetNextSubFeature')

def problems(features):
    errors=[]
    for f in features:
        w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_BOOL,False)
        code=f.GetErrorCode2(w)
        if code or w.value:errors.append(dict(name=f.Name,error=code,warning=w.value))
    return errors

def read(m,ss,slider,g,u,cache=None):
    ok=drive(m,ss,slider,u)
    require(m.ForceRebuild3(cache is not None),'rebuild')
    y=component_matrix(slider)[10]*1000
    errors=mate_errors(m) if cache is None else problems(cache)
    a={k:tilt_angle(g[k][1],radial) for k,radial,_ in PODS}
    err=max(abs(a[k]-math.degrees(math.asin(u/10))*(-1)**i) for i,k in enumerate(g))
    report=interference_at(m)
    spring=[];other=[]
    for item in report['structural_items']:
        pair={Path(r['path']).stem for r in item['components']}
        (spring if pair=={path(19).stem,path(20).stem} else other).append(item)
    print('u,mm,drag,angles,max error,rigid,spring,mates',u,y,ok,[round(x,4) for x in a.values()],err,len(other),len(spring),errors,flush=True)
    for item in other:print([r['name'] for r in item['components']],item['volume_mm3'],flush=True)
    return dict(command=u,mm=y,drag=ok,angles=a,max_error_deg=err,errors=errors,raw=report,
                other_count=len(other),spring_overlap_mm3=sum(i['volume_mm3'] for i in spring),
                pin_to_slot_end_centre_mm=10.6-math.sqrt(100-y*y))

def sequence():
    v={k*.5 for k in range(-18,19)}|{PEAK,-PEAK}
    for sign in (1,-1):
        v.update(sign*i/10 for i in [*range(0,6),*range(81,95)])
    return [0]+sorted(v)+sorted(v,reverse=True)[1:]+[0]

def capture(ss,m,u):
    from PIL import ImageGrab
    out=V/'inspection'
    out.mkdir(exist_ok=True)
    m.ActiveView.EnableGraphicsUpdate=True
    try:
        for name,view,angle in ([('neutral',7,.46),('linkage',1,.34)] if u==0 else [('narrow-X' if u>0 else 'narrow-Z',7,.46)]):
            m.ClearSelection2(True)
            m.ShowNamedView2('',view)
            time.sleep(.5)
            m.ActiveView.RotateAboutAxis(angle,0.,0.,0.,0.,1.,0.)
            m.ViewZoomtofit2()
            m.GraphicsRedraw2()
            time.sleep(1)
            require(com(ss.sw.ActiveDoc,'GetPathName')==com(m,'GetPathName'),'not active')
            ImageGrab.grab(window=com(com(ss.sw,'Frame'),'GetHWnd')).save(out/(name+'.png'))
    finally:m.ActiveView.EnableGraphicsUpdate=False

def run():
    dense='sweep' in sys.argv
    out='sweep.json' if dense else 'motion.json'
    with session() as ss:
        m,w=open_checked(ss,FULL,allow_needs_regen=True)
        require(m.ForceRebuild3(False),'full rebuild')
        slider,g=locate(m)
        log=dict(warning=w,poses=[],spin={})
        cache=list(mate_objects(m)) if dense else None
        if dense:
            require(len(cache)>60,'mate set')
            log['features']=len(cache)
            m.FeatureManager.EnableFeatureTree=False
        m.ActiveView.EnableGraphicsUpdate=False
        try:
            for u in (sequence() if dense else [0,PEAK,-PEAK,5,-5,9.4,-9.4,0]):
                data=read(m,ss,slider,g,u,cache)
                log['poses'].append(data)
                dump(out,log)
                require(abs(data['mm']-u)<.005 and data['max_error_deg']<.04 and not data['errors'],'motion')
                require(len(data['raw']['retention_fits'])==4,'cap')
                if not dense and u in (0,PEAK,-PEAK) and str(u) not in log['spin']:
                    capture(ss,m,u)
                    log['spin'][str(u)]=spin(m,ss,g)
                    dump(out,log)
        finally:
            if dense:m.FeatureManager.EnableFeatureTree=True
            m.ActiveView.EnableGraphicsUpdate=True
if __name__=='__main__':run()
