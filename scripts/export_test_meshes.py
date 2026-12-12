from export_stls import *
from verify_joint import JOINT,STLS
import shutil
from smoke_tilt import com
with SolidWorksSession(version=2026,max_documents=42) as ss, tempfile.TemporaryDirectory() as temp:
    p=JOINT/'VRQ_P05_Arm_Stub.SLDPRT'
    m=ss.open(p,silent=True,read_only=True)
    raw=Path(temp)/'native.stl'
    old=ss.sw.GetUserPreferenceIntegerValue(78)
    prev={i:ss.sw.GetUserPreferenceDoubleValue(i) for i in (2,3)}
    try:
        ss.sw.SetUserPreferenceIntegerValue(78,3)
        ss.sw.SetUserPreferenceDoubleValue(2,0.000006)
        ss.sw.SetUserPreferenceDoubleValue(3,0.05235987756)
        require(ss.export(m,raw),p.name)
    finally:
        for k,v in prev.items():
            ss.sw.SetUserPreferenceDoubleValue(k,v)
        ss.sw.SetUserPreferenceIntegerValue(78,old)
    vol=com(m.Extension,'CreateMassProperty').Volume*1e9
    ss.close(m)
    stub=Path(temp)/(p.stem+'.stl')
    orient(raw,stub,'+X')
    first=inspect(stub,'+X',vol)
    second=next(r for r in json.loads((out.parent/'mesh-audit.json').read_text()) if 'P06' in r['file'])
    print(first,second)
    assert first['passed'] and second['passed']
    shutil.copyfile(stub,STLS/stub.name)
    shutil.copyfile(out/second['file'],STLS/second['file'])
    (JOINT/'stl-test-results.json').write_text(json.dumps([first,second],indent=2),encoding='utf8')
