"""Create four distinct pin-to-follower mates using the actual slot instances."""
from assembly import *
def follower(slider,azimuth):
    h=heading(azimuth)
    slots=[c for c in com(slider,'GetChildren') if get_path_stem(c)==path(17).stem and
           math.dist(component_matrix(c)[:3],h[:3])<1e-5]
    require(len(slots)==1,'corresponding follower')
    return slots[0]
def couple(m,slider,g):
    for key,az,_ in PODS:
        pod=g[key][1]
        crank=by_path(pod,path(15).stem)
        plate=follower(slider,az)
        b=reference_plane(plate,'Top Plane')
        select_entities_for_mate(m,vertex(crank),b,mark=1)
        sel=[m.SelectionManager.GetSelectedObjectsComponent4(i,1).Name2 for i in (1,2)]
        print(key,sel,flush=True)
        require(sel==[crank.Name2,plate.Name2],'selection context')
        add_mate5_checked(m,0,align=2,
                          name=key+' crank pin to follower')
        require(com(m,'EditRebuild3'),'mate rebuild')
        print('constraint',com(slider,'GetConstrainedStatus'),*[com(c[1],'GetConstrainedStatus') for c in g.values()],flush=True)
    print('coupled',flush=True)
def suppress_secondary_limits(m):
    group=next(f for f,_ in iter_feature_tree(m,False) if com(f,'GetTypeName2')=='MateGroup')
    f=com(group,'GetFirstSubFeature')
    names=[]
    m.ClearSelection2(True)
    while f is not None:
        if 'tilt travel' in f.Name or 'Travel 9.4' in f.Name:
            require(f.Select2(True,0),'select limit')
            names.append(f.Name)
        f=com(f,'GetNextSubFeature')
    require(len(names)==5 and com(m,'EditSuppress2'),'suppress angle limits')
    m.ClearSelection2(True)
    print('redundant limits suppressed in coupled prototype',names)
    require(m.ForceRebuild3(False),'rail')
def run():
    require(not FULL.exists(),'protect master')
    with session() as ss:
        m,w=open_checked(ss,STAGE,allow_needs_regen=True)
        require(m.ForceRebuild3(False),'stage reopen')
        slider,g=locate(m)
        m.ActiveView.EnableGraphicsUpdate=False
        try:
            print('before',com(slider,'GetConstrainedStatus'),*[com(c[1],'GetConstrainedStatus') for c in g.values()],flush=True)
            print('initial drag',drive(m,ss,slider,1),component_matrix(slider)[10],flush=True)
            drive(m,ss,slider,0)
            suppress_secondary_limits(m)
            couple(m,slider,g)
            for u in (5,0):
                for mode2 in (2,0,1):
                    d=drive(m,ss,slider,u,mode2)
                    print('drag',mode2,u,d,component_matrix(slider)[10],flush=True)
                    if abs(component_matrix(slider)[10]*1000-u)<.01:break
                print('raw angles',[tilt_angle(g[k][1],a) for k,a,_ in PODS],flush=True)
                require(com(m,'EditRebuild3'),'edit')
                print('edit',component_matrix(slider)[10],flush=True)
                require(m.ForceRebuild3(False),'rebuild')
                angles=[tilt_angle(g[k][1],a) for k,a,_ in PODS]
                print(u,component_matrix(slider)[10],angles,flush=True)
                require(max(abs(t-(-1)**i*(30 if u else 0)) for i,t in enumerate(angles))<.01 and not mate_errors(m),'response')
            leaves=Counter(get_path_stem(c) for c in m.GetComponents(False) if str(com(c,'GetPathName')).upper().endswith('.SLDPRT'))
            dump('bom.json',leaves)
            print('leaves',sum(leaves.values()))
            count=raw(m,'full-neutral')
            require(sum(leaves.values())==145 and count==4,'neutral')
        finally:m.ActiveView.EnableGraphicsUpdate=True
        save_model(ss,m,FULL)
if __name__=='__main__':run()
