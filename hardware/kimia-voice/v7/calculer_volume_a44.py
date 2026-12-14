"""A44 measurement only; no changes to A43 geometry.
Two methods: nominal acoustic air reference clipped by actual STEP,
and complement of chamber with virtual seals at mounting openings.
Volumes subtract conservative driver solid proxies, not vendor CAD.
"""
import json
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import volume,hit,bbox,valid
OUT=Path(__file__).parent/"audit_a44_volume"
OUT.mkdir(exist_ok=True)
def V(w):return volume(w.val())/1000.
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca0=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    _,air,_=a.a19.chamber(0.,54.5,65.)
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    occ=a.union([hp]+prs)
    # Shift nominal upper void by the same 0.75mm as the roof. Split the
    # air at Z89.5, below upper cap, overlap shifted portions.
    split=89.5
    lo=air.intersect(a.B(0,0,(split-10)/2,300,300,split+10))
    hi=air.intersect(a.B(0,0,(120+split)/2,300,300,120-split))
    air2=lo.union(hi.translate((0,0,-.75)))
    r={"revision":"A44","liberation_impression":False,"method_proxy":{},"method_sealed_complement":{}}
    def save(): (OUT/"VOLUME_A44.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    for n,w,nom in (("A32",ca0,air),("A43",ca,air2)):
        free=nom.cut(w)
        net=free.cut(occ)
        r["method_proxy"][n]={"gross_ml":round(V(free),4),"driver_displacement_ml":round(V(free)-V(net),4),"net_ml":round(V(net),4),"cavity_valid":bool(free.val().isValid()),"net_valid":bool(net.val().isValid())}
    save()
    # Independent extraction of actual bounded void. The large bottom
    # slab, two PR caps and wire bore plug are virtual measuring surfaces;
    # outside air is the largest connected region and is NOT counted.
    # PR face starts at +/-49.291; the seal spans throat at exterior plane.
    for n,w in (("A32",ca0),("A43",ca)):
        caps=[a.B(0,0,4.9,180,180,.2)]
        for s in (-1,1):
            caps.append(a.xc(28.,.4,a.a1.PR_X-.2 if s==1 else -a.a1.PR_X-.2,a.a1.PR_Y,a.a1.PR_Z))
        caps.append(a.v6.axis_y_cylinder(2.05,20.2,0,34.9,a.a19.Z_TOP-12))
        outer=a.B(0,0,52,200,200,130)
        domain=outer.cut(w)
        for q in caps:domain=domain.cut(q)
        solids=sorted(domain.solids().vals(),key=lambda s:s.Volume(),reverse=True)
        rows=[]
        for i,s in enumerate(solids):
            q=cq.Workplane("XY").newObject([s])
            row={"index":i,"gross_ml":round(V(q),4),"bbox":bbox(q),"overlap_nominal_air_ml":round(hit(q,air)/1000.,4)}
            if i>0:
                row["net_ml"]=round(V(q.cut(occ)),4)
            rows.append(row)
        candidate=[q for q in rows[1:] if q["overlap_nominal_air_ml"]>50]
        r["method_sealed_complement"][n]={"regions":rows,"main_cavity":max(candidate,key=lambda q:q["overlap_nominal_air_ml"]) if candidate else None,"status":"bounded cavity found" if candidate else "unsealed or disconnected; use proxy with caveat"}
        save()
    r["limitations"]=["speaker and passive radiator displacement approximated by conservative solid envelopes, including inward excursion reserve; true acoustic volume differs","nominal reference may omit additional small cavities","virtual wire seal and caps define measuring planes, not physical leak test","no geometry changes"]
    save();print(json.dumps(r,indent=2),flush=True)
if __name__=="__main__":main()
