"""A36: localize the 0.05mm shell/chamber clearance, tolerance sensitivity.
No geometry changed; do not cut intentional seating surfaces blindly."""
import json
from pathlib import Path
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import measure,hit
OUT=Path(__file__).parent/"audit_a36_jeu_caisson"
OUT.mkdir(exist_ok=True)
def main():
 sh=a.load(a.HERE/"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step")
 ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
 r={"revision":"A36","nominal":measure(sh,ca),"tests":[],"liberation_impression":False}
 for d in (.1,.2,.3,.5):
  for axis in (0,1):
   for sign in (-1,1):
    v=[0.,0.,0.];v[axis]=sign*d
    q=ca.translate(tuple(v))
    common=sh.val().intersect(q.val())
    regions=[]
    for solid in common.Solids():
     b=solid.BoundingBox()
     if solid.Volume()>1e-6:regions.append({"volume_mm3":solid.Volume(),"bbox":[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]})
    row={"offset":v,"measure":measure(sh,q),"regions":regions}
    r["tests"].append(row)
    print(row,flush=True)
 (OUT/"AUDIT_A36.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
