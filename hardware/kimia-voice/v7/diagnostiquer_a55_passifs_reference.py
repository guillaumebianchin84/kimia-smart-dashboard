"""A55 diagnostic: baseline A42 PR insertion, no geometry change."""
import json
from pathlib import Path
import etudier_a32_montage_cible as a
OUT=Path(__file__).parent/"audit_a55_passifs_reference"
OUT.mkdir(exist_ok=True)
def main():
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    r={"revision":"A55","source":"A42 untouched","paths":{}}
    for conservative in (False,True):
        for sign in (-1,1):
            pr=a.pr_model(sign,conservative)[0]
            offsets=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
            r["paths"][str((conservative,sign))]=a.path(pr,{"caisson":ca},offsets)
    (OUT/"AUDIT_A55.json").write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps(r),flush=True)
if __name__=="__main__":main()
