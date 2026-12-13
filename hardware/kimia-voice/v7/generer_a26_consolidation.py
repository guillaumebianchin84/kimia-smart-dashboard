"""KIMIA V7 A26 — consolidation intégration mécanique depuis A22+2.

Fixations réellement modélisées à tester :
  - six vis coque/socle, vissées dans plastique ;
  - quatre bossages de vissage aveugles caisson/socle ;
  - 4 trous HP aux entraxes mesurés 55x55 ;
  - 8 bossages à perçages pilotes PR 46x46 ;
  - 3 colonnettes XVF à trou pilote M2 suivant triangle 62/62/42,
    avec angles d'orientation paramétrables ; NE PAS traiter les coordonnées
    absolues comme mesurées (inconnues).
  - support écran M2 29.5 / 38.5 ;
  - berceau ESP prototype séparé (sans fixation finale) et platine BME
    séparée, faute de chemin de passage fiable.
  - joint acoustique de présentation et rainure XY bord de socle provisoire.

Ne jamais déclarer une fixation conforme si montage/retrait non contrôlés.
N'écrase aucun fichier A22 et ne touche pas à l'alimentation arrière.
"""
import json, math, traceback
from pathlib import Path
import cadquery as cq
from shapely.geometry import Point, LineString
import etude_a22_allonger_arriere_esp as a22

a1,a19,a3,v6=a22.a1,a22.a19,a22.a3,a22.v6
OUT=Path(__file__).parent/"preview_a26_consolidation_FIXATIONS"
OUT.mkdir(exist_ok=True)
def V(a): return a.val().Volume()
def hit(a,b): return round(V(a.intersect(b)),3)
def gap(a,b): return 0. if hit(a,b)>.05 else round(a.val().distance(b.val()),3)
def zc(r,h,x,y,z): return v6.cylinder(r,h,x,y,z)
def yc(r,h,x,y,z): return v6.axis_y_cylinder(r,h,x,y,z)
def xc(r,h,x,y,z): return a1.xcyl(r,h,x,y,z)
def B(x,y,z,dx,dy,dz):return a1.B(x,y,z,dx,dy,dz)
def valid(a): return bool(a.val().isValid()) and len(a.solids().vals())==1
def export(obj,stem):
    try:
        cq.exporters.export(obj,str(OUT/(stem+".step")))
        cq.exporters.export(obj,str(OUT/(stem+".stl")))
        return True
    except Exception as e:
        print("A26_EXPORT_ERROR",stem,str(e),flush=True)
        return False

def run():
    a3.a2.original_shell=a3.design_shell
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    shell0=a3.a2.smooth_shell()
    base0=a1.base()
    caisson0,air,board=a19.chamber(0.,54.5,65.)
    hp,prs,_,screen,xvf,_=a1.envelopes()
    report={"version":"A26 consolidation fixations depuis A22+2",
       "etat":"ESSAIS_CA0_NON_VALIDES_POUR_IMPRESSION",
       "conserve_A22_A3_V6":True,"alimentation_arriere":"REPORTEE",
       "fixations":{},"essais":[],"collision_inconnue":[]}
    sh=shell0
    ba=base0
    ca=caisson0
    # 1. EXISTING four screws: retain shell holes. No inserts in new 2 posts.
    # Side pair chosen by actual solids; do not assume there is room.
    lateral=[]
    for px,py in [(55.,-10.),(55.,0.),(55.,10.),(55.,20.),(56.,-18.),
                  (54.,-25.),(53.,25.),(51.,30.),(50.,-31.),(50.,35.)]:
        try:
            cand=sh; cand_base=ba
            passes=True
            entries=[]
            for sign in (-1,1):
                x=sign*px
                if not v6.PROFILE.contains(Point(x,py).buffer(4.2)):
                    passes=False;break
                post=v6.linked_post(cand,x,py,v6.BODY_Z,12.,4.2)
                # linked_post takes entire solid, avoid dupes
                cand=post.cut(zc(1.25,8.5,x,py,v6.BODY_Z-.15))
                cand_base=cand_base.cut(zc(1.60,5.3,x,py,-.1))
                cand_base=cand_base.cut(zc(3.10,2.05,x,py,-.1))
                entries.append([x,py])
            conf=hit(cand,caisson0) if passes else None
            if passes:
                passes=(conf<.05 and valid(cand) and valid(cand_base)
                        and hit(cand_base,hp)<=hit(base0,hp)+.05)
            lateral.append(dict(positions=entries,essai=[px,py],
                  collision_caisson_mm3=conf,success=passes))
            if passes:
                sh=cand;ba=cand_base
                break
        except Exception as e:
            lateral.append(dict(essai=[px,py],success=False,error=str(e)))
    additional=next((x for x in lateral if x.get("success")),None)
    report["fixations"]["coque_socle"]={
       "vis_existantes":4,"vis_laterales_ajoutees":2 if additional else 0,
       "essais":lateral,"fixations_directes_plastique_nouvelles":True,
       "rainure_reste_a_etudier":True,
       "etat":"CANDIDAT_CA0" if additional else "ECHEC_IMPLANTATION"}
    print("A26_SHELL",json.dumps(report["fixations"]["coque_socle"],ensure_ascii=False),flush=True)

    # 2. CHANGE HP NOMINAL HOLES: fill original 4 holes and drill
    # measured pitch 55x55; keep existing opening Ø63.8 because axial
    # basket profile of Ø69 has NOT been measured.
    oldpos=[]
    for angle in (45,135,225,315):
        th=math.radians(angle)
        oldpos.append((a1.HP_PCD/2*math.cos(th),
                      a1.HP_Y+a1.HP_PCD/2*math.sin(th)))
    for x,y in oldpos:
        ba=ba.union(zc(1.85,5.,x,y,0.))
    holepos=[]
    for x in (-27.5,27.5):
        for dy in (-27.5,27.5):
            y=a1.HP_Y+dy
            ba=ba.cut(zc(1.70,5.4,x,y,-.2))
            holepos.append([x,y])
    report["fixations"]["HP"]={
       "entraxe_mesure_mm":[55,55],
       "PCD_recalcule_mm":round(math.sqrt(2)*55,3),
       "4_centres_courants_avec_ancienne_implantation_bouchee":holepos,
       "ouverture_socle_inchangee_mm":63.8,
       "diametre_panier_reel_max_mm":69.,
       "avertissement":"profil axial panier Ø69 inconnu, étanchéité et appui bride non validés"}
    print("A26_HP",json.dumps(report["fixations"]["HP"],ensure_ascii=False),flush=True)

    # 3. CAISSON -> SOCLE: pick four inside lower wall; new material
    # bosses are fully closed above the 6mm screw pilot.
    # Attachment inside the caisson displaces acoustic air; no holes
    # may penetrate newly adjusted air volume.
    accepted=[]
    tries=[]
    used=set()
    for nominal_deg in (35,145,215,325):
        chosen=None
        for offset in (0,-12,12,-24,24,-36,36):
            deg=nominal_deg+offset
            th=math.radians(deg)
            ray=LineString([(0,0),(95*math.cos(th),95*math.sin(th))])
            pts=ray.intersection(a19.F_LOW.boundary)
            if pts.is_empty:continue
            coordinates=[]
            if pts.geom_type=="Point":coordinates=[pts.coords[0]]
            elif hasattr(pts,"geoms"):
                coordinates=[p.coords[0] for p in pts.geoms if p.geom_type=="Point"]
            if not coordinates:continue
            xx,yy=max(coordinates,key=lambda p:p[0]*p[0]+p[1]*p[1])
            x,y=xx-2.7*math.cos(th),yy-2.7*math.sin(th)
            key=(round(x),round(y))
            if key in used:continue
            boss=zc(4.2,11.,x,y,v6.BASE_H)
            pilot=zc(1.25,6.3,x,y,v6.BASE_H-.15)
            trial=ca.union(boss).cut(pilot)
            trialbase=ba.cut(zc(1.55,5.25,x,y,-.1))
            trialbase=trialbase.cut(zc(3.05,2.05,x,y,-.1))
            result=dict(xy=[round(x,3),round(y,3)],nominal_angle=nominal_deg,
                        angle=deg,contact_initial_mm3=hit(boss,ca),
                        recouvrement_coque_mm3=hit(boss,sh),
                        recouvrement_HP_mm3=hit(boss,hp),
                        recouvrement_PR_mm3=hit(boss,prs[0])+hit(boss,prs[1]),
                        valide=valid(trial) and valid(trialbase))
            result["success"]=(result["contact_initial_mm3"]>4.
                 and result["recouvrement_coque_mm3"]<.05
                 and result["recouvrement_HP_mm3"]<.05
                 and result["recouvrement_PR_mm3"]<.05
                 and result["valide"])
            tries.append(result)
            if result["success"]:
                ca=trial;ba=trialbase;chosen=result
                used.add(key)
                accepted.append(result)
                break
        if not chosen:
            accepted.append(dict(nominal_angle=nominal_deg,success=False))
    report["fixations"]["caisson_socle"]={
        "vis_demandees":4,"vis_candidates_retendues":sum(bool(r.get("success")) for r in accepted),
        "points":accepted,"essais":tries,
        "avant_trou_diametre_mm":2.5,"profondeur_pilote_mm":6.15,
        "passefil_etanche":False,"joint_compresse_test":False}
    print("A26_CHAMBER_BOLTS",json.dumps(report["fixations"]["caisson_socle"],ensure_ascii=False),flush=True)

    # 4. TWO PASSIVE RADIATORS: eight real 46x46 hole positions, blind
    # pilot holes, local flange pads bonded to the acoustic wall. Never
    # cut through to the air.
    pr_results=[]
    for sign in (-1,1):
        for dy in (-23.,23.):
            for dz in (-23.,23.):
                fy=a1.PR_Y+dy;fz=a1.PR_Z+dz
                face=sign*a1.PR_X
                start=face-5.8 if sign==1 else face
                support=xc(4.25,5.8,start,fy,fz)
                borestart=face-3.8 if sign==1 else face
                # Blind bore: keep at least 2.0mm behind the 5.8mm pad.
                bore=xc(1.3,3.8,borestart,fy,fz)
                try:
                    pad_contact=hit(ca,support)
                    trial=ca.union(support).cut(bore)
                    row=dict(sign=sign,centre_YZ=[fy,fz],support_contact_mm3=pad_contact,
                             piece_valide=valid(trial),
                             collision_coque_new_mm3=hit(support,sh),
                             percement_air_preexistant_mm3=hit(bore,air))
                    row["success"]=row["piece_valide"] and row["support_contact_mm3"]>1. and row["collision_coque_new_mm3"]<.05
                    if row["success"]:ca=trial
                    pr_results.append(row)
                except Exception as e:
                    pr_results.append(dict(sign=sign,centre_YZ=[fy,fz],success=False,error=str(e)))
    print("A26_CA_BEFORE_XVF",json.dumps({"valid":valid(ca),"OCC_valid":bool(ca.val().isValid()),"solids":len(ca.solids().vals())}),flush=True)
    # Preserve the last OCC-valid caisson before read-only envelope checks:
    # some sequential boolean audit operations can invalidate the working
    # shape despite each candidate passing. This independent copy is what
    # gets exported as the PR / caisson prototype.
    # A26 bug: OCC .copy() created an invalid shell while the original
    # shape remained valid. Preserve the verified solid itself instead.
    ca_checked=ca
    report["fixations"]["PR_2x4"]={
       "vis_demandees":8,"bossages_candidates":sum(r.get("success",False) for r in pr_results),
       "perçages_mesures_YZ_mm":[46,46],"resultats":pr_results,
       "joints_de_bribe_dimensionnes":False,"debattement_avec_masses_teste":False}
    print("A26_PR",json.dumps(report["fixations"]["PR_2x4"],ensure_ascii=False),flush=True)

    # 5. XVF3800 / PRIORITY : exact XY from Seeed 2D mechanical PDF:
    # front view with USB-C at BOTTOM (local -Y):
    # 3 PCB mounting holes: upper X=+-42.71/2,Y=+24.50,
    # lower X=0,Y=-34.00; mics at corners X=+-33,Y=+-33.
    # Source: files.seeedstudio.com/wiki/respeaker_xvf3800_usb/
    #         respeaker_xvf3800_2d_mechanical_drawing.pdf
    # This agrees with physical 3-hole triangle approx 62/62/42.
    # Rotation relative enclosure/USB access and PCB variant must still
    # be checked, screw/bore type and LED gasket are provisional.
    holes_local=[(-42.71/2,24.5),(42.71/2,24.5),(0.,-34.)]
    mics_local=[(-33.,-33.),(-33.,33.),(33.,-33.),(33.,33.)]
    tri_side=[round(math.dist(holes_local[i],holes_local[(i+1)%3]),4) for i in range(3)]
    xvfs=[]
    # Five connector scenarios from A24; only first was clear of caisson.
    for angle in (0.,30.,60.,90.,120.,150.,180.,210.,240.,270.,300.,330.):
        testing=sh
        holes=[]
        t=math.radians(angle)
        for x,y in holes_local:
            xx=x*math.cos(t)-y*math.sin(t)
            yy=x*math.sin(t)+y*math.cos(t)+v6.TOP_CENTER_Y
            holes.append((xx,yy))
            # Mount PCB lies at z=BODY_TOP+4.8 ; back of PCB 1.1mm higher.
            pcb_top=v6.BODY_TOP+4.8+1.1
            ceiling=v6.BODY_TOP+v6.TOP_H
            support=zc(3.2,(ceiling-.3)-pcb_top,xx,yy,pcb_top)
            testing=testing.union(support)
            # M2 self-tap blind pilot up to 0.9mm below outside roof face.
            pilot=zc(.80,(ceiling-.9)-(pcb_top-.1),xx,yy,pcb_top-.1)
            testing=testing.cut(pilot)
        # Four acoustic inlets at Seeed's 66x66 mm microphone centres.
        # Diameter Ø2.0 mm is a preliminary design decision, not a
        # manufacturer toleranced microphone-port diameter.
        mic_points=[]
        for mx,my in mics_local:
            micx=mx*math.cos(t)-my*math.sin(t)
            micy=mx*math.sin(t)+my*math.cos(t)+v6.TOP_CENTER_Y
            mic_points.append([round(micx,3),round(micy,3)])
            testing=testing.cut(zc(1.0,2.25,micx,micy,ceiling-2.15))
        # Verify shell integrity after adding 3 pilots and 4 inlets;
        # actual silicone microphone ducts and noise isolation pending.
        xvfs.append(dict(rotation_hypothese_deg=angle,
           quatre_micro_ports_XY_mecanique=mic_points,
           diametre_micro_percage_provisoire_mm=2.0,
           positionnement_xy=[
                         [round(x,3),round(y,3)] for x,y in holes],
           coque_valide=valid(testing),
           collision_nouvelle_caisson_mm3=hit(testing,caisson0),
           ecart_min_au_centre_mm=round(min(math.hypot(x,y-v6.TOP_CENTER_Y) for x,y in holes),3),
           hauteur_sous_toit_mm=round(ceiling-(v6.BODY_TOP+4.8),3)))
        # Releves physiques de la fiche XVF: emprise 33x8 mm, centre
        # à +/-18 mm sur X local, profondeur branchee 20 mm. Ni signe
        # ni orientation definitive confirmes sur la carte de Guillaume.
        plug_assess=[]
        for side in (-1,1):
            px=side*18.*math.cos(t)
            py=side*18.*math.sin(t)+v6.TOP_CENTER_Y
            # 33mm dans X de la carte, 8 dans Y; rotation de la carte.
            plug=B(px,py,v6.BODY_TOP+4.8-10.,33.,8.,20.)
            plug=plug.rotate((px,py,0),(px,py,1),angle)
            plug_assess.append(dict(
                signe_centre_connecteur=side,
                chevauchement_caisson_mm3=hit(plug,caisson0),
                chevauchement_ESP_mm3=hit(plug,board),
                chevauchement_coque_mm3=hit(plug,testing),
                jeu_avec_caisson_mm=gap(plug,caisson0)))
        xvfs[-1]["essais_connecteur_branche_33x8x20"]=plug_assess
        if xvfs[-1]["coque_valide"] and xvfs[-1]["collision_nouvelle_caisson_mm3"]<.05:
            # Keep ALL variants as audit data. Only a selected candidate
            # will be exported once assembled with the locating tongue.
            if "xvf_candidate_shapes" not in locals():
                xvf_candidate_shapes={}
            xvf_candidate_shapes[angle]=testing
    # Select a candidate with zero collisions in at least one of the
    # connector-sign scenarios; if none, never call the mount validated.
    xvf_ok=[(row["rotation_hypothese_deg"],
        min(row["essais_connecteur_branche_33x8x20"],
          key=lambda p:p["chevauchement_caisson_mm3"]+
              p["chevauchement_ESP_mm3"]+p["chevauchement_coque_mm3"]))
            for row in xvfs if row["coque_valide"] and
                row["rotation_hypothese_deg"] in xvf_candidate_shapes]
    feasible=[(a,r) for a,r in xvf_ok if
              r["chevauchement_caisson_mm3"]<.05 and
              r["chevauchement_ESP_mm3"]<.05 and
              r["chevauchement_coque_mm3"]<.05]
    selected_angle=feasible[0][0] if feasible else None
    if selected_angle is not None:
        sh=xvf_candidate_shapes[selected_angle]
        export(sh,"01_A26_COQUE_XVF_3M2_4MICROS_ORIENTATION_HYPOTHESE")
    report["fixations"]["XVF3800_PRIORITAIRE"]={
       "trous_Ø2_releves_triangles_mm":[62,62,42],
       "coordonnees_montage_XY_officielles_face_USB_vers_moinsY":holes_local,
       "quatre_micros_XY_officiels_carre_66x66":mics_local,
       "source_dessin_officiel":"https://files.seeedstudio.com/wiki/respeaker_xvf3800_usb/respeaker_xvf3800_2d_mechanical_drawing.pdf",
       "points_reels_orientes_par_rapport_USB_inconnus":False,
       "orientation_finale_dans_boîtier_non_confirmee":True,
       "points_micros_XY_inconnus":False,
       "micros_ports_provisoires_sans_joints_etancheite":True,
       "descente_nappe_branchee_mm":20,
       "prise_XY_mesuree_mm":[33,8],
       "fixation_vis_M2_pilote_mm":1.6,
       "variants_12_angles":xvfs,
       "rotation_candidate_de_recherche_deg":selected_angle,
       "nombre_scenarios_de_fiche_33x8x20_sans_collision":len(feasible),
       "hypothese_de_signe_du_connecteur_a_confirmer":True,
       "fixation_pose_et_serrage_reel_testes":False,
       "etat":"MONTAGES_PARAMETRIQUES_NON_VALIDES_PHYSIQUEMENT"}
    print("A26_XVF",json.dumps(report["fixations"]["XVF3800_PRIORITAIRE"],ensure_ascii=False),flush=True)

    # 6. WAVESHARE: correct measured 29.5 horizontal, 38.5 sides.
    # old side height = 35.85 and pitch 29.7. keep bottom pair y +14.85.
    upper_delta=math.sqrt(38.5**2-14.75**2)
    new_m2=((0.,14.85-upper_delta),(-14.75,14.85),(14.75,14.85))
    old_m2=v6.SCREEN_M2_MOUNTS
    try:
        v6.SCREEN_M2_MOUNTS=new_m2
        retainer=a1.screen_retainer()
    finally:
        v6.SCREEN_M2_MOUNTS=old_m2
    report["fixations"]["ecran_Waveshare"]={
       "nouveau_triangle_3M2":[list(q) for q in new_m2],
       "espacement_bas_mm":29.5,"espacement_cote_mm":38.5,
       "support_solide_valide":valid(retainer),
       "chevauchement_caisson_mm3":hit(retainer,caisson0),
       "profondeur_ecran_mesuree_mm":8.2,
       "support_arriere_encore_ancien_calage_axial":True,
       "rebord_verre_inferieur_continu_interdit":True}
    export(retainer,"02_A26_SUPPORT_ECRAN_ENTRAXES_REELS_ETUDE")

    # 7. ESP cradle as a REMOVABLE separate support prototype. A full
    # backplate would occupy 0.65 mm caisson gap, so use narrow side rails,
    # bottom ledge. Not mounted to caisson until physical retention proven.
    # Avoid the 2407.664 mm3 conflict of the solid 64mm-high A26 rails.
    # Scan small detachable edge stops OUTSIDE PCB x=+/-14, never place
    # bulk on the already constrained rear/inner PCB faces.
    esp_stops=[]
    for xp in (15.25,15.75,16.25,17.0):
      for wy in (2.,3.,4.):
        pads=[B(sign*xp,54.5,z,1.5,wy,4.)
              for sign in (-1,1) for z in (36.,94.)]
        checks=[dict(caisson_mm3=hit(p,ca),
                     coque_mm3=hit(p,sh),
                     PCB_mm3=hit(p,board)) for p in pads]
        ok=all(max(r.values())<.05 for r in checks)
        esp_stops.append(dict(x_abs_mm=xp,longueur_y_mm=wy,
                              quatre_appuis_ok_sans_contact=ok,
                              collisions=checks))
    good=next((x for x in esp_stops if x["quatre_appuis_ok_sans_contact"]),None)
    esp_stop_preview=None
    if good:
       pads=[B(sign*good["x_abs_mm"],54.5,z,1.5,
               good["longueur_y_mm"],4.)
             for sign in (-1,1) for z in (36.,94.)]
       esp_stop_preview=cq.Compound.makeCompound([p.val() for p in pads])
       # Four independent stops have no anchor yet: do not claim a fixed cradle.
       cq.exporters.export(esp_stop_preview,
              str(OUT/"03_A26_ESP_4_ARRETS_SEPARES_SANS_ANCRAGE.stl"))
    report["fixations"]["ESP32"]={
       "ancienne_paire_rails_A26_REJETEE_mm3":2407.664,
       "essais_petits_arrets":esp_stops,
       "candidate_de_4_arrets_sans_collision":good,
       "jeu_ESP_nu_coque_A22_mm":gap(board,sh),
       "jeu_ESP_nu_caisson_A22_mm":gap(board,ca),
       "arrets_FIXES_dans_la_structure":False,
       "fils_et_branchements_non_modelises":True}
    print("A26_ESP",json.dumps(dict(candidat=good),ensure_ascii=False),flush=True)

    # 8. BME holder standalone near a ventilation opening to be located
    # after checking actual wall and air route. One measured Ø3 hole.
    bme_support=(B(0,0,1.0,21.,17.,2.)
       .cut(zc(1.55,2.3,-8.0,-6.0,-.1)))
    # Try orienting the 19mm connected length laterally, not just
    # vertical. Restricted 3D grid near peripheral ventilation zones.
    bme_free=[]
    tested=0
    for dims in ((13.5,19.,10.5),(19.,13.5,10.5),
                 (10.5,19.,13.5),(13.5,10.5,19.)):
      for bx in (-49.,-43.,-35.,35.,43.,49.):
        for by in (-44.,-33.,-9.,12.,32.,49.):
          for bz in (18.,29.,91.,96.):
            # Reject if XY PCB section goes outside the shell inner cavity.
            fxy=Point(bx,by)
            if not v6.PROFILE.buffer(-5.).contains(
                       a1.box(bx-dims[0]/2,by-dims[1]/2,
                              bx+dims[0]/2,by+dims[1]/2)):
              continue
            bme=B(bx,by,bz,*dims)
            tested+=1
            hits=[hit(bme,o) for o in (sh,ca,hp,prs[0],prs[1],screen,board)]
            if max(hits)<.05:
                bme_free.append(dict(centre=[bx,by,bz],
                       dimensions=dims,
                       jeu_coque=gap(bme,sh),
                       jeu_caisson=gap(bme,ca)))
      if bme_free:break
    bme_free.sort(key=lambda x:min(x["jeu_coque"],x["jeu_caisson"]),reverse=True)
    report["fixations"]["BME280"]={
       "support_separe_crée":True,
       "carte_mesuree_mm":[13.5,10.5,19],
       "un_trou_physique_Ø3":True,
       "emplacements_testes":tested,
       "gabarits_sans_collision":bme_free[:15],
       "support_implante_dans_coque":False,
       "ventilation_exterieure_validee":False}
    export(bme_support,"04_A26_PLATINE_BME_SEPAREE_NON_IMPLANTEE")
    print("A26_BME",json.dumps(dict(testes=tested,libres=len(bme_free),premiers=bme_free[:2]),ensure_ascii=False),flush=True)

    # 9. External snug shell/base locating groove: ring cut into base
    # at near outer edge; no change of external silhouette. Prototype
    # requires checking against every screw & support.
    groove=None
    try:
        p=v6.PROFILE
        r_outer=p.buffer(-2.1)
        r_inner=p.buffer(-3.45)
        # v6.solid_from_profile ignores interior holes in Shapely Polygon.
        # Build the annulus as solid boolean difference, never as polygon.
        groove=a1.solid(r_outer,3.55,1.55).cut(
            a1.solid(r_inner,3.45,1.75))
        # Cut ring, taking care not to remove screw seats under countersinks
        for x,y in a1.SCREWS:
            groove=groove.cut(zc(4.8,2.,x,y,3.2))
        if additional:
            for x,y in additional["positions"]:
                groove=groove.cut(zc(4.8,2.,x,y,3.2))
        ba_with_groove=ba.cut(groove)
        report["fixations"]["rainure_assemblage"]={
           "type":"affleurante sans extension de l'enveloppe",
           "largeur_nominale_mm":1.35,
           "profondeur_mm":1.45,
           "profondeur_restante_sous_rainure_mm":3.55,
           "base_solide_valide":valid(ba_with_groove),
           "coque_tenon_complementaire_genere":False}
        if valid(ba_with_groove):
            # Complementary non-protruding tongue inside the SAME outer
            # profile; 0.23mm nominal flank clearance in 1.35mm groove.
            tongue=a1.solid(p.buffer(-2.33),3.80,1.35).cut(
                a1.solid(p.buffer(-3.22),3.75,1.45))
            for x,y in a1.SCREWS:
                tongue=tongue.cut(zc(5.1,2.0,x,y,3.55))
            if additional:
                for x,y in additional["positions"]:
                    tongue=tongue.cut(zc(5.1,2.0,x,y,3.55))
            sh_t=sh.union(tongue)
            ring_overlap=hit(sh_t,ba_with_groove)
            joint_collision=hit(sh_t,ca)
            report["fixations"]["rainure_assemblage"].update({
                "tenon_longueur_Z_mm":1.20,
                "tenon_jeu_lateral_nominal_mm":0.23,
                "chevauchement_base_et_tenon_mm3":ring_overlap,
                "tenon_conflit_caisson_mm3":joint_collision,
                "tenon_solide_valide":valid(sh_t)})
            if valid(sh_t) and ring_overlap<.05 and joint_collision<.05:
                sh=sh_t
                ba=ba_with_groove
                report["fixations"]["rainure_assemblage"]["coque_tenon_complementaire_genere"]=True
            else:
                ba=ba_with_groove
    except Exception as e:
        report["fixations"]["rainure_assemblage"]={"echec":str(e)}

    # Summary: ensure output is always honest.
    artifacts={}
    for name,obj in [
      ("00_A26_COQUE_6VIS_XVF_MICROS_RAINURE",sh),
      ("00_A26_SOCLE_6VIS_HP_CORRIGE",ba),
      ("00_A26_CAISSON_4VIS_8PR",ca_checked)]:
        artifacts[name]=export(obj,name)
    report["CA0_validite"]={
       "coque":valid(sh),"base":valid(ba),"caisson":valid(ca_checked),
       "caisson_post_audits_valid":valid(ca),
       "caisson_OCC_valid":bool(ca_checked.val().isValid()),
       "caisson_solid_count":len(ca_checked.solids().vals()),
       "volume_caisson_solid_mm3":round(V(ca_checked),2),
       "conflit_caisson_coque_mm3":hit(ca,sh),
       "HP_caisson_mm3":hit(hp,ca),
       "HP_caisson_jeu_mm":gap(hp,ca),
       "PR_gauche_caisson_proxy_mm3":hit(prs[0],ca),
       "PR_droit_caisson_proxy_mm3":hit(prs[1],ca),
       "ESP_caisson_mm3":hit(board,ca),
       "ESP_coque_mm3":hit(board,sh),
       "ESP_caisson_jeu_mm":gap(board,ca),
       "ESP_coque_jeu_mm":gap(board,sh)}
    # Reimport every exported STEP and check OCC validity. This catches
    # invalid exports that a mere "script completed" would not reveal.
    report["reimport_STEP"]={}
    for stem,success in artifacts.items():
        try:
            if not success: raise RuntimeError("Export STEP echoue")
            reread=cq.importers.importStep(str(OUT/(stem+".step")))
            report["reimport_STEP"][stem]=dict(
                is_valid=bool(reread.val().isValid()),
                solides=len(reread.solids().vals()),
                boite_mm=[round(reread.val().BoundingBox().xlen,3),
                         round(reread.val().BoundingBox().ylen,3),
                         round(reread.val().BoundingBox().zlen,3)])
        except Exception as e:
            report["reimport_STEP"][stem]=dict(is_valid=False,error=str(e))
    report["exports"]=artifacts
    report["blocages_a_lever"]=[
      "XVF : trous XY et micros XY relevés sur dessin Seeed 2D; rotation dans boîtier encore à confirmer; quatre conduits Ø2 percés PROVISOIREMENT (joints/étanchéité à faire)",
      "XVF : vérifier position réelle de la prise 33x8x20, du câble, des boutons, USB-C et LED",
      "HP : trou 55x55 rectifié mais section axiale Ø69 derrière ouverture Ø63.8 non contrôlée; jeu caisson 0.15",
      "PR : fixations pilotes n'impliquent pas joints ni débattement réel; contact brides 166.5mm3 à qualifier",
      "ESP : 0.65/0.85 mm de jeux carte nue; cradle pas encore relié et câbles absents",
      "BME : support non positionné, ventilation à faire",
      "LCD : recalage XY des M2 mais profondeur verre et nappes à refaire",
      "Coque/socle : rainure sans languette complémentaire, essais vis plastique et tolérances FDM manquants",
      "Caisson : joint continu, traversée câble étanche et tolérance d'insertion non validés",
      "Passage des outils et montage électrique complet non encore testés"]
    report["statut_final"]="A26_CONSOLIDATION_CA0_AUDITER_NON_FABRICABLE"
    report["critere_impression"]={
       "aucun_mouvement_de_l_exterieur_A22":True,
       "caisson_occ_solide_valide":valid(ca_checked),
       "tous_exports_step_reimportes_valides":all(
         r.get("is_valid",False) for r in report["reimport_STEP"].values()),
       "fixation_xvf_avec_fiche_reelle_validee":False,
       "ESP_support_ancre_et_cables_valides":False,
       "BME_implante_et_ventile":False,
       "joint_air_et_gabarit_HP_valide":False,
       "liberation_pour_impression":False
    }
    (OUT/"AUDIT_A26.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    (OUT/"README.md").write_text(
      "# KIMIA A26 — consolidation de l'A22 +2mm, PROTOTYPE\n\n"
      "**Non prêt à imprimer.** Vérifier l'audit JSON et les échecs.\n\n"
      "Fixations 3 × M2 XVF et 4 orifices micro cotées sur le [plan Seeed]"
      "(https://files.seeedstudio.com/wiki/respeaker_xvf3800_usb/"
      "respeaker_xvf3800_2d_mechanical_drawing.pdf).\n"
      "La coque retenue est **00_A26_COQUE_6VIS_XVF_MICROS_RAINURE**,"
      " accompagnée d'un essai particulier de fixation XVF "
      "**01_A26_COQUE_XVF_3M2_4MICROS_ORIENTATION_HYPOTHESE**"
      " lorsqu'une orientation sans recouvrement de fiche a été trouvée."
      " Ces essais ne préjugent pas de l'orientation réelle dans KIMIA.\n\n"
      "Les autres pièces comprennent le socle, le caisson, l'écran,"
      " des arrêts ESP éventuels et une platine BME séparée."
      " Voir AUDIT_A26.json pour les résultats et les échecs.\n"
      "La carte XVF doit encore être montée avec sa vraie nappe"
      " et son orientation validée avant impression.\n",
      encoding="utf-8"
    )
    print("A26_FINAL",json.dumps({
       "final_status":report["statut_final"],"validite":report["CA0_validite"],
       "screws_coque":report["fixations"]["coque_socle"]["vis_existantes"]+report["fixations"]["coque_socle"]["vis_laterales_ajoutees"],
       "screws_caisson":report["fixations"]["caisson_socle"]["vis_candidates_retendues"],
       "screws_PR":report["fixations"]["PR_2x4"]["bossages_candidates"],
       "xvf_angles":len(xvfs),
       "export":artifacts},ensure_ascii=False),flush=True)

if __name__=="__main__":run()
