from build_showcase import *
from check_full_motion import mate_errors,checked_poses,check_spin,interference_at
from smoke_tilt import open_checked
from sw_delivery import pack_and_go
from pathlib import Path
import sys
from collections import Counter
DEST=MAIN.parent.parent/'pack_and_go'
def record(file,data):
    (ASSEMBLIES/file).write_text(json.dumps(data,indent=2,default=str),encoding='utf8')

import tempfile,comtypes.client,comtypes.gen,sw_delivery
cache=Path(tempfile.gettempdir())/'vrq-types'
cache.mkdir(exist_ok=True)
for src in Path(comtypes.client.gen_dir).glob('*83A33D31*34_0.py'):
    raw=src.read_bytes()
    print(raw[:80])
    (cache/src.name).write_text(raw.decode('utf8').replace('coding: mbcs','coding: utf-8'),encoding='utf8')
comtypes.gen.__path__.insert(0,str(cache))
comtypes.client.gen_dir=str(cache)
sw_delivery._comtypes_module()
def pack():
    with SolidWorksSession(version=2026,max_documents=42) as ss:
        require(not ss._documents(),'Existing documents')
        m,warning=open_checked(ss,MAIN,allow_needs_regen=True)
        print('source warning',warning)
        require(m.ForceRebuild3(False) and not mate_errors(m),'source rebuild')
        m.ShowNamedView2("",7)
        m.ViewZoomtofit2()
        require(ss.save(m),'save rebuild')
        ss.close(m)
        require(not ss._documents(),'source documents still open')
        m,w=open_checked(ss,MAIN,allow_needs_regen=True)
        print('source after rebuild',w)
        DEST.mkdir(exist_ok=True)
        require(not list(DEST.glob('*.SLD*')),'pack destination already used')
        r=sw_delivery._comtypes_pack_and_go_impl(str(MAIN),DEST,{},include_drawings=False,flatten=True,
             include_toolbox_components=True,include_suppressed=False,include_simulation_results=False,
             expected_pid=com(ss.sw,"GetProcessID"))
        record('pack-result.json',r)
        print(str(r)[:650],list(r.keys()))
        ss.close(m)
        print('remaining',len(ss._documents()))
        print('packed',len(list(DEST.glob("*.SLD*"))))
if __name__=='__main__' and 'pack' in sys.argv:
    pack()

def verify():
    with SolidWorksSession(version=2026,max_documents=42) as ss:
        require(not ss._documents(),'Open documents before verification')
        m,w=open_checked(ss,DEST/MAIN.name)
        report={'initial_documents':0,'errors':0,'warnings':w,'documents':{},'equations':{}}
        for d in ss._documents():
            p=Path(com(d,'GetPathName'))
            require(p.parent==DEST and p.exists(),str(p))
            report['documents'][p.name]=com(d.Extension,'NeedsRebuild2')
            if p.name.startswith('VRQ_P'):
                eq=com(d,'GetEquationMgr')
                require(eq.LinkToFile and Path(eq.FilePath)==DEST/'equations.txt',str(p))
                report['equations'][p.name]=eq.FilePath
        require(len(report['documents'])==26 and len(report['equations'])==13 and not any(report['documents'].values()),str(report['documents']))
        leaf=Counter()
        for c in m.GetComponents(False):
            p=Path(com(c,'GetPathName'))
            require(p.parent==DEST and com(c,'GetModelDoc2') is not None, c.Name2)
            if p.suffix.upper()=='.SLDPRT':
                leaf[p.name]+=1
        require(leaf==json.loads((ASSEMBLIES/'initial-assembly-results.json').read_text())['leaf_bom'],'leaf BOM')
        report['bom']=leaf
        require(m.ForceRebuild3(False),'rebuild')
        for d in ss._documents():
            if com(d,'GetType')==2:
                require(not mate_errors(d),str(mate_errors(d)))
        stations=controls(m)
        utility=com(ss.sw,'GetMathUtility')
        report['study_names']=call(get_motion_study_manager(m),'GetMotionStudyNames')
        require(STUDY_NAME in report['study_names'],'study')
        require(m.ShowExploded2(True,EXPLODE_NAME),'expand')
        report['steps']=com(m.ConfigurationManager.ActiveConfiguration,'GetNumberOfExplodeSteps')
        require(report['steps']==22,'steps')
        for arm,pod,*_ in stations.values():
            require(abs(math.dist(component_matrix(pod)[9:12],(0,0,0))-.099)<.0001,pod.Name2)
        require(m.ShowExploded2(False,EXPLODE_NAME),'fold')
        print('loaded',sum(leaf.values()),'steps',report['steps'],flush=True)
        try:
            ss.sw.CommandInProgress=True
            m.ActiveView.EnableGraphicsUpdate=False
            report['spin']=check_spin(m,utility,controls(m))
            report['poses']=checked_poses(m,utility,stations)
        finally:
            ss.sw.CommandInProgress=False
            m.ActiveView.EnableGraphicsUpdate=True
        require(all(r['interference']['structural_count']==0 and not r['mate_errors'] and r['interference']['raw_count']==4
                    for r in report['poses'].values()),'structural contacts or mate errors')
        ss.close(m)
        require(not ss._documents(),'docs remaining')
        model,w=open_checked(ss,DEST/MAIN.name)
        report['second_open_warning']=w
        report['status']='pass'
        record('pack-reopen.json',report)
        print('passed')
if __name__=='__main__' and 'verify' in sys.argv:
    verify()
