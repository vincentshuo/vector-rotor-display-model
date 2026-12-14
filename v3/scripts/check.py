"""Offline verification for the v3 prototype. Does not edit deliverables."""
import json,hashlib,re,sys
from pathlib import Path
from zipfile import ZipFile
v=Path(__file__).resolve().parents[1]
def report(stem):return json.loads((v/'audit'/f'{stem}.json').read_text(encoding='utf8'))
def check():
    for target in re.findall(r'\]\(([^)]+)\)',(v/'README.md').read_text(encoding='utf-8-sig')):
        assert (v/target).exists(),target
    bom=report('bom')
    assert sum(bom.values())==145 and sum(q for k,q in bom.items() if '_P' in k and 'HW' not in k)==45
    printed=list((v/'cad').glob('VR3_P*.SLDPRT'))
    assert len(printed)==6
    n=0
    for p in printed:
        r=report(p.stem)
        assert r['solid_bodies']==1 and r['status']=='pass' and r['reopen_warning']==0
        assert r['equations']['count']==15 and r['equations']['linked']
        assert all(not i['error'] and not i['warning'] for i in r['standard_features'])
        for sk in r['sketches']['sketches']:
            assert sk['status']=='pass' and not sk['fix_count']
            n+=1
    assert n==32
    meshes=report('mesh-audit')
    assert len(meshes)==6 and sum(i['quantity'] for i in meshes)==15
    with ZipFile(v/'VR3_trial_only.zip') as f:
        assert f.testzip() is None and len(f.namelist())==7
        assert json.loads(f.read('mesh-audit.json'))==meshes
        for row in meshes:
            assert row['passed'] and row['bad_edges']==row['degenerate']==0
            assert f.read(row['file'])==(v/'trial'/row['file']).read_bytes()
    data=report('motion')
    assert len(data['poses'])==8 and len(data['spin'])==3
    for readings in data['spin'].values():
        assert len(readings)==4 and all(abs(sum(i['steps_deg'])-360)<.001 for i in readings.values())
    for key in ('motion','sweep'):
        poses=report(key)['poses']
        if key=='sweep':assert len(poses)==143 and len({p['command'] for p in poses})==71
        for row in poses:
            assert row['drag'] and abs(row['mm']-row['command'])<.005 and row['max_error_deg']<.04
            assert not row['errors'] and not row['other_count']
            assert len(row['raw']['retention_fits'])==4
            if abs(row['command']) in (0,5*3**.5):assert row['raw']['raw_count']==4
        print(key,len(poses),'readbacks, max error',max(i['max_error_deg'] for i in poses))
    stops=report('stop-probe')
    assert [p['u'] for p in stops]==[0,-9.4,-9.5,0,9.4,9.5,0]
    for p in stops:
        assert bool(p['contacts'])==(abs(p['u'])>9.4)
    baseline=report('v2-regression')
    assert len(baseline['poses'])==21 and len(baseline['spin'])==4
    for p in baseline['poses'].values():
        assert not p['mate_errors'] and p['interference']['raw_count']==4 and p['interference']['structural_count']==0
    assert report('contact')['sweep']['max_error_mm3']<.002
    reviews=report('review')
    for f in (v/'cad').glob('VR3_*'):
        assert reviews[f.name]['evaluation']['status']==('warn' if f.stem in
             ('VR3_ASM_Synchronizer','VR3_TEST_Unlinked') else 'pass')
        if f.stem in ('VR3_ASM_Synchronizer','VR3_TEST_Unlinked'):
            ir=report(f.stem)
            assert ir['interference_count']==4 and all(
                sorted(c['name'][:7] for c in r['components'])==['VRQ_P08','VRQ_P09'] for r in ir['items'])
        c=reviews[f.name]['checks']
        assert all(c[k] for k in ['rebuild_succeeded','previews_not_blank','expected_outputs_exist','feature_errors_absent'])
    print('Local targets, BOM, parts, sketches, spin, trial archive and review checks verified.')
def manifest():
    target=v/'SHA256SUMS.txt'
    artifacts=sorted(p for p in v.rglob('*') if p.is_file() and p!=target and
                     not p.name.startswith('~$') and '__pycache__' not in p.parts and
                     p.name not in ('G0.csv','G4.csv'))
    rows=[hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(v).as_posix() for f in artifacts]
    if '--record' in sys.argv:
        target.write_text('\n'.join(rows)+'\n',encoding='utf8')
    if target.exists():
        assert target.read_text(encoding='utf8').splitlines()==rows,'manifest mismatch'
        print(len(rows),'hashes verified, mutable G0/G4 forms excluded')
if __name__=='__main__':
    check()
    manifest()
