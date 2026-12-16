"""KIMIA V7 - audit d'integration sur la SOURCE A3, sans changer sa geometrie.

Interdit de confondre:
* resultat 3D sur un gabarit simplifie;
* une cote physique deja mesuree;
* une fixation effectivement presente dans le STL;
* une fixation uniquement projetee.

Ne touche ni A1/A2/A3 ni au modele V6. La geometrie de reference vient
directement des generateurs A3/A1. Les inconnues restent marquees comme telles.
"""
from pathlib import Path
import math
import json
from shapely.geometry import Point
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1=a3.a1
v6=a3.v6
out=Path(__file__).parent/'audit_a3_integration_r1'
out.mkdir(exist_ok=True)

def vol(shape):
    return shape.val().Volume()
def inter(one,two):
    return round(one.val().intersect(two.val()).Volume(),3)
def simple_box(x,y,z,sx,sy,sz):
    return a1.B(x,y,z,sx,sy,sz)
def bbox(shape):
    b=shape.val().BoundingBox()
    return [round(n,2) for n in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]

def go():
    # Build exactly the A3 shell but keep baseline acoustic A1 and A3 screen.
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    base=a1.base()
    caisson,air=a1.chamber()
    retainer=a1.screen_retainer()
    grille=a3.lower_grille()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    audio_occupied=hp.union(prs[0]).union(prs[1])

    # The A1 model uses an HP Ø66 conservative cylinder z=0...30 and Ø62
    # z=30...44. Physical body diameter Ø69 was measured separately but not
    # assigned to a specific axial range; don't invent its axial profile.
    components={
        'coque_A3':shell,
        'socle_A1':base,
        'caisson_A1':caisson,
        'support_ecran_A1':retainer,
        'grille_basse_A3':grille,
        'HP_gabarit_A1':hp,
        'PR_gauche_gabarit_A1':prs[0],
        'PR_droit_gabarit_A1':prs[1],
        'ecran_support_et_verre_proxy':screen,
        'XVF_disque_proxy':xvf
    }
    solid_info={}
    for name,obj in components.items():
        solid_info[name]={
            'valid':bool(obj.val().isValid()),
            'number_of_solids':len(obj.solids().vals()),
            'bbox_xyz_mm':bbox(obj),
            'volume_matter_mm3':round(vol(obj),2)
        }

    # Interface overlaps without calling a zero overlap a validated assembly.
    interfaces={
        'coque_caisson':inter(shell,caisson),
        'coque_socle':inter(shell,base),
        'coque_support_ecran':inter(shell,retainer),
        'support_ecran_caisson':inter(retainer,caisson),
        'ecran_proxy_caisson':inter(screen,caisson),
        'HP_caisson':inter(hp,caisson),
        'HP_socle':inter(hp,base),
        'HP_grille':inter(hp,grille),
        'PR_gauche_caisson':inter(prs[0],caisson),
        'PR_droit_caisson':inter(prs[1],caisson),
        'PR_gauche_coque':inter(prs[0],shell),
        'PR_droit_coque':inter(prs[1],shell),
        'XVF_PCB_coque':inter(xvf,shell),
        'XVF_PCB_caisson':inter(xvf,caisson),
        'grille_socle':inter(grille,base),
    }
    # Geometrical reference only; ignores true hardware and wiring.
    gross=vol(air)/1000.
    net=(vol(air)-inter(air,audio_occupied))/1000.
    air_in_solid=inter(air,caisson)

    # Real mounted XVF connector is not in A3, and its rotation/sign on a
    # photo viewed from below isn't reliably registered to XYZ CAD frame.
    # Run 4 illustrative footprint orientations; results are NOT the
    # mechanically established location of the connector.
    plug_z0=v6.BODY_TOP+4.8-20.0
    plug_z1=v6.BODY_TOP+4.8
    xvfcases=[]
    for sign in (-1,1):
        for wx,wy in ((8.,33.),(33.,8.)):
            b=simple_box(sign*18.,v6.TOP_CENTER_Y,(plug_z0+plug_z1)/2,wx,wy,20.)
            xvfcases.append({
                'hypothese':'centre X%+d, taille XY %gx%g (signe et rotation a confirmer)'%(sign*18,wx,wy),
                'connecteur_bas_z_mm':round(plug_z0,2),
                'caisson_intersection_mm3':inter(caisson,b),
                'coque_intersection_mm3':inter(shell,b)
            })

    # Measured real ESP board itself 28x13x64 standing upright. The old
    # A1 tray/model uses 37.8x75.4x14 with different orientation. Here test
    # it INSIDE UNMODIFIED A3: no new cutout, no new support and no cables.
    esp_trials=[]
    for x in (-20.,0.,20.):
        for y in (45.,50.,53.):
            esp=simple_box(x,y,65.,28.,13.,64.)
            h={
                'coque':inter(esp,shell),
                'caisson':inter(esp,caisson),
                'HP':inter(esp,hp),
                'PR_gauche':inter(esp,prs[0]),
                'PR_droit':inter(esp,prs[1]),
                'support_ecran':inter(esp,retainer),
                'XVF_PCB':inter(esp,xvf)
            }
            esp_trials.append({
                'centre_XYZ_mm':[x,y,65.],
                'bbox_XYZ_mm':[28,13,64],
                'gabarit_touche_piece':{k:v for k,v in h.items() if v>.05},
                'tous_gabarits_sans_collision':all(v<.05 for v in h.values()),
                'fixation_et_cables_testes':False
            })

    # Sources: physical measurements on 2026-12-13 in A3 mechanical log.
    hp_measured_xy_pitch=55.
    hp_model_pcd=a1.HP_PCD
    hp_measured_diag=math.sqrt(2)*hp_measured_xy_pitch
    model_hole_axis=hp_model_pcd/2/math.sqrt(2)
    real_hole_axis=hp_measured_xy_pitch/2.
    hp_fixings={
        'real_flange_mm':[70,70],
        'measured_hole_pitch_XY_mm':[55,55],
        'measured_hole_diameter_mm':4.,
        'real_derived_PCD_mm':round(hp_measured_diag,3),
        'A3_hole_PCD_mm':hp_model_pcd,
        'center_axis_error_per_hole_mm':round(math.sqrt(2)*(model_hole_axis-real_hole_axis),3),
        'nominal_X_error_per_hole_mm':round(model_hole_axis-real_hole_axis,3),
        'A3_socle_aperture_diameter_mm':a1.HP_CUT,
        'physical_basket_max_diameter_mm':69.,
        'diameter_disagreement_mm':round(69.-a1.HP_CUT,2),
        'physical_rear_depth_from_flange_mm':42.5,
        'A3_HP_shape_depth_mm':44.,
        'status':'GEOMETRIE_PERCAGES_A_CORRIGER_ET_PROFIL_AXIAL_A_RELEVER'
    }

    prfix=[]
    for sign in (-1,1):
        pts=[]
        for dy in (-23.,23.):
            for dz in (-23.,23.):
                pts.append({'Y_mm':a1.PR_Y+dy,'Z_mm':a1.PR_Z+dz})
        prfix.append({
            'side':'droite' if sign>0 else 'gauche',
            'model_mounting_X_mm':round(sign*a1.PR_X,3),
            'real_pitch_YZ_mm':[46.,46.],
            'real_hole_diameter_mm':4.,
            'nominal_4_hole_centres_YZ_mm':pts,
            'radial_distance_from_PR_center_mm':round(math.hypot(23,23),2),
            'A1_added_outer_basket_boss_radius_mm':30.6,
            'difference_beyond_round_boss_mm':round(math.hypot(23,23)-30.6,2),
            'fastener_pilot_holes_modelled_in_A3':False,
            'real_rear_depth_with_mass_mm':38.,
            'A3_provisional_envelope_rear_mm':a1.PR_REAR,
            'status':'4_TROUS_AJOUTER_ET_PORTANCE_POUR_VIS_A_VERIFIER'
        })

    # Mounts on Waveshare rear face vs simplified modeled support.
    sx=14.85;lower=-14.85;upper=21.
    theoretical_side=math.hypot(sx,upper-lower)
    screen_fix={
        'real_lower_pitch_mm':29.5,'real_side_length_mm':38.5,
        'modeled_lower_pitch_mm':29.7,
        'modeled_side_length_mm':round(theoretical_side,3),
        'modeled_in_A3':3,
        'glass_outer_diameter_mm':55,
        'real_glass_overhang_mm_approx':2,
        'actual_bottom_glass_lip_not_continuous':True,
        'screen_center_z_mm':v6.SCREEN_Z,
        'status':'3_POSTS_EXISTENT_MAIS_ENTRAXES_ET_APPUI_REEL_A_REVOIR'
    }

    # Top 3 screw holes are not modeled: old A2 V6-derived clips remain!
    xvffix={
        'real_PCB_diameter_mm':100.5,'real_PCB_thickness_mm':1.1,
        'real_three_holes_diameter_mm':2.,
        'real_hole_triangle_distances_mm':[62.,62.,42.],
        'hole_center_XY_positions_measured':False,
        'A3_final_three_screw_posts_present':False,
        'A3_legacy_clip_pockets_present':True,
        'real_plug_footprint_mm':[33.,8.],
        'real_plug_horizontal_distance_from_PCB_center_mm_approx':18.,
        'real_plug_assembly_depth_below_board_mm_approx':20.,
        'connector_orientation_not_established':True,
        'status':'BLOQUANT_POUR_FIXER_LA_CARTE_ET_VALIDER_TOIT_CAISSON'
    }

    # Measure existing A3 planned base attachment hole locations and whether
    # new user-requested fasteners exist.
    screws=[]
    for x,y in a1.SCREWS:
        screws.append({
            'XY_mm':[round(x,3),round(y,3)],
            'distance_to_envelope_outer_boundary_mm':round(
                v6.PROFILE.boundary.distance(Point(x,y)),3),
            'distance_to_acoustic_F_mm':round(
                a1.F.distance(Point(x,y)),3)
        })
    base_fasteners={
        'A3_existing_base_shell_mounts_count':len(a1.SCREWS),
        'existing_XY':screws,
        'total_requested_base_shell_screws':6,
        'additional_lateral_screws_physically_generated':0,
        'rear_screws_have_local_wall_cutouts':True,
        'acoustic_enclosure_independent_mounts_requested':4,
        'acoustic_enclosure_independent_mounts_generated':0,
        'base_to_shell_peripheral_flush_tongue_generated':False,
        'cable_port_in_caisson_nominal_diameter_mm':4,
        'caisson_cable_passage_sealed_in_CAD':False,
        'status':'FIXATIONS_COQUE_ET_ETANCHEITE_CAISSON_INCOMPLETES'
    }

    bme={
        'real_PCB_xy_mm':[13.5,10.5],
        'real_height_including_plug_mm':19.,
        'existing_A3_BME_holder_present':False,
        'old_V6_holder_assumed_board_xy_mm':[20,15],
        'physical_air_contact_path_validated':False,
        'status':'SUPPORT_REFAIRE_ET_VERIFIER_AIR_EXTERIEUR'
    }
    # A1 audio 1-piece housing's rear power cut-out is only a hole in shell,
    # not an actual mounted electrical connector.
    rear_power={
        'A3_shell_cutout_center_XYZ_mm':[0,65,39],
        'A3_shell_cutout_dimensions_XYZ_mm':[20,22,10],
        'actual_connector_mount_present':False,
        'recess_and_attached_wire_envelope_known':False,
        'status':'PRISE_D_ALIMENTATION_NON_IMPLANTEE'
    }

    report={
        'study':'KIMIA V7 - A3 REFERENCE - mechanical integration gate R1',
        'date':'2026-12-13',
        'status':'AUDIT_SEULEMENT_NON_FABRICABLE',
        'exterior_A3_changed':False,
        'source_generators':[
            'generer_kimia_v7_audio_a1.py',
            'generer_kimia_v7_audio_a2_top.py',
            'generer_kimia_v7_audio_a3_design.py'],
        'solid_info':solid_info,
        'interface_overlap_mm3':interfaces,
        'nominal_air_volume_ml':{'gross':round(gross,2),
                                 'net_A1_proxy':round(net,2),
                                 'air_inside_solid_mm3':air_in_solid},
        'HP':hp_fixings,'PR':prfix,'screen':screen_fix,
        'XVF':xvffix,'ESP_vertical_A3_unchanged':esp_trials,
        'XVF_connector_orientation_sensitivity':xvfcases,
        'fixations_coque_socle_caisson':base_fasteners,
        'BME280':bme,'power_rear':rear_power,
        'independent_mounting_and_insertion_verified':False,
        'unmodelled_safety':[
            'real speaker shape and connector terminals connected',
            'passive radiators rear motion incl masses and real screws',
            'real XVF PCB 3 hole XY and microphone ducts',
            'XVF ribbon 20 mm connector depth and cable bend radius',
            'LCD actual PCB, ribbon connector and screw head clearance',
            'ESP attached connector height USB access and retention',
            'BME bracket 13.5x10.5 and vent paths',
            'six shell screws, four chamber fixing screws and flush tongue',
            'cable gland sealing acoustic enclosure',
            'rear power socket and inside plugs',
            'insertion sweep of assembled cable-connected components',
            'acoustic response and FDM print tolerance'],
    }
    path=out/'AUDIT_INTEGRATION_A3_R1.json'
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    # Present interpretable primary findings as a review document.
    lines=[
        '# KIMIA V7 — contrôle de passage / fixations A3, R1',
        '',
        '**Base contrôlée : A3 d’origine.** A1/A2/A3 non modifiés. Ce contrôle',
        '**n’homologue aucune pièce pour impression**. Il sépare les gabarits',
        'CAO des vrais relevés physiques et des supports encore inexistants.',
        '',
        '## Bilan chiffré (mm sauf volume)',
        '',
        '- Volume net ancien gabarit : %.2f ml (brut %.2f ml) — PAS volume final.'%(net,gross),
        '- HP : entraxes mesurés **55 × 55**, trous Ø4 ; A3 modèle **PCD %.1f** ; erreur **%.3f mm par trou**.'%(
            hp_model_pcd,hp_fixings['center_axis_error_per_hole_mm']),
        '- HP : ouverture socle A3 **Ø%.1f**, panier physique max **Ø69** : correspondance de section axiale à revoir.'%a1.HP_CUT,
        '- PR : 4 trous Ø4 par PR, entraxes Y/Z **46 × 46** ; aucun perçage de fixation prévu dans A3.',
        '- XVF : triangle des trous **62 / 62 / 42**, Ø2, **coordonnées XY non relevées** ; anciennes empreintes de clips ≠ trois vis.',
        '- LCD : support 3 M2 existe mais **29,7 / %.2f** contre mesures **29,5 / 38,5** ; appuis verre et nappes à revoir.'%theoretical_side,
        '- ESP : carte mesurée **64 × 28 × 13**, ancien support de la CAO non adapté à la vraie carte.',
        '- BME280 : carte **13,5 × 10,5**, connecteur inclus **19** ; support A3 final absent.',
        '- Coque/socle : 4 vis présentes, **6 demandées** ; caisson/socle : 0 fixation indépendante, **4 demandées**.',
        '- Passage câble du caisson **Ø4** encore non étanchéifié en CAO.',
        '',
        '## Interfaces et recouvrements des gabarits originaux',
    ]
    for key,value in interfaces.items():
        lines.append('- %s : %.3f mm³%s'%(
            key,value,' (contact prévu ou conflit à expertiser)' if value>.05 else ''))
    lines.extend(['','## Test du connecteur XVF — orientation inconnue',
                  'La photographie est vue de dessous : les variantes sont des ',
                  'hypothèses de position, **pas** une validation du montage.'])
    for row in xvfcases:
        lines.append('- %s : caisson **%.2f mm³**'%(
            row['hypothese'],row['caisson_intersection_mm3']))
    lines.extend(['','## Carte ESP verticale 64 mm : test dans A3 NON MODIFIÉ',
                  'Le test ne modifie pas le caisson et ignore fixations, nappes,']
                 + ['connecteurs et insertion.'])
    for row in esp_trials:
        lines.append('- Centre %s : %s'%(
            row['centre_XYZ_mm'],
            'gabarit nu sans collision' if row['tous_gabarits_sans_collision']
            else 'interférences '+str(row['gabarit_touche_piece'])))
    lines.extend(['','## Éléments bloquants avant tout nouveau caisson',
        '',
        '1. Positionner le XVF à partir de ses **3 trous réels** en fixant l’orientation du PCB et de la nappe ; intégrer les composants mesurés.',
        '2. Corriger l’implantation HP Ø55×55 mesurée et vérifier la section axiale réelle du panier Ø69 à travers l’ouverture.',
        '3. Ajouter **8 points de fixation PR** et leurs appuis/joints, vérifier accès vis et masse arrière réelle.',
        '4. Reprendre le support Waveshare 3×M2 à partir des cotes physiques et du verre.',
        '5. Refaire ESP/BME et prise arrière avec enveloppes **branchées**.',
        '6. Finaliser les **6 vis** coque/socle, les **4 vis caisson/socle**, rainure et le passage étanche du câble.',
        '7. Simuler insertion/démontage complet après correction, puis seulement optimiser la forme et volume du caisson.',
        '',
        '**Ne pas déplacer le HP ni créer de découpe pour XVF sur la seule base de ce rapport.**',
        ''
    ])
    (out/'RAPPORT_CONTROLE_A3_R1.md').write_text('\n'.join(lines),encoding='utf-8')
    # User can inspect relative part positions in 3D. Separate solids,
    # NOT a complete serviceable electromechanical assembly.
    proxy=cq.Compound.makeCompound([o.val() for o in (
        shell,base,caisson,retainer,hp,prs[0],prs[1],xvf)])
    cq.exporters.export(proxy,str(out/'00_A3_ASSEMBLAGE_GABARITS_R1.stl'))
    print('AUDIT_A3_R1_SUMMARY',json.dumps({
        'gross_ml':round(gross,2),'net_proxy_ml':round(net,2),
        'hp_base_collision_mm3':interfaces['HP_socle'],
        'hp_mount_error_mm':hp_fixings['center_axis_error_per_hole_mm'],
        'xvf_connector_scenarios':xvfcases,
        'esp_vertical_no_collision_positions':[
            z['centre_XYZ_mm'] for z in esp_trials if z['tous_gabarits_sans_collision']],
        'fixings_modelled':{
            'coque_socle':4,'caisson_socle':0,
            'XVF_three_screws':0,
            'PR_screws':0,'LCD_three_screws':3},
        'status':'AUDIT_INCOMPLETE_NOT_PRINT_READY'
    },ensure_ascii=False),flush=True)

if __name__=='__main__':go()
