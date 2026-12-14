"""Three removable rigid units, two with identical parts in opposite phases."""
from joint import *
SLIDE=CAD/'VR3_SUB_Slide.SLDASM'
PODS3={1:CAD/'VR3_SUB_Port.SLDASM',-1:CAD/'VR3_SUB_Starboard.SLDASM'}
def arm_set(sign):
    entries=pod_stack()[:6]
    entries.append((path(15),(0,0,0),IDENTITY if sign>0 else FLIP))
    for k in (-1,1):
        for x in (58,69):
            add=k==sign
            entries.append((path(10) if add else hw('M3x8'),(x,0,k*(17.5 if add else 15.5)),(1,0,0,0,0,k,0,-k,0)))
    return entries

def spider():
    rows=[(path(18),(0,0,0),IDENTITY),(path(20),(0,0,0),IDENTITY)]
    for x in (-10,10):
        rows.extend([(hw('M3x10'),(x,-44.6,42),IDENTITY),(hw('nut'),(x,-52,42),Y_DOWN)])
    for name,ang,_ in PODS:
        rot=heading(ang)
        def add(src,x,y,r=IDENTITY):
            rows.append((src,apply_rotation((36+x,y,0),rot),matmul(r,rot)))
        add(path(16),0,0)
        add(path(17),0,0)
        add(hw('M3x12'),2,-43)
        add(hw('nut'),2,-52,Y_DOWN)
        add(hw('M3x12'),84,-46,Y_TO_X)
        add(hw('nut'),73.7,-46,Y_TO_X)
    return rows

def raw(m,name):
    r=get_interference_detection(m)
    dump(name+'.json',r)
    require(not r['errors'] and r['interference_count']!=None,'interference manager')
    print(name,'CONTACTS',r['interference_count'],flush=True)
    for c in r['items'][:10]:print([x['name'] for x in c['components']],c['volume_mm3'])
    return r['interference_count']

def rigid(dest,entries):
    if dest.exists():
        require(json.loads((AUD/(dest.stem+'.json')).read_text())['interference_count']==0,'prior contact')
        return
    with session() as ss:
        load_all(ss,[p for p,*_ in entries])
        m=ss.new_assembly()
        m.ActiveView.EnableGraphicsUpdate=False
        try:
            for p,xyz,rot in entries:place(m,ss,p,xyz,rot,fixed=True)
            require(m.ForceRebuild3(False),'rebuild module')
            contacts=raw(m,dest.stem)
        finally:m.ActiveView.EnableGraphicsUpdate=True
        require(not contacts,'check contact pairs')
        save_model(ss,m,dest)

if __name__=='__main__':
    for k in [1,-1]:rigid(PODS3[k],arm_set(k))
    rigid(SLIDE,spider())

