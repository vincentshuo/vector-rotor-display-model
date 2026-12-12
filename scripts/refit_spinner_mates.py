"""Apply bearing and shoulder mates to the four rotating spinner retainers."""
from build_full_assembly import MAIN, PODS, mate_spinner, mate_errors, require, com
from check_full_motion import controls, check_spin, interference_at
from sw_session import SolidWorksSession


def run():
    with SolidWorksSession(version=2026,max_documents=42) as session:
        model=session.open(MAIN,silent=True)
        require(model.ForceRebuild3(False),"Cannot rebuild baseline assembly")
        stations=controls(model)
        for label,*_ in PODS:
            name=f"{label} spinner locked to propeller hub"
            originals=com(model,"FeatureByName",name)
            if originals is not None:
                require(originals.Select2(False,0) and model.Extension.DeleteSelection2(0),f"Cannot replace {name}")
                model.ClearSelection2(True)
                mate_spinner(model,label,*stations[label][2:])
        require(model.ForceRebuild3(False) and not mate_errors(model),"Reported spinner mate error")
        result=interference_at(model)
        require(result["structural_count"]==0 and len(result["retention_fits"])==4,str(result))
        check_spin(model,com(session.sw,"GetMathUtility"),stations)
        require(session.save(model),"Cannot save the spinner mate change")


if __name__=="__main__":
    run()

