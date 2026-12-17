from pathlib import Path
import zipfile,re,uuid,json,subprocess,tempfile,sys,shutil
here=Path(__file__).resolve().parent
def make(layer):
    plate='P20-PLA-Precision-'+layer.replace('.','')
    out=here/(plate+'.3mf')
    with zipfile.ZipFile(here/'VR3-P20-PLA.3mf') as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dest:
        for fn in src.namelist():
            buf=src.read(fn)
            if fn.endswith('3dmodel.model'):
                buf=buf.replace(b'transform="1 0 0 0 1 0 0 0 1 174 157.25',b'transform="-1 0 0 0 -1 0 0 0 1 174 157.25')
            if fn.endswith('model_settings.config'):
                buf=buf.replace(b'VR3-P20-PLA',plate.encode())
            if fn.endswith('project_settings.config'):
                j=json.loads(buf)
                mods=dict(top_one_wall_type="not apply",layer_height=layer,top_shell_layers='21',bottom_shell_layers='21',resolution='0.006',seam_position='back',initial_layer_line_width='0.44',initial_layer_infill_line_width='0.44')
                for k,v in dict(initial_layer_speed=18,initial_layer_infill_speed=24,outer_wall_speed=24,inner_wall_speed=32,top_surface_speed=20,internal_solid_infill_speed=32,sparse_infill_speed=35,gap_infill_speed=25,default_acceleration=1500,outer_wall_acceleration=600,inner_wall_acceleration=1000,initial_layer_acceleration=400,top_surface_acceleration=600,travel_acceleration=5000,travel_speed=300).items():
                    assert isinstance(j[k],list)
                    mods[k]=[str(v)]*len(j[k])
                j.update(mods)
                j['different_settings_to_system'][0]=';'.join(sorted(set(j['different_settings_to_system'][0].split(';'))|set(mods)))
                buf=json.dumps(j,ensure_ascii=False,indent=2).encode()
            dest.writestr(fn,buf)
    stage=Path(tempfile.mkdtemp(prefix='P20-HQ-'))
    print(stage,flush=True)
    args=[r'C:\Program Files\Bambu Studio\bambu-studio.exe','--slice','1','--outputdir',str(stage),'--export-3mf',plate+'.gcode.3mf',str(out)]
    si=subprocess.STARTUPINFO()
    si.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow=0
    with (stage/'log').open('w') as f:r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,cwd=stage,startupinfo=si,timeout=200)
    print('exit',r.returncode,flush=True)
    if r.returncode:print((stage/'log').read_text(errors='replace')[-1200:]);raise RuntimeError()
    print((stage/'plate_1.gcode').read_text(errors='replace')[:420])

    g=(stage/'plate_1.gcode').read_text()
    print(set(re.findall('^; FEATURE: (.*)$',g,flags=re.M)))
    print(re.findall('^; (?:layer_height|seam_position|outer_wall_speed|inner_wall_speed|wall_generator|top_surface_speed|filament_map|initial_layer_speed|enable_support|wall_loops|resolution|elefant_foot_compensation|initial_layer_print_height|top_shell_layers) = (.*)$',g,re.M))
    print(json.loads((stage/'result.json').read_text())['sliced_plates'][0]['warning_message'])
    return stage,plate
if __name__=='__main__':
    for layer in sys.argv[1:]:make(layer)
