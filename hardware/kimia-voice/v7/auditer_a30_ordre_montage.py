"""A30 - ordre de montage réel et contrôles sur pièces A29.
Pas d'optimisation acoustique; aucun fichier de conception antérieur écrasé.
Les gabarits incomplets ne sont jamais assimilés à une validation physique.
"""
from pathlib import Path
import math,json
import cadquery as cq
import etude_a22_allonger_arriere_esp as a22
from auditer_a27_assemblage import read,valid,hit,measure,bbox,volume,FILES
a1,a19,v6=a22.a1,a22.a19,a22.v6
HERE=Path(__file__).parent
OUT=HERE/"audit_a30_ordre_montage"
OUT.mkdir(exist_ok=True)
def load(p):
    q=cq.importers.importStep(str(p))
    assert valid(q),p
    return q
def zc(r,h,x,y,z):return v6.cylinder(r,h,x,y,z)
def yc(r,h,x,y,z):return v6.axis_y_cylinder(r,h,x,y,z)
def xc(r,h,x,y,z):return a1.xcyl(r,h,x,y,z)
def check(moving,obstacles):
    return {n:round(hit(moving,q),5) for n,q in obstacles.items()}
def sweep_z(label,moving,obstacles,positions):
    # A sampled translational path; not a continuous clearance guarantee.
    rows=[]
    for d in positions:
        q=moving.translate((0,0,-d))
        rows.append({"descente_mm":d,"intersections_mm3":check(q,obstacles)})
    maxima={n:max(x["intersections_mm3"][n] for x in rows) for n in obstacles}
    result={"etape":label,"positions":rows,"maximum_mm3":maxima,
            "passe_aux_positions_testees":max(maxima.values(),default=0)<.001}
    print("A30",label,maxima,flush=True)
    return result
def swept_y(label,moving,obstacles,positions):
    rows=[{"decalage_y_mm":d,"intersections_mm3":check(moving.translate((0,d,0)),obstacles)} for d in positions]
    maxima={n:max(x["intersections_mm3"][n] for x in rows) for n in obstacles}
    return {"etape":label,"positions":rows,"maximum_mm3":maxima,
            "passe_aux_positions_testees":max(maxima.values(),default=0)<.001}
def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    sh=read(FILES["coque"]);ret=read(FILES["support_ecran"])
    ca=load(HERE/"audit_a29_montage/A29_CAISSON_DEGAGEMENT_MONTAGE_ESSAI.step")
    ba=load(HERE/"audit_a29_montage/A29_SOCLE_LEVRE_DEGAGEE_ESSAI.step")
    hp,prs,_,_,_,_=a1.envelopes()
    esp=a1.B(0.,54.5,65.,28.,13.,64.)
    z=v6.BODY_TOP+4.8
    xv=zc(50.25,1.1,0.,v6.TOP_CENTER_Y,z)
    plugs=[a1.B(0.,v6.TOP_CENTER_Y+s*18.,z-10.,33.,8.,20.).rotate((0,v6.TOP_CENTER_Y+s*18.,0),(0,v6.TOP_CENTER_Y+s*18.,1),90) for s in (-1,1)]
    # Independently measured component envelope. Actual axial transitions
    # are unknown: these probes are conservative sensitivity tests.
    hp_plate=a1.B(0.,a1.HP_Y,-1.5,70.,70.,1.)
    hp_cyl=zc(34.5,5.,0.,a1.HP_Y,-1.)
    hp_magnet=zc(29.5,37.5,0.,a1.HP_Y,4.)
    # screen: actual glass and conservative solid board envelope;
    # small lower arc has no 2mm setback. Assumed seating depth is explicit.
    y0=v6.FRONT_Y+.4
    glass=yc(27.5,1.,0,y0,v6.SCREEN_Z)
    pcb_round=yc(25.5,3.2,0,y0+1.,v6.SCREEN_Z)
    lower=yc(27.5,3.2,0,y0+1.,v6.SCREEN_Z).intersect(
          a1.B(0.,y0+2.6,v6.SCREEN_Z-22.,29.5,3.2,20.))
    pcb=pcb_round.union(lower)
    screen=cq.Compound.makeCompound([glass.val(),pcb.val()])
    screen_wp=cq.Workplane("XY").newObject([screen])
    r={"revision":"A30","source":"A26 coque + A29 caisson et socle",
       "liberation_impression":False,"etapes":[],"interfaces":{},
       "mesures_reelles":"main:hardware/kimia-voice/v6/PLAN_MONTAGE_V6.md"}
    # Install top board FIRST while shell is empty. Nominal disk must
    # clear bottom bosses and internal screen supports before reaching seat.
    r["etapes"].append(sweep_z("1_XVF_PCB_nu_par_dessous",xv,{"coque":sh},
      sorted(set([0.,.5,1.,2.,3.,5.,8.,10.]+list(range(12,108,3))))))
    # Test edge protrusions as a worst-case ring. A failure only means that
    # exact angular footprints need to be used, not that board cannot fit.
    ring=zc(54.25,1.1,0.,v6.TOP_CENTER_Y,z)
    r["etapes"].append(sweep_z("1b_XVF_enveloppe_extreme_connecteurs_peripheriques",ring,{"coque":sh},
      (0,1,3,6,10,20,30,40,50,60,70,80,90,100,105)))
    # ESP fitted in shell before chamber. Check path along final rear line,
    # not assuming that the two clips alone hold the board against gravity.
    r["etapes"].append(sweep_z("2_ESP_par_dessous",esp,{"coque":sh,"XVF_PCB":xv},
      sorted(set([0.,.5,1.,2.,3.,5.,8.,10.]+list(range(12,102,3))))))
    # screen from the exterior, support from below, with offset trial to
    # avoid the front lower bosses. Actual flex and screws not in proxies.
    r["etapes"].append(swept_y("3_ecran_depuis_facade",screen_wp,{"coque":sh},
      (-15,-10,-6,-4,-3,-2,-1,-.5,0)))
    r["etapes"].append(sweep_z("3b_support_ecran_par_dessous",ret,{"coque":sh,"XVF":xv},
      (0,.5,1,2,3,5,8,10,15,20,30,40,50,60,70,80,90)))
    # Caisson enters with radiators already screwed on. Keep the two
    # radiators separate from caisson: interface overlaps logged explicitly.
    obs={"coque":sh,"support_ecran":ret,"ESP":esp,"XVF_PCB":xv,
         "prise_XVF_1":plugs[0],"prise_XVF_2":plugs[1]}
    steps=sorted(set([0.,.5,1.,2.,3.,5.,7.,9.,11.,13.,15.,17.,19.]+list(range(20,104,3))))
    r["etapes"].append(sweep_z("4_caisson_A29",ca,obs,steps))
    for name,q in zip(("PR_gauche","PR_droit"),prs):
        r["etapes"].append(sweep_z("4_"+name+"_sur_caisson",q,obs,steps))
    # HP mounted in base from underside; test plausible measured body
    # sections separately rather than hiding overlap in old proxy.
    r["interfaces"]["HP_ouverture_socle"]={
      "plate_70x70x1":measure(hp_plate,ba),
      "diametre_69_sur_5mm_hypothese":measure(hp_cyl,ba),
      "aimant_59_hypothese":measure(hp_magnet,ba),
      "HP_proxy_historique":measure(hp,ba)}
    r["interfaces"]["HP_PR"]={n:measure(hp,q) for n,q in zip(("gauche","droit"),prs)}
    r["interfaces"]["HP_caisson"]=measure(hp,ca)
    r["interfaces"]["PR_caisson"]={n:measure(ca,q) for n,q in zip(("gauche","droit"),prs)}
    r["etapes"].append(sweep_z("5_socle_A29",ba,{"coque":sh,"caisson":ca},
      (0,.25,.5,1,2,3,5,10,15)))
    r["etapes"].append(sweep_z("5b_HP_sur_socle",hp,{"caisson":ca,"coque":sh,"PR_gauche":prs[0],"PR_droit":prs[1]},
      (0,.5,1,2,3,5,8,10,15,20,30,40,50)))
    joint=load(HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    under=joint.translate((0,0,-.5))
    r["interfaces"]["joint_A27_sur_A29"]={"portee_socle":round(hit(under,ba)/volume(under.val()),6),
      "portee_caisson":round(hit(joint,ca)/volume(joint.val()),6),
      "etancheite_physique":False}
    r["ordre_propose"]=["poser XVF puis connecter ses faisceaux indépendants",
      "poser ESP et fixer faisceaux","insérer écran de l'extérieur et support par dessous",
      "fixer les deux PR sur le caisson, préparer fil HP et joint",
      "insérer caisson équipé par dessous","fixer caisson et socle puis six vis coque",
      "contrôler accès HP, BME, câble et démontage inverse"]
    r["limites"]=["gabarits partiels, positions angulaires prises et boutons à confirmer",
      "profil axial HP, forme exacte PR, course des membranes et nappe non établis",
      "aucun test physique ou slicer ; aucune correction automatique sur résultats incertains"]
    (OUT/"AUDIT_A30.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    summary={x["etape"]:x["maximum_mm3"] for x in r["etapes"]}
    (OUT/"RESULTATS_A30.md").write_text("# A30 - ordre de montage\n\n"+ "\n".join(f"- {k}: {v}" for k,v in summary.items())+"\n\n**Pas de libération impression.**\n",encoding="utf-8")
    print("A30 INTERFACES",json.dumps(r["interfaces"],ensure_ascii=False),flush=True)
if __name__=="__main__":main()
