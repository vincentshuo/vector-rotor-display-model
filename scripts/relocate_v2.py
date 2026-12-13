"""Exercise a disposable copy with the source equation table temporarily unavailable."""
from pathlib import Path
import shutil,tempfile,json
from build_showcase import *
from smoke_tilt import open_checked
from check_full_motion import mate_errors,interference_at
from hashlib import sha256

source=MAIN.parent.parent/'pack_and_go'
eq=source/'equations.txt'
reserved=source/'equations.v2-isolated'
assert eq.is_file() and not reserved.exists()
before=sha256(eq.read_bytes()).hexdigest()
with SolidWorksSession(version=2026,max_documents=42) as ss, tempfile.TemporaryDirectory(prefix='VRQ-V2-move-') as tmp:
    assert not ss._documents()
    folder=Path(tmp)
    assert len(list(source.iterdir()))==27
    for f in source.iterdir():
        shutil.copy2(f,folder/f.name)
    eq.rename(reserved)
    try:
        m,w=open_checked(ss,folder/MAIN.name)
        try:
            assert m.ForceRebuild3(False)
            report={'open_errors':0,'open_warnings':w,'rebuild':True,'documents':[], 'equations':[],
                    'mates':mate_errors(m),'interference':interference_at(m)}
            for d in ss._documents():
                p=Path(com(d,'GetPathName'))
                assert p.parent==folder,str(p)
                report['documents'].append(p.name)
                if p.name.startswith('VRQ_P'):
                    manager=com(d,'GetEquationMgr')
                    assert manager.LinkToFile and Path(manager.FilePath)==folder/'equations.txt',manager.FilePath
                    report['equations'].append(p.name)
            assert len(report['documents'])==26 and len(report['equations'])==13
            assert not report['mates'] and report['interference']['structural_count']==0
            report['status']='pass'
            (ASSEMBLIES/'isolated-rebuild.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print('Relocated 26 native documents and 13 equation links, 0 structural interference')
        finally:
            ss.close(m)
    finally:
        reserved.rename(eq)
        assert sha256(eq.read_bytes()).hexdigest()==before
