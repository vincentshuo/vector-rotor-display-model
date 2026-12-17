from pathlib import Path
import zipfile,re,uuid,json,subprocess,tempfile,sys
import numpy as np
here=Path(__file__).resolve().parent
stl=here/'VR3_P20_Click_PLA.stl'
template=here.parents[2]/'VR3-Colors-20261214/OrangePETG.3mf'
dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')])
tri=np.fromfile(stl,dtype=dtype,offset=84)['p']
assert np.allclose(np.ptp(tri.reshape(-1,3),axis=0),[28,24.5,3.4])
vs,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
mesh='<vertices>'+''.join('<vertex x="%.8g" y="%.8g" z="%.8g"/>'%tuple(v) for v in vs-[14,12.25,1.70000076])+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in idx.reshape(-1,3))+'</triangles>'
def make():
    plate='VR3-P20-PLA'
    locations=[(174,157.25)]
    n=1
    out=here/(plate+'.3mf')
    with zipfile.ZipFile(template) as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dest:
        for fn in src.namelist():
            buf=src.read(fn)
            if fn.endswith('object_1.model'):
                buf=re.sub('<vertices>.*?</triangles>',lambda _:mesh,buf.decode(),flags=re.S).encode()
            if fn.endswith('3dmodel.model'):
                s=buf.decode()
                row=re.search('<item objectid=.*?/>',s)[0]
                buf=s.replace(row,''.join(re.sub('p:UUID="[^"]+"','p:UUID="'+str(uuid.uuid4())+'"',row).replace('174.0 157.25',f'{x} {y}') for x,y in locations)).encode()
            if fn.endswith('model_settings.config'):
                s=buf.decode().replace('OrangePETG',plate).replace('VR3_P20_Click.stl',stl.name).replace('1044',str(len(tri))).replace('Auto For Flush','Manual')
                row=re.search('<model_instance>.*?</model_instance>',s)[0]
                buf=s.replace(row,''.join(row.replace('instance_id" value="0','instance_id" value="'+str(i)).replace('identify_id" value="21','identify_id" value="'+str(21+i)) for i in range(n))).encode()
            if fn.endswith('project_settings.config'):
                with zipfile.ZipFile(here.parents[2]/'VR3-Support-R2/Studio/OrangePLA-R2-Studio.3mf') as base:
                    j=json.loads(base.read('Metadata/project_settings.config'))
                j.update(filament_map_mode='Manual',filament_map=['2'],enable_support='0',wall_generator='arachne',wall_loops='6')
                j['different_settings_to_system'][0]+=';wall_generator'
                buf=json.dumps(j,ensure_ascii=False,indent=2).encode()
            dest.writestr(fn,buf)
    stage=Path(tempfile.mkdtemp(prefix='P05-M30-'))
    print(stage,flush=True)
    args=[r'C:\Program Files\Bambu Studio\bambu-studio.exe','--slice','1','--outputdir',str(stage),'--export-3mf',plate+'.gcode.3mf',str(out)]
    si=subprocess.STARTUPINFO()
    si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow=0
    with (stage/'log').open('w') as f:r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,cwd=stage,startupinfo=si,timeout=200)
    print('exit',r.returncode,flush=True)
    if r.returncode:print((stage/'log').read_text(errors='replace')[-1200:]);raise RuntimeError()
    print((stage/'plate_1.gcode').read_text(errors='replace')[:420])
    return stage,locations
if __name__=='__main__':
    from audit import check
    stage,_=make()
    check(stage,0)
