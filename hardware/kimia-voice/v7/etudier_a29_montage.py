"""A29 - dégagement d'emboîtement, candidat uniquement.
Conserve coque et composants A26. Mesures/exports séparés, sans libération impression.
"""
from pathlib import Path
import math,json
import cadquery as cq
from shapely.geometry import Point,LineString
from shapely.ops import unary_union,nearest_points
import etude_a22_allonger_arriere_esp as a22
from auditer_a27_assemblage import read,valid,hit,measure,bbox,volume,FILES
a1,a19,v6=a22.a1,a22.a19,a22.v6
OUT=Path(__file__).parent/"audit_a29_montage"
OUT.mkdir(exist_ok=True)
def zc(r,h,x,y,z):return v6.cylinder(r,h,x,y,z)
def export(name,w):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    q=cq.importers.importStep(str(p))
    if not valid(q):return False
    cq.exporters.export(q,str(OUT/(name+".stl")))
    return True
def screw_profile(x,y,r):
    c=Point(x,y)
    f=nearest_points(c,v6.PROFILE.boundary)[1]
    dx,dy=f.x-x,f.y-y
    d=math.hypot(dx,dy)
    tip=(f.x+dx/d*2,f.y+dy/d*2)
    web=LineString([(x,y),tip]).buffer(3.25,cap_style=1,resolution=16)
    return c.buffer(r,32).union(web.intersection(v6.PROFILE))
def scan(ca,sh,ret):
    # Straight withdrawal: sample every 2 mm, denser near engaged bosses.
    # This is not a continuous swept-volume proof nor an FDM test.
    out=[]
    for d in sorted(set([0.,.25,.5,1.,3.,5.,7.,9.,11.,13.,15.,17.,19.]+list(range(0,104,2)))):
        q=ca.translate((0,0,-d))
        v=hit(q,sh);s=hit(q,ret)
        out.append({"descente_mm":d,"coque_mm3":round(v,5),"support_ecran_mm3":round(s,5)})
    return {"positions":out,"max_coque_mm3":max(q["coque_mm3"] for q in out),
            "max_support_ecran_mm3":max(q["support_ecran_mm3"] for q in out)}
def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    sh,ba,ca,ret=[read(FILES[n]) for n in ("coque","socle","caisson","support_ecran")]
    _,air,esp=a19.chamber(0.,54.5,65.)
    hp,prs,_,_,_,_=a1.envelopes()
    z=v6.BODY_TOP+4.8
    plugs=[a1.B(0.,v6.TOP_CENTER_Y+side*18.,z-10.,33.,8.,20.).rotate((0,v6.TOP_CENTER_Y+side*18.,0),(0,v6.TOP_CENTER_Y+side*18.,1),90) for side in (-1,1)]
    comp={"HP_proxy":hp,"PR_gauche":prs[0],"PR_droit":prs[1],"ESP":esp,
          "XVF_prise_1":plugs[0],"XVF_prise_2":plugs[1]}
    before={n:hit(ca,q) for n,q in comp.items()}
    report={"revision":"A29","liberation_impression":False,"coque_A26_inchangee":True,
      "baseline":scan(ca,sh,ret),"candidats":[],"selection":None,"socle":[]}
    print("A29 BASE",json.dumps({k:v for k,v in report["baseline"].items() if k!="positions"}),flush=True)
    selected=ca
    if max(report["baseline"]["max_coque_mm3"],report["baseline"]["max_support_ecran_mm3"])>.001:
        rear=[(x,y,4.8) for x,y in a1.SCREWS[2:]]
        all_axes=[(x,y,4.8) for x,y in a1.SCREWS]+[(-55.,-10.,4.2),(55.,-10.,4.2)]
        for label,axes in (("arriere",rear),("six_axes",all_axes)):
            if report["selection"]:break
            for clearance in (.5,.8):
                # Full-height relief of the swept lower mounting bosses.
                # Reinforce on cavity side before cutting, keeping nominal
                # 3.2mm radial separation from original air locally.
                p=unary_union([screw_profile(*q).buffer(clearance) for q in axes])
                guard=a1.solid(p,5.,94.)
                liner_zone=a1.solid(p.buffer(3.2),5.,94.)
                liner=air.intersect(liner_zone)
                trial=ca.union(liner).cut(guard)
                row={"zone":label,"jeu_nominal_mm":clearance,
                   "valid":valid(trial),"bbox":bbox(trial),
                   "gabarits":{n:measure(trial,q) for n,q in comp.items()},
                   "perte_air_proxy_ml":round(hit(air,trial)/1000.,4),
                   "recouvrement_air_initial_proxy_ml":round(hit(air,ca)/1000.,4)}
                if row["valid"]:
                    row["trajet"]=scan(trial,sh,ret)
                    row["candidat"]=max(row["trajet"]["max_coque_mm3"],row["trajet"]["max_support_ecran_mm3"])<.001 and all(row["gabarits"][n]["intersection_mm3"]<=before[n]+.001 for n in comp)
                    # Ensure added liner remains within original air or caisson,
                    # and no new clashes. Physical leak and wall tests pending.
                    if row["candidat"]:
                        row["export"]=export("A29_CAISSON_DEGAGEMENT_MONTAGE_ESSAI",trial)
                        if row["export"]:
                            selected=trial;report["selection"]={"zone":label,"jeu_nominal_mm":clearance}
                report["candidats"].append(row)
                print("A29 CANDIDAT",label,clearance,row.get("candidat"),flush=True)
                if report["selection"]:break
    else:
        report["selection"]={"zone":"A26 sans modification","jeu_nominal_mm":None}
    # Correct only the locating lip around the four chamber bosses.
    # Preserve the bottom plane for the flat A27 gasket; independent export.
    screws=((41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965))
    for clearance in (.3,.5):
        trial=ba
        for x,y in screws:trial=trial.cut(zc(4.2+clearance,2.1,x,y,5.))
        row={"jeu_radial_mm":clearance,"valid":valid(trial),"bbox_conservee":bbox(trial)==bbox(ba),
             "caisson":measure(trial,selected),"coque":measure(trial,sh)}
        if row["valid"] and row["bbox_conservee"] and max(row["caisson"]["intersection_mm3"],row["coque"]["intersection_mm3"])<.001:
            row["export"]=export("A29_SOCLE_LEVRE_DEGAGEE_ESSAI",trial)
        report["socle"].append(row)
        if row.get("export"):break
    report["limites"]=["trajectoire échantillonnée caisson nu, sans passifs ni faisceaux",
      "renfort de paroi et perte de volume proxy, épaisseur réelle à contrôler",
      "joint A27 à revalider si contour modifié",
      "gabarits HP et PR non exacts, aucune validation impression",
      "l'assemblage de toutes les pièces reste à contrôler"]
    (OUT/"AUDIT_A29.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("A29 terminé",flush=True)
if __name__=="__main__":main()
