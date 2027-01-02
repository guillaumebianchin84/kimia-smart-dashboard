"""KIMIA V7 A24 - CONTROLE INTEGRATION GLOBAL DEPUIS A22 +2mm.

AUDIT UNIQUEMENT, PAS DE NOUVEAU MODELE IMPRIMABLE.
Separer :
- recouvrement exact des PROXYS du modele A22 ;
- erreurs certaines de fixations/cotes modeles vs mesures ;
- hypothese de volume reel et absence de donnees ;
- parois nominales vs plus petite epaisseur locale non attestee.
Aucune modification de la reference A22, A3 ou V6.
"""
from pathlib import Path
import math
import json
import cadquery as cq
import etude_a22_allonger_arriere_esp as a22

a1=a22.a1
a19=a22.a19
a3=a22.a3
v6=a22.v6
OUT=Path(__file__).parent/"audit_a24_integration_complete"
OUT.mkdir(exist_ok=True)
def V(a):return a.val().Volume()
def overlap(a,b):return round(V(a.intersect(b)),3)
def clearance(a,b):
    if overlap(a,b)>0.05:return 0.0
    return round(a.val().distance(b.val()),3)
def package(label,status,value=None,limitations="",extra=None):
    r=dict(element=label,statut=status)
    if value is not None:r["resultat"]=value
    if limitations:r["reserves"]=limitations
    if extra:r.update(extra)
    return r
def report():
    # Meme source A22 que la CI ayant exporte les STEP, parametres FIGES.
    a3.a2.original_shell=a3.design_shell
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    shell=a3.a2.smooth_shell()
    base=a1.base()
    chamber,air,board=a19.chamber(0.,54.5,65.)
    hp,prs,_,screen_proxy,xvf_proxy,_=a1.envelopes()
    screen_support=a1.screen_retainer()
    grille=a3.lower_grille()
    real_xvf_pcb=v6.cylinder(50.25,1.1,0.,v6.TOP_CENTER_Y,v6.BODY_TOP+4.8)
    # POINTE DE CONNECTEUR XVF RELEVEE : 33x8x20, a 18mm du centre
    # LE REPERE XY, LE SIGNE ET L'ORIENTATION REELLE SONT INCERTAINS.
    xvfcases=[]
    zplug=v6.BODY_TOP-5.2
    for label,x,y,sx,sy in [
      ("centre_AV_test_A22",0.,v6.TOP_CENTER_Y+23.,33.,8.),
      ("lateral_X_moins_8x33",-18.,v6.TOP_CENTER_Y,8.,33.),
      ("lateral_X_plus_8x33",18.,v6.TOP_CENTER_Y,8.,33.),
      ("lateral_X_moins_33x8",-18.,v6.TOP_CENTER_Y,33.,8.),
      ("lateral_X_plus_33x8",18.,v6.TOP_CENTER_Y,33.,8.),
    ]:
        plug=a1.B(x,y,zplug,sx,sy,20.)
        xvfcases.append(dict(hypothese=label,dimensions_xyz_mm=[sx,sy,20.],
            caisson_mm3=overlap(plug,chamber),ESP_mm3=overlap(plug,board),
            coque_mm3=overlap(plug,shell),HP_mm3=overlap(plug,hp)))
    # Gabarit LCD : mesuré Ø55mm de verre, profondeur totale 8.2mm,
    # approximation cylindrique, sans nappe/points d'appui.
    lcd_real_envelope=v6.axis_y_cylinder(27.5,8.2,0.,v6.FRONT_Y+.65,v6.SCREEN_Z)
    lcd_hits=dict(caisson_mm3=overlap(lcd_real_envelope,chamber),
                  ESP_mm3=overlap(lcd_real_envelope,board),
                  HP_mm3=overlap(lcd_real_envelope,hp),
                  XVF_mm3=overlap(lcd_real_envelope,real_xvf_pcb))
    # BME280 13.5x10.5x19 "branché" : recherche exploratoire
    # SEULEMENT de libres gabarits, aucun support ni ouie n'est cree.
    bme_candidates=[]
    for cx,cy,cz in [(x,y,z) for x in (-30.,0.,30.)
                                   for y in (-40.,-10.,25.,43.)
                                   for z in (37.,70.)]:
        bme=a1.B(cx,cy,cz,13.5,10.5,19.)
        collisions=dict(coque=overlap(bme,shell),
                        caisson=overlap(bme,chamber),
                        HP=overlap(bme,hp),
                        PR_gauche=overlap(bme,prs[0]),
                        PR_droit=overlap(bme,prs[1]),
                        ecran=overlap(bme,lcd_real_envelope),
                        ESP=overlap(bme,board),
                        XVF=overlap(bme,real_xvf_pcb))
        if max(collisions.values())<.05:
            # La distance de 1mm recherchee n'est PAS un controle du support
            # ni de l'accessibilite a un air exterieur non chauffe.
            clear=min(clearance(bme,s) for s in
                    (shell,chamber,hp,prs[0],prs[1],lcd_real_envelope,board,real_xvf_pcb))
            bme_candidates.append(dict(centre_xyz_mm=[cx,cy,cz],jeu_min_proxy_mm=clear))
    bme_candidates.sort(key=lambda r:r["jeu_min_proxy_mm"],reverse=True)
    intersections={
       "coque_caisson":overlap(shell,chamber),
       "ESP_coque":overlap(board,shell),
       "ESP_caisson":overlap(board,chamber),
       "ESP_HP":overlap(board,hp),
       "ESP_PR_gauche":overlap(board,prs[0]),
       "ESP_PR_droit":overlap(board,prs[1]),
       "ESP_ecran":overlap(board,screen_proxy),
       "ESP_XVF_PCB":overlap(board,real_xvf_pcb),
       "HP_caisson":overlap(hp,chamber),
       "HP_socle":overlap(hp,base),
       "PR_gauche_caisson":overlap(prs[0],chamber),
       "PR_droit_caisson":overlap(prs[1],chamber),
       "PR_gauche_coque":overlap(prs[0],shell),
       "PR_droit_coque":overlap(prs[1],shell),
       "support_ecran_caisson":overlap(screen_support,chamber),
       "grille_HP":overlap(grille,hp),
       "grille_socle":overlap(grille,base),
       "XVF_PCB_reel_100p5_coque":overlap(real_xvf_pcb,shell),
       "XVF_PCB_reel_100p5_caisson":overlap(real_xvf_pcb,chamber),
       "air_caisson":overlap(air,chamber),
    }
    measured_hp_pcd=math.sqrt(2)*55.
    model_hp_axis=a1.HP_PCD/(2*math.sqrt(2))
    hole_err=abs(model_hp_axis-27.5)*math.sqrt(2)
    espgap=clearance(board,shell)
    boardgap=clearance(board,chamber)
    hpgap=clearance(hp,chamber)
    results=[]
    results.append(package("Coque A22 +2 mm","GEOMETRIE_PASSE",
      dict(dimension_hors_pieds_xyz_mm=[round(shell.val().BoundingBox().xlen,3),
              round(shell.val().BoundingBox().ylen,3),round(shell.val().BoundingBox().zlen,3)],
           piece_valide=bool(shell.val().isValid()),chevauchement_caisson_mm3=intersections["coque_caisson"]),
      "Ne prouve pas l'epaisseur mini apres percement, vis et supports."))
    results.append(package("Caisson acoustique / parois","INSUFFISANT_A_VALIDER",
      dict(solide_valide=bool(chamber.val().isValid()),
           nombre_solides=len(chamber.solids().vals()),
           paroi_nomme_locale_mm=a19.LOCAL_WALL,
           paroi_standard_mm=a1.WALL,
           paroi_radiale_renfort_PR_nominale_mm=3.,
           toit_centre_nominal_mm=a1.CAP,
           HP_jeu_mm=hpgap),
      "Pas de carte d'epaisseur 3D exhaustive, transitions, visserie ni joint; jeu HP trop petit pour une marge FDM."),
     )
    results.append(package("Dayton CE70PR-4 + grille inferieure","ECHEC_A_CORRIGER",
      dict(jeu_HP_caisson_mm=hpgap,HP_socle_proxy_mm3=intersections["HP_socle"],
           erreur_centre_trou_par_trou_mm=round(hole_err,3),
           model_PCD_mm=a1.HP_PCD,PCD_mesure_55x55_mm=round(measured_hp_pcd,3),
           ouverture_socle_mm=a1.HP_CUT,panier_mesure_D_max_mm=69.,
           grille_sep_A3_sans_fixation=True),
      "Le chevauchement HP/socle peut correspondre a une bride d'appui mais l'axe du panier reel reste inconnu; perçages reels et espace sous grille a reprendre."))
    results.append(package("ND65-PR gauche ET droit","ECHEC_A_CORRIGER",
      dict(PR_gauche_caisson_proxy_mm3=intersections["PR_gauche_caisson"],
           PR_droit_caisson_proxy_mm3=intersections["PR_droit_caisson"],
           perçages_sur_les_deux_passifs=0,perçages_a_faire=8,
           profondeur_modelee_avec_course_mm=a1.PR_REAR,
           profondeur_mesuree_repos_mm=38.),
      "166.5mm3/PR peut etre contact bride attendu, pas validé; les deux masses/debattements reels et les joints sont absents."))
    results.append(package("ESP32-S3 nu vertical","GABARIT_SEUL_PASSE",
      dict(centre_xyz_mm=[0.,54.5,65.],dimensions_xyz_mm=[28.,13.,64.],
           ESP_coque_mm3=intersections["ESP_coque"],
           ESP_caisson_mm3=intersections["ESP_caisson"],
           ESP_HP_mm3=intersections["ESP_HP"],
           jeu_ESP_coque_mm=espgap,
           jeu_ESP_caisson_mm=boardgap),
      "Prises USB/pins, carte adaptateur, câblage, système de fixation, extractions non representes; 0.85mm ne garantit pas un ensemble demontable."))
    results.append(package("XVF3800 PCB et sortie nappe","A_VERIFIER_ORIENTATION",
      dict(PCB_mesure_diametre_mm=100.5,PCB_proxy_original_diametre_mm=100.,
           PCB_proxy_reel_coque_mm3=intersections["XVF_PCB_reel_100p5_coque"],
           hypotheses_connecteur=xvfcases,descente_connecteur_branche_mm=20.,
           toit_ferme_Z_mm=a1.LOW_TOP,
           fixation_trois_trous_finale=False,
           percages_micro_definitifs=False),
      "PCB diamètre réel pris en compte, mais rotation trois trous Ø2, 4 positions micro, USB/jack et nappe sont non connus en XYZ absolu."))
    results.append(package("Ecran rond Waveshare 1.85","GABARIT_SEUL_PASSE",
      dict(diametre_verre_mm=55.,profondeur_mesuree_mm=8.2,
           proxy_caisson_mm3=lcd_hits["caisson_mm3"],
           proxy_ESP_mm3=lcd_hits["ESP_mm3"],
           entraxe_bas_support_actuel_mm=29.7,
           entraxe_bas_releve_mm=29.5,
           entraxe_cote_support_mm=round(math.hypot(14.85,35.85),3),
           entraxe_cote_mesure_mm=38.5),
      "Nappe et support M2 non adaptes aux cotes reelles; verre en arc inferieur affleurant à la platine : appui circulaire continu interdit."))
    results.append(package("BME280 ventilé","NON_IMPLANTE",
      dict(dims_incl_connecteur_xyz_mm=[13.5,10.5,19.],
           nombre_emplacements_gabarit_libres= len(bme_candidates),
           echantillon_emplacements_sans_intersection=bme_candidates[:8]),
      "Une boite qui tient dans la coque ne suffit pas : pas de support, ni protection thermique, ni arrivee d'air ambiant validee."))
    results.append(package("Fixations coque/socle + rainure","ECHEC_A_CORRIGER",
      dict(vis_coque_socle_existantes=4,vis_souhaitees=6,
           rainure_peripherique_au_bord_presente=False,
           filetages_direct_dans_plastique_non_dimensionnes=True),
      "Ajouter deux vis laterales avec leurs bossages, logements têtes et passages outil; pas de depassement du socle."))
    results.append(package("Fixations caisson + etancheite","ECHEC_A_CORRIGER",
      dict(vis_caisson_socle_existantes=0,vis_souhaitees=4,
           passe_fil_caisson_diametre_mm=4.,passe_fil_etanche_modele=False,
           joint_caisson_socle_modele_et_comprime=False),
      "Implanter quatre oreilles et joints sans affaiblir parois ou communiquer avec volume acoustique."))
    results.append(package("Alimentation arriere (choix reporte)","NON_MODELISE_REPORT",
      dict(recouvrement_volume_futur_ouverture_ESP_mm3=round(overlap(board,a1.B(0.,65.,39.,20.,22.,10.)),3)),
      "Aucun connecteur choisi ni fixations. Empreinte rectangulaire theorique non interpretable comme collision physique avec une vraie prise."))
    results.append(package("Assemblage / insertion / FDM","NON_VERIFIE",
      dict(jeu_min_exploratoire_HP_mm=.5,jeu_min_exploratoire_ESP_mm=.8,
           test_insertion_avec_vis_cables=False,
           controle_minimum_epaisseur_localise_3D=False,
           cote_joint_et_rayon_courbure_cable=False),
      "La CI n'est PAS un certificat de fabrication; jeu, accès outil, micro, ventilation, vibrations et conduits a confirmer."))
    out={
      "revision":"A24_AUDIT_GLOBAL_SUR_REFERENCE_A22",
      "date":"2026-12-13",
      "etat":"AUDIT_INTEGRATION_INCOMPLET_NI_CERTIFIE_NI_IMPRIMABLE",
      "source":"A22 allongement +2mm, ESP (0,54.5,65), paroi locale 3.2",
      "aucune_modification_CAO":True,
      "intersection_mm3":intersections,
      "controle_LCD_8p2mm":lcd_hits,
      "XVF_connecteur_5_hypotheses":xvfcases,
      "BME_emplacements_echantillonnes":24,
      "BME_positions_gabarits_sans_collision":bme_candidates,
      "elements":results,
      "statut_final":"REFUSE_COMME_PIECE_PRETE_A_IMPRIMER",
      "causes":{
        "certaines":[
          "HP: jeu 0.15 mm < marge d'etude 0.5mm",
          "HP: entraxes de trous dessines differents du releve reel de 55x55",
          "PR: pas de leurs huit ancrages, chevauchements de brides proxies non verifies",
          "ESP: pas de support ni câbles dans le gabarit",
          "Coque/socle: deux vis laterales manquantes et rainure manquante",
          "Caisson: quatre vis dediees et joint manquants",
          "XVF: 3 fixations reelles et quatre conduits micro manquants",
          "LCD: entraxes et portee verre a corriger",
          "BME: support et ventilation non modelises",
          "Parois: pas d'audit complet d'epaisseur minimales surfaces transitoires"
        ],
        "conditionnelles":[
          "HP/socle contact proxy 1121mm3 selon section panier non relevee",
          "PR/caisson bride 166.5mm3 par cote, contact fonctionnel incertain",
          "XVF nappe/caisson selon rotation XY inconnue",
          "BME liberte volumetrique ne signifie pas montage realisable",
          "Alimentation arriere decision utilisateur reportee"
        ]
      }
    }
    (OUT/"AUDIT_INTEGRATION_A24.json").write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    lines=[
      "# KIMIA V7 — A24 audit global de l'A22 +2 mm",
      "",
      "**Résultat : NON VALIDÉ pour impression ni assemblage complet.**",
      "Audit des vrais modèles CAO A22 avec gabarits disponibles et relevés physiques,",
      "pas révision des trois pièces. La CI qui calcule sans erreur n'est pas",
      "une démonstration que tous les composants peuvent se monter.",
      "",
      "## Interfaces mesurées entre proxies (mm, mm³)",
      "",
      f"- Jeu HP/caisson : **{hpgap:.3f} mm**, objectif d'étude ≥0,50 mm : **ÉCHEC**.",
      f"- Jeu ESP nu/coque : **{espgap:.3f} mm**, objectif ≥0,80 mm : **PASSE pour carte nue seulement**.",
      f"- Jeu ESP nu/caisson : **{boardgap:.3f} mm**, câblage/support exclus.",
      f"- Interférence HP/socle : **{intersections['HP_socle']:.3f} mm³** de gabarit (bride / panier axial à départager).",
      f"- Interférence PR gauche/droit avec caisson : **{intersections['PR_gauche_caisson']:.3f} / {intersections['PR_droit_caisson']:.3f} mm³** (brides : fonctionnel/non fonctionnel indéterminé).",
      f"- Découpe HP Ø{a1.HP_CUT:g} ; section panier maximale mesurée Ø69, **position axiale inconnue**.",
      f"- 4 trous HP générés sur PCD {a1.HP_PCD:g}, relevé 55×55 = PCD {measured_hp_pcd:.3f} ; décalage {hole_err:.3f} mm par trou.",
      "",
      "## État complet de chaque élément",
      "",
      "| Élément | Statut | Note bloquante |",
      "|---|---|---|",
    ]
    summary={
      "Coque A22 +2 mm":"Volume général OK, tenue locale et fixations non homologuées.",
      "Caisson acoustique / parois":"3,2 mm local / 3,5 mm ailleurs (nominal) ; 0,15 mm du HP ; pas de cartographie min 3D.",
      "Dayton CE70PR-4 + grille inferieure":"Perçages PCD79 ≠ relevé 55×55 ; jeu et section axiale à revoir.",
      "ND65-PR gauche ET droit":"166,504 mm³ de chevauchement de bride par passif ; 0/8 vis PR.",
      "ESP32-S3 nu vertical":"Gabarit passe ; 0,85 mm coque ; câbles, supports et démontage absents.",
      "XVF3800 PCB et sortie nappe":"Disque mesuré 100,5 ; prise 33×8×20 ; implantation et fixations non validées.",
      "Ecran rond Waveshare 1.85":"Ø55 et profondeur 8,2 ; trois M2 de CAO pas à la bonne implantation.",
      "BME280 ventilé":"Seulement balayage de gabarits ; pas de support/ventilation extérieure.",
      "Fixations coque/socle + rainure":"4/6 vis ; rainure manquante.",
      "Fixations caisson + etancheite":"0/4 vis ; joint et traversée de fil non étanches.",
      "Alimentation arriere (choix reporte)":"Volume conflictuel hypothétique, connecteur à choisir plus tard.",
      "Assemblage / insertion / FDM":"Assemblage avec vis et fils non simulé ; contrôle d'épaisseur mini non effectué.",
    }
    for e in results:
        lines.append(f"| {e['element']} | **{e['statut']}** | {summary[e['element']]} |")
    lines.extend(["","## Hypothèses géométriques de prise XVF3800",
                  "", "| Hypothèse orientation | Caisson mm³ | ESP mm³ |",
                  "|---|---:|---:|"])
    for r in xvfcases:
        lines.append(f"| {r['hypothese']} | {r['caisson_mm3']:.3f} | {r['ESP_mm3']:.3f} |")
    lines.extend(["",
      "**Important :** ces cinq positions de la prise XVF sont des scénarios,",
      "pas cinq prises distinctes ni la position réelle prouvée. Elle descend 20 mm,",
      "le signe de rotation des trois trous reste inconnu.",
      "",
      "## Parois",
      "",
      "- A22 : **3,2 mm localement près HP**, **3,5 mm sur profil standard**,",
      "  **3,0 mm radial nominal sur poches PR**, **4 mm plafond central**.",
      "- Cette suite de paramètres de CAO **ne prouve pas** que toutes les",
      "  zones après unions/découpes soient ≥3 mm, notamment cônes/coins des",
      "  logements PR, alvéoles, passages de vis et épaulements.",
      "- Les conduits micro, oreilles et joints encore absents peuvent affaiblir",
      "  des parois. Ne pas déclarer une épaisseur suffisante avant contrôle 3D",
      "  de distance aux surfaces et prototypes/coupons FDM.",
      "",
      "## Vérification BME de place théorique",
      "",
      f"- 24 positions échantillonnées ; **{len(bme_candidates)}** boîtes sans intersection.",
      "- Aucune n'est réputée ventilée vers l'extérieur ou apte à porter une vis",
      "  sur la seule foi de cette absence d'intersection.",
      "",
      "## Verdict",
      "",
      "**REFUS DE LIBÉRER L'IMPRESSION :** fixations, zones de contact, câblage,",
      "parois localement affaiblies et tolérances de montage sont en attente.",
      "Conserver A22 en étude et ne pas modifier la coque/socle/caisson.",
      "Priorité : HP/PR + joints/vis, puis empreinte XVF, électronique",
      "connectée et assemblage dans un A25 distinct.",
      "",
      "Alimentation arrière : **choix différé**, réserve de volume maintenue.",
      ""
    ])
    (OUT/"RAPPORT_A24_INTEGRATION.md").write_text("\n".join(lines),encoding="utf-8")
    summary_log={
      "status":out["statut_final"],
      "intersection_ESP_coque_mm3":intersections["ESP_coque"],
      "jeu_ESP_coque_mm":espgap,
      "jeu_ESP_caisson_mm":boardgap,
      "jeu_HP_caisson_mm":hpgap,
      "HP_PCD_ecart_par_trou_mm":round(hole_err,3),
      "PR_intersections_mm3":[intersections["PR_gauche_caisson"],intersections["PR_droit_caisson"]],
      "hypotheses_XVF":xvfcases,
      "BME_candidats_libres_sans_support":len(bme_candidates),
      "statuts":{e["element"]:e["statut"] for e in results},
    }
    print("A24_RESULTATS",json.dumps(summary_log,ensure_ascii=False),flush=True)
    print("A24_RAPPORT",str(OUT/"RAPPORT_A24_INTEGRATION.md"),flush=True)
    assert bool(shell.val().isValid()) and bool(chamber.val().isValid())
    return out

if __name__=="__main__":
    report()
