"""A38 roof candidates on the actual A32 chamber. No overwrite.
A37 localized roof Z97.8 to shell Z97.85. Shift the entire upper
section, not merely shave the external face. The section includes
possible PR pocket details: verify interfaces; not a thickness proof.
"""
import json
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a38_toit_caisson"
OUT.mkdir(exist_ok=True)
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
    sh=a.load(a.HERE/"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model();v=a.v6;z=v.BODY_TOP+4.8
    obs={"coque":sh,"support":ret,"socle":ba,"HP":hp,"ESP":a.B(0,54.5,65,28,13,64),
         "XVF":a.zc(50.25,1.1,0,v.TOP_CENTER_Y,z)}
    for s in (-1,1):
        obs["PR_"+str(s)]=a.pr_model(s,True)[0]
        obs["prise_"+str(s)]=a.B(0,v.TOP_CENTER_Y+s*18,z-10,33,8,20).rotate((0,v.TOP_CENTER_Y+s*18,0),(0,v.TOP_CENTER_Y+s*18,1),90)
    # A19 nominal roof cap is 4mm, inside face at 93.8.
    # Split just below it, translate upper solid; overlapping wall bands
    # are fused. Check that the lower volume stays unchanged.
    split=93.7
    lo=ca.intersect(a.B(0,0,(split-10)/2,300,300,split+10))
    hi=ca.intersect(a.B(0,0,(120+split)/2,300,300,120-split))
    r={"revision":"A38","split_z":split,"old_gap":measure(sh,ca),"trials":[],"liberation_impression":False}
    for d in (.45,.75,1.0):
        trial=lo.union(hi.translate((0,0,-d)))
        row={"delta_z":d,"valid":valid(trial),"bbox":bbox(trial)}
        r["trials"].append(row)
        if not row["valid"]:continue
        row["interfaces"]={n:measure(trial,w) for n,w in obs.items()}
        row["joint_coverage"]=round(hit(joint,trial)/volume(joint.val()),6)
        row["solid_volume_change_mm3"]=round(volume(trial.val())-volume(ca.val()),5)
        row["path"] = a.path(trial,{"coque":sh,"support":ret},[(0,0,-d0) for d0 in [0,.25,.5,1,2,3,5,8,12,16,20,30,40,50,60,70,80,90,100]])
        row["perturbations"]=[]
        for axis in ((1,0,0),(0,1,0)):
            for deg in (-.25,.25,-.5,.5):
                c=(0,0,51.4);e=tuple(x+y for x,y in zip(c,axis))
                row["perturbations"].append({"axis":axis,"deg":deg,"collision":round(hit(sh,trial.rotate(c,e,deg)),6)})
        row["eligible_geometry_only"]=row["interfaces"]["coque"]["jeu_mm"]>=.49 and all(m["intersection_mm3"]<.001 for m in row["interfaces"].values()) and row["joint_coverage"]>.999 and row["path"]["ok"] and all(q["collision"]<.001 for q in row["perturbations"] if abs(q["deg"])==.25)
        if row["eligible_geometry_only"]:
            p=OUT/("A38_CAISSON_TOIT_"+str(d).replace(".","p")+"_ESSAI.step")
            cq.exporters.export(trial,str(p))
            a.load(p)
            cq.exporters.export(trial,str(p.with_suffix(".stl")))
            row["export"]=p.name
        (OUT/"AUDIT_A38.json").write_text(json.dumps(r,indent=2)+"\n")
        print("A38",d,row,flush=True)
    r["limitations"]=["candidate only; roof cross-section and air tightness not certified","PR fixation/upper pocket profile, local wall thickness and net air volume still to check","XVF edge gabarits not cleared by this roof study","BME not solved"]
    (OUT/"AUDIT_A38.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
