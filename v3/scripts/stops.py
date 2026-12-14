"""Negative controls on the virtual, read-only model only. Never overtravel hardware."""
from trial import *
def verify():
    with session() as ss:
        m,w=reopen(ss,FULL)
        require(m.ForceRebuild3(False),'rebuild')
        slide,g=locate(m)
        m.ActiveView.EnableGraphicsUpdate=False
        rows=[]
        try:
            for cmd in [0,-9.4,-9.5,0,9.4,9.5,0]:
                require(drive(m,ss,slide,cmd,virtual_stop_probe=True),'drag')
                require(m.ForceRebuild3(True),'rebuild')
                y=component_matrix(slide)[10]*1000
                ir=interference_at(m)
                hits=[]
                for item in ir['structural_items']:
                    pair={Path(c['path']).stem for c in item['components']}
                    if pair!={path(19).stem,path(20).stem}:
                        hits.append((sorted(pair),item['volume_mm3']))
                print('negative control',cmd,y,hits,flush=True)
                rows.append(dict(u=cmd,readback=y,contacts=hits,raw=ir))
                dump('stop-probe.json',rows)
                require(abs(y-cmd)<.001 and not mate_errors(m) and len(ir['retention_fits'])==4,'motion')
                if abs(cmd)<=9.4:require(not hits,'premature stop')
                else:
                    required={path(18).stem,P12 if cmd<0 else path(19).stem}
                    require(hits and all(set(a)==required for a,b in hits),'stop pair')
                    if cmd<0:require(abs(sum(v for _,v in hits)-6.2)<.005,'stop face area')
        finally:m.ActiveView.EnableGraphicsUpdate=True
if __name__=='__main__':verify()
