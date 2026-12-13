"""A26 - complements de montage sur les 3 STEP A26 DEJA generes.
Aucune regeneration de la coque A22. Etudes et preuves de collision.
Ne remplace un STEP A26 que si l'export et la reprise STEP passent.
"""
from pathlib import Path
import math,json
import cadquery as cq
from shapely.geometry import Point
import etude_a22_allonger_arriere_esp as a22

a1,a19,v6=a22.a1,a22.a19,a22.v6
BASE=Path(__file__).parent/"preview_a26_consolidation_FIXATIONS"
OUT=BASE/"complements"
OUT.mkdir(exist_ok=True)

def read(stem):
    w=cq.importers.importStep(str(BASE/(stem+".step")))
    assert w.val().isValid() and len(w.solids().vals())==1,(stem,"STEP invalide")
    return w
def volume(w): return w.val().Volume()
def hit(a,b): return round(volume(a.intersect(b)),3)
def dist(a,b): return 0. if hit(a,b)>.05 else round(a.val().distance(b.val()),3)
def valid(w): return w.val().isValid() and len(w.solids().vals())==1
def box(x,y,z,dx,dy,dz):return a1.B(x,y,z,dx,dy,dz)
def cyl(r,h,x,y,z):return v6.cylinder(r,h,x,y,z)
def export(name,w):
    if not valid(w): return False
    cq.exporters.export(w,str(OUT/(name+".step")))
    q=cq.importers.importStep(str(OUT/(name+".step")))
    if not valid(q):return False
    cq.exporters.export(w,str(OUT/(name+".stl")))
    return True

def main():
    a22.rebuild_profile(2.)
    sh=read("00_A26_COQUE_6VIS_XVF_MICROS_RAINURE")
    ba=read("00_A26_SOCLE_6VIS_HP_CORRIGE")
    ca=read("00_A26_CAISSON_4VIS_8PR")
    board=box(0,54.5,65,28,13,64)
    hp,prs,_,screen,_,_=a1.envelopes()
    log={
      "revision":"A26 / complements de fixation sans changement exterieur",
      "source_A26_STEPS_valides":True,
      "origine_A22_plus2_conservee":True,
      "complements":{},
      "aucune_validation_physique_finale":True
    }
    # Two top-hung narrow PCB catches. The 64mm vertical PCB leaves
    # only 0.65/0.85mm in Y; no thick cradle is permitted at the back.
    catches=[]
    for post_x,guide_x,zguide in [(17.0,15.3,91.0),(17.0,15.3,86.0),
                                  (18.0,15.3,91.0),(18.0,15.3,86.0),
                                  (19.0,15.3,91.0)]:
        units=[]
        for sign in (-1,1):
            post=cyl(2.15,8.8,sign*post_x,54.5,98.2)
            guide=box(sign*guide_x,54.5,zguide,1.5,3.,8.)
            # Bridge overlaps BOTH the guide top and roof post bottom.
            # A too-short bridge creates a disconnected second solid.
            guide_top=zguide+4.
            bridge_z=(guide_top+99.)/2.
            bridge_h=99.-guide_top+1.4
            bridge=box(sign*(post_x+guide_x)/2,54.5,bridge_z,
                       abs(post_x-guide_x)+4.2,3.8,bridge_h)
            units.append(post.union(bridge).union(guide))
        # No tool or component intersection; actual contact with roof
        # must fuse each guide into ONE valid solid with the shell.
        new=sh.union(units[0]).union(units[1])
        overlaps={
           "caisson_mm3":hit(units[0],ca)+hit(units[1],ca),
           "ESP_PCB_mm3":hit(units[0],board)+hit(units[1],board),
           "ecran_mm3":hit(units[0],screen)+hit(units[1],screen)}
        row=dict(post_x=post_x,guide_x=guide_x,zguide=zguide,
                 shell_valid=valid(new),collisions=overlaps,
                 on_roof_contact_mm3=hit(units[0],sh)+hit(units[1],sh),
                 clearance_board_mm=min(dist(units[0],board),dist(units[1],board)))
        row["candidate"]=valid(new) and min(row["on_roof_contact_mm3"],1)>0.1 and max(overlaps.values())<.05 and row["clearance_board_mm"]>=.3
        catches.append(row)
        if row["candidate"]:
            row["step_export_valide"]=export("05_A26_COQUE_SUPPORT_ESP_SUSPENDU_ESSAI",new)
            break
    log["complements"]["ESP32"]={
       "solution":"2 clips suspendus sous le toit sans empiéter sur l'entrefer 0,65mm",
       "essais":catches,
       "candidat_retenu":next((x for x in catches if x["candidate"]),None),
       "maintien_reel_en_translation_ou_vibration_teste":False,
       "rayon_courbure_cables_et_demontage_valides":False}
    print("A26C_ESP",json.dumps(log["complements"]["ESP32"],ensure_ascii=False),flush=True)

    # Real BME PCB 13.5x10.5; its straight plug grows the envelope to 19.
    # This alternative requires a right-angle/directed wire harness,
    # reducing vertical enclosure to a *hypothetical* 6mm.
    low=[]
    for dims in ((13.5,10.5,6.),(10.5,13.5,6.)):
      for x in (-49.,-43.,43.,49.):
        for y in (-43.,-24.,24.,46.):
          for z in (21.,31.,87.,94.):
            # Must be within external profile and outside solids.
            if not v6.PROFILE.buffer(-4.3).contains(
                a1.box(x-dims[0]/2,y-dims[1]/2,
                       x+dims[0]/2,y+dims[1]/2)):continue
            candidate=box(x,y,z,*dims)
            hits=[hit(candidate,o) for o in (sh,ba,ca,hp,prs[0],prs[1],screen,board)]
            if max(hits)<.05:
                low.append(dict(center_xyz_mm=[x,y,z],
                     dxyz_mm=dims,
                     clearance_shell_mm=dist(candidate,sh),
                     clearance_chamber_mm=dist(candidate,ca)))
      if low:break
    log["complements"]["BME280"]={
      "gabarit_materiel_reel_xyz_mm":[13.5,10.5,19],
      "alternative_non_automatiquement_compatible":"connectique coudée ou 4 fils directs, enveloppe hypothétique hauteur 6mm",
      "emplacements_sans_intersection":low[:12],
      "support_ancre_et_air_ambiant_valide":False,
      "choix_definitif_non_fait":True}
    print("A26C_BME",json.dumps(log["complements"]["BME280"],ensure_ascii=False),flush=True)

    # Gasket contact seat on the acoustic chamber bottom wall.
    # Restrict to a 1.4mm wide, 0.55mm deep continuous recess.
    # If screw bores intersect the seat, REJECT rather than break seal.
    F=a19.F_LOW
    ring=a1.solid(F.buffer(-.80),5.,.55).cut(
         a1.solid(F.buffer(-2.20),4.90,.75))
    screws=((41.738,29.225),(-41.738,29.225),
            (-47.079,-32.965),(47.079,-32.965))
    screw_guard=sum(hit(ring,cyl(1.6,1.2,x,y,4.7)) for x,y in screws)
    updated=ca.cut(ring)
    log["complements"]["joint_caisson"]={
      "anneau_retrait_mm":1.4,"profondeur_mm":.55,
      "intersections_avec_gabarit_4_vis_mm3":round(screw_guard,3),
      "caisson_1_solide_valide_apres_rainure":valid(updated),
      "etancheite_acoustique_reelle_testee":False,
      "gorge_continue_sans_vis":screw_guard<.05}
    if valid(updated) and screw_guard<.05:
        log["complements"]["joint_caisson"]["STEP_publie"]=export(
          "06_A26_CAISSON_A_GORGE_JOINT_PROVISOIRE",updated)
    else:
        log["complements"]["joint_caisson"]["decision"]="NON_RETENU - chemin de joint a contourner autour des 4 vis, ne pas couper la paroi"
    print("A26C_JOINT",json.dumps(log["complements"]["joint_caisson"],ensure_ascii=False),flush=True)

    log["etat_general"]="PROTOTYPES_CA0_NON_PRETS_A_IMPRIMER"
    (OUT/"CONTROLE_COMPLEMENTS_A26.json").write_text(json.dumps(log,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (OUT/"README.md").write_text(
      "# KIMIA A26 — compléments, sans changer l'A22 +2mm\n\n"
      "**Prototypes / étude, non libérés à l'impression définitive.**\n\n"
      "Tests de deux clips ESP suspendus au toit, d'un éventuel BME "
      "à connectique coudée (hypothétique), et d'une gorge de joint "
      "caisson. L'audit JSON indique chaque essai PASS/ÉCHEC "
      "et les décisions, y compris les modèles refusés.\n",encoding="utf-8")

if __name__=="__main__":main()
