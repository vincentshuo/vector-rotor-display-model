"""Prototype only. Reopen exact parts; restore SW STL preferences on exit."""
from assembly import *
from export_stls import inspect as check_mesh,dtype
import numpy as np
from zipfile import ZipFile,ZIP_DEFLATED
OUTPUT=V/'trial'
UP={15:'-Z',16:'+Z',17:'-X',18:'+Y',19:'-Y',20:'+Y'}
def mesh(ss,m,k,ref,temp):
    name=path(k).stem+'.stl'
    raw=temp/name
    old=ss.sw.GetUserPreferenceIntegerValue(78)
    translate=ss.sw.GetUserPreferenceToggle(71)
    prev={i:ss.sw.GetUserPreferenceDoubleValue(i) for i in (2,3)}
    try:
        ss.sw.SetUserPreferenceToggle(71,True)
        ss.sw.SetUserPreferenceIntegerValue(78,3)
        ss.sw.SetUserPreferenceDoubleValue(2,0.000006)
        ss.sw.SetUserPreferenceDoubleValue(3,0.05235987756)
        require(ss.export(m,raw),name)
    finally:
        ss.sw.SetUserPreferenceToggle(71,translate)
        for i,v in prev.items():ss.sw.SetUserPreferenceDoubleValue(i,v)
        ss.sw.SetUserPreferenceIntegerValue(78,old)
    data=raw.read_bytes()
    faces=np.frombuffer(data,dtype=dtype,offset=84).copy()
    require(len(faces)==int.from_bytes(data[80:84],'little'),'binary length')
    order,sign={'+Z':([0,1,2],[1,1,1]),'-Z':([0,1,2],[1,-1,-1]),'-X':([1,2,0],[1,-1,-1]),
                '+Y':([0,2,1],[1,-1,1]),'-Y':([0,2,1],[1,1,-1])}[UP[k]]
    for key in ('n','p'):faces[key]=faces[key][...,order]*sign
    faces['p']-=faces['p'].min(axis=(0,1))
    dest=OUTPUT/name
    dest.write_bytes(data[:84]+faces.tobytes())
    audit=check_mesh(dest,UP[k],ref)
    audit['quantity']=4 if k<=17 else 1
    print(audit,flush=True)
    return audit

def reopen(ss,p):
    from win32com.client import dynamic
    app=dynamic.Dispatch(ss.sw._oleobj_)
    app._FlagAsMethod("OpenDoc6")
    errors,warnings=[VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0) for _ in range(2)]
    m=app.OpenDoc6(str(p),1 if p.suffix.upper()=='.SLDPRT' else 2,1|2|16|64,"",errors,warnings)
    if m is not None:ss._remember(m)
    require(m is not None and not errors.value and warnings.value in (0,32),f'{p}: {errors.value} {warnings.value}')
    return m,warnings.value

def audit():
    OUTPUT.mkdir(exist_ok=True)
    rows=[]
    with session() as ss,tempfile.TemporaryDirectory() as d:
        for k in NAMES:
            m,w=reopen(ss,path(k))
            try:
                q=review_part(m,k)
                q['reopen_warning']=w
                dump(path(k).stem+'.json',q)
                require(q['status']=='pass','inspect '+path(k).name)
                if k in UP:rows.append(mesh(ss,m,k,q['volume_mm3'],Path(d)))
            finally:ss.close(m)
    dump('mesh-audit.json',rows)
    require(len(rows)==6 and all(i['passed'] for i in rows),'mesh')
    with ZipFile(V/'VR3_trial_only.zip','w',compression=ZIP_DEFLATED) as z:
        for f in [AUD/'mesh-audit.json',*(OUTPUT/i['file'] for i in rows)]:z.write(f,f.name)
    with ZipFile(V/'VR3_trial_only.zip') as z:require(z.testzip() is None,'zip')
def review():
    work=Path(tempfile.mkdtemp(prefix='VR3-review-'))
    print('previews',work,flush=True)
    refresh='refresh' in sys.argv
    results=json.loads((AUD/'review.json').read_text(encoding='utf8')) if refresh else {}
    targets=[path(18),path(19),SLIDE,BENCH,STAGE,FULL] if refresh else [*map(path,NAMES),JIG,*PODS3.values(),SLIDE,BENCH,STAGE,FULL]
    with session() as ss:
        for p in targets:
            if not p.exists():continue
            m,w=reopen(ss,p)
            try:
                require(m.ForceRebuild3(False),'rebuild')
                report,_=run_review(m,work,basename=p.stem,views=['isometric','front','top','right'],expected_outputs=[str(p)])
                results[p.name]=dict(reopen_warning=w,evaluation=report['evaluation'],checks=report['checks'])
                if report['interference'] is not None:
                    ir=report['interference']
                    dump(p.stem+'.json',ir)
                    if p==FULL:dump('full-neutral.json',ir)
                dump('review.json',results)
                print(p.name,w,report['evaluation']['status'],flush=True)
            finally:ss.close(m)
if __name__=='__main__':
    if 'review' in sys.argv:review()
    else:audit()
