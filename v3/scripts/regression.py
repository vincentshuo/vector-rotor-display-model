"""Load the original v2 assembly read-only and replay its 21 positions after v3."""
from trial import session,reopen,MAIN,com,require,dump
from check_full_motion import controls,check_spin,set_pod_angles,interference_at,component_matrix
from assembly import mate_errors,PODS
# Same set as the root v2 checker. After a full rebuild only the top level moves.
def checked_poses(model, utility, controls_by_station, verbose=True):
    tests=[(f"all_{angle:+}",{label:angle for label,*_ in PODS}) for angle in (0,60,-60,90,-90)]
    for first,second in (("FR","RR"),("RR","RL"),("RL","FL"),("FL","FR")):
        for angle in (-90, -45, 45, 90):
            tests.append((f"{first}_{second}_{angle:+}",
                          {label:angle if label==first else -angle if label==second else 0
                           for label,*_ in PODS}))
    records={}
    for name, requested in tests:
        pose=set_pod_angles(model,utility,controls_by_station,requested)
        require(model.ForceRebuild3(True),f"Rebuild failed {name}")
        errors=mate_errors(model)
        report=interference_at(model)
        for key,(_,pod,*_) in controls_by_station.items():
            ring=next(child for child in com(pod,"GetChildren") if "P14_" in child.Name2)
            err=max(abs(a-b) for a,b in zip(component_matrix(pod)[:12],component_matrix(ring)[:12]))
            require(err<1e-6,f"{key} duct did not follow {err}")
            pose[key]['duct_transform_error']=err
        records[name]={"angles":pose,"interference":report,"mate_errors":errors}
        if verbose:
            print(f"{name}: {report['structural_count']} structure, {len(report['retention_fits'])} cap fits, {len(errors)} mate issues",flush=True)
    set_pod_angles(model,utility,controls_by_station,{label:0 for label,*_ in PODS})
    return records



with session() as ss:
    m,w=reopen(ss,MAIN)
    require(m.ForceRebuild3(False),'rebuild')
    by_arm=controls(m)
    util=com(ss.sw,'GetMathUtility')
    m.ActiveView.EnableGraphicsUpdate=False
    try:
        data=dict(warning=w,spin=check_spin(m,util,by_arm),poses=checked_poses(m,util,by_arm))
        dump('v2-regression.json',data)
        require(len(data['poses'])==21 and all(not p['mate_errors'] and not p['interference']['structural_count']
            and len(p['interference']['retention_fits'])==4 for p in data['poses'].values()),'v2 audit')
    finally:m.ActiveView.EnableGraphicsUpdate=True
