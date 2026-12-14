"""Check the guide on the tilt-free bench with its native distance limits."""
from trial import *
with session() as ss:
    m,w=reopen(ss,BENCH)
    require(m.ForceRebuild3(False),'rebuild')
    slide=next(x for x in m.GetComponents(True) if get_path_stem(x)==SLIDE.stem)
    m.ActiveView.EnableGraphicsUpdate=False
    try:
        rows=[]
        for u in (0,-PEAK,PEAK,0):
            require(drive(m,ss,slide,u),'drag')
            require(m.ForceRebuild3(True),'rebuild')
            y=component_matrix(slide)[10]*1000
            count=raw(m,'rail_'+str(round(u)))
            errors=mate_errors(m)
            rows.append(dict(command=u,readback=y,contacts=count,mates=errors))
            dump('rail.json',dict(reopen_warning=w,poses=rows))
            require(abs(u-y)<.001 and not count and not errors,'rail test')
    finally:m.ActiveView.EnableGraphicsUpdate=True
