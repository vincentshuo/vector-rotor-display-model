"""Validate the V2 handoff files and write byte-checked archives."""
from pathlib import Path
import hashlib,json,zipfile
from collections import Counter
import numpy as np
from export_stls import dtype,ROOT

cad=ROOT/'cad'
factory=ROOT/'manufacturing'
def load(p):
    return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def make(target,items,notes=None):
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(items):
            archive.write(f,f.name)
        if notes:
            archive.writestr('PRINT.txt',notes.encode('utf-8-sig'))
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for f in items:
            assert archive.read(f.name)==f.read_bytes()
    print(target.name,target.stat().st_size,sha(target))

def main():
    pack=load(cad/'assemblies'/'pack-result.json')
    delivered=load(cad/'assemblies'/'pack-reopen.json')
    assert delivered['status']=='pass' and delivered['warnings']==delivered['second_open_warning']==0
    assert len(pack['outputs'])==27 and not any(pack['status_codes'])
    files=list((cad/'pack_and_go').iterdir())
    assert len(files)==27
    assert all(sha(cad/'pack_and_go'/Path(row['path']).name)==row['sha256'] for row in pack['outputs'])
    make(cad/'VRQ_V2_Pack_and_Go.zip',files)
    bom=delivered['bom']
    assert sum(bom.values())==110
    mesh=factory/'mesh-audit.json'
    rows=load(mesh)
    assert len(rows)==13 and all(r['passed'] and not r['bad_edges'] and not r['degenerate'] for r in rows)
    items=sorted((factory/'stl_full').glob('*.stl'))
    assert len(items)==13
    notes=['VR-QUAD v2   /   展示模型  ·  13 种 30 件',
        '按 mm 原比例打印，保留文件中已设定的朝向。0.4 mm 喷嘴，先做单件装配试验。',
        'P08A/B 桨叶贴床极少，请在桨叶与桨毂下布置支撑，勿直接无支撑送印。',
        'P02 底甲离床 3.5 mm，P13 柱身侧躺离床 9 mm，需要托住悬空面。',
        'P05 注意定位键与法兰悬空肩面，P14 环口朝下，检查双耳斜撑。请勿自动缩放。',
        'A 陶瓷哑光白   B 黑曜石   C 信号橙。刻度和指针另用漆笔上色。','']
    totals=Counter()
    surface=Counter()
    for item in items:
        code=item.stem.split('_')[1]
        count=bom[item.stem+'.SLDPRT']
        color='A' if code in ('P02','P03','P14') else 'C' if code in ('P04','P09') else 'B'
        notes.append(f'{color}   {count} 件   {item.name}')
        totals[color]+=count
        a,b,c=np.fromfile(item,dtype=dtype,offset=84)['p'].astype(float).transpose(1,0,2)
        surface[color]+=float(np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/2)*count
    assert sum(totals.values())==30
    # A conservative allowance for seven recess floors and the pointer per station.
    color_data={'counts':totals,'area_mm2_without_hand_paint':surface,
        'orange_area_fraction_upper_bound':(surface['C']+4*80)/sum(surface.values())}
    assert color_data['orange_area_fraction_upper_bound']<.05
    (factory/'palette-audit.json').write_text(json.dumps(color_data,indent=2),encoding='utf8')
    make(factory/'VRQ_V2_full.zip',items+[mesh],'\r\n'.join(notes))
    print(color_data)
if __name__=='__main__':main()
