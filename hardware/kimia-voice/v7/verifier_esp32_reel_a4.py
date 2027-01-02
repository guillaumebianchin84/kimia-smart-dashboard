"""V7 A4: diagnostic d'encombrement de l'ESP32 nu, SANS changer la CAO A3.

Lancer depuis le depot: python hardware/kimia-voice/v7/verifier_esp32_reel_a4.py

Important: les 20 mm sous le PCB XVF sont MESURES; leur empreinte XY ne
l'est pas. Ce script produit des candidats, pas une validation physique.
Ne PAS utiliser ce fichier pour fabriquer une fixation définitive.
"""
import json
from pathlib import Path
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1 = a3.a1
v6 = a3.v6

# Modules physiques mesures le 13/12/2026.
ESP_LENGTH, ESP_WIDTH = 64.0, 28.0
ESP_HEIGHT = 13.0       # hauteur jusqu'aux pins; cable exclu
ESP_SUPPORT_T = 2.0     # HYPOTHESE support/jeu: pas une mesure
XVF_UNDERSIDE = 20.0    # mesure PCB XVF -> bout connecteur fiche branchee
XVF_CONNECTOR_XY = None # PAS DE COORDONNEES MESUREES: aucun faux test de collision
# Analyse de sensibilite SEULEMENT: projection XY supposee de la fiche et de
# sa sortie de cable. Ces dimensions/positions ne viennent PAS des mesures.
CONNECTOR_SCENARIOS = {
    'hypothese_connecteur_vers_avant_y_moins_25': (0., -25., 20., 20.),
    'hypothese_connecteur_central_y_0': (0., 0., 20., 20.),
    'hypothese_connecteur_vers_arriere_y_plus_25': (0., 25., 20., 20.),
}
CONNECTOR_MARGIN_XY = 3.0  # garde theorique suppl. autour fiche
# Mesure utilisateur 13/12/2026 : connecteur 33 x 8 mm,
# environ 18 mm du centre du XVF. Photo verso USB-C a droite, nappe en bas:
# apres orientation USB-C vers +Y, la nappe se trouve sur l'axe +/-X
# (la face verso peut inverser le signe de X). La longueur 33 suit Y.
# Ici les centres sont en repere CAO simplifie suppose concentrique ;
# garder deux signes et une incertitude sur le centre.
MEASURED_CONNECTOR_SCENARIOS = {
    'photo_x_plus18_y0': (+18., 0., 8., 33.),
    'photo_miroir_x_moins18_y0': (-18., 0., 8., 33.),
    'incertitude_x_plus15_y0': (+15., 0., 8., 33.),
    'incertitude_x_plus21_y0': (+21., 0., 8., 33.),
    'incertitude_x_moins15_y0': (-15., 0., 8., 33.),
    'incertitude_x_moins21_y0': (-21., 0., 8., 33.),
}


# Cotes du generateur A1/A3 (repere en mm).
SHELF_TOP = a1.LOW_TOP
SIDE_LOBE_TOP = a1.HIGH_TOP
XVF_PCB_BOTTOM = v6.BODY_TOP + 4.8   # position enveloppe du modele, hypothese
XVF_CONNECTOR_BOTTOM = XVF_PCB_BOTTOM - XVF_UNDERSIDE

# La carte a plat a besoin de 13 mm + 2 mm d'appui au-dessus du toit.
BOARD_BOTTOM = SHELF_TOP + ESP_SUPPORT_T
BOARD_TOP = BOARD_BOTTOM + ESP_HEIGHT

def block(x, y, orientation):
    sx, sy = ((ESP_WIDTH, ESP_LENGTH) if orientation == 'longitudinal_y'
              else (ESP_LENGTH, ESP_WIDTH))
    return (cq.Workplane('XY').box(sx, sy, ESP_HEIGHT)
            .translate((x,y,(BOARD_BOTTOM+BOARD_TOP)/2)))

def connector_xy_overlap(x, y, orientation, scenario):
    """Collision de projections XY, uniquement si les volumes Z se recouvrent."""
    cx,cy,cw,ch = scenario
    bx,by = ((ESP_WIDTH,ESP_LENGTH) if orientation == 'longitudinal_y'
             else (ESP_LENGTH,ESP_WIDTH))
    return (abs(x-cx) < (bx+cw)/2 + CONNECTOR_MARGIN_XY and
            abs(y-cy) < (by+ch)/2 + CONNECTOR_MARGIN_XY)

def evaluate():
    # Coque/caisson physiques CAO; on ne touche ni aux générateurs ni aux STL.
    shell = a3.design_shell().val()
    chamber = a1.chamber()[0].val()
    # Recherche simple sur 2 orientations et déplacements de 5 mm.
    # Les boites ESP incluent l'encombrement 13mm mais pas les cables.
    candidates = []
    for orient in ('longitudinal_y','transversal_x'):
        for x in range(-30, 31, 5):
            for y in range(-35, 36, 5):
                b = block(x,y,orient).val()
                hit_shell = b.intersect(shell).Volume()
                hit_chamber = b.intersect(chamber).Volume()
                if hit_shell < .05 and hit_chamber < .05:
                    candidates.append({
                        'centre_xy_mm':[x,y], 'orientation':orient,
                        'shell_intersection_mm3':round(hit_shell,3),
                        'chamber_intersection_mm3':round(hit_chamber,3),
                        'connector_xy_status':'NON VERIFIE',
                    })
    # Les scénarios ne fournissent aucune preuve de la position réelle
    # de la fiche : ils délimitent les mesures nécessaires.
    sensitivity={}
    for name,scenario in CONNECTOR_SCENARIOS.items():
        viable=[c for c in candidates if not connector_xy_overlap(
            *c['centre_xy_mm'],c['orientation'],scenario)]
        sensitivity[name]={
            'connector_proxy_xy_mm':list(scenario),
            'margin_each_side_mm':CONNECTOR_MARGIN_XY,
            'viable_positions_if_proxy_true':len(viable),
            'viable_centres_xy_mm':[c['centre_xy_mm'] for c in viable],
        }
    photo_sensitivity={}
    for name,scenario in MEASURED_CONNECTOR_SCENARIOS.items():
        viable=[cc for cc in candidates if not connector_xy_overlap(
            *cc['centre_xy_mm'],cc['orientation'],scenario)]
        photo_sensitivity[name]={
            'connector_proxy_xy_mm':list(scenario),
            'margin_each_side_mm':CONNECTOR_MARGIN_XY,
            'viable_positions_if_proxy_true':len(viable),
            'viable_centres_xy_mm':[cc['centre_xy_mm'] for cc in viable],
        }
    report = {
        'scope':'A4 ESP32 nu; coque V7 A3 sans modification',
        'dimensions_exterieures_mm':[132.135,133.857,117.0],
        'esp_real_mm':[ESP_LENGTH,ESP_WIDTH,ESP_HEIGHT],
        'esp_support_thickness_mm_hypothesis':ESP_SUPPORT_T,
        'esp_z_bounds_mm':[BOARD_BOTTOM,BOARD_TOP],
        'xvf_board_z_model_mm':XVF_PCB_BOTTOM,
        'xvf_rear_connector_depth_measured_mm':XVF_UNDERSIDE,
        'xvf_connector_end_z_model_mm':XVF_CONNECTOR_BOTTOM,
        'z_overlap_if_same_xy_mm':round(max(0,min(BOARD_TOP,XVF_PCB_BOTTOM)-max(BOARD_BOTTOM,XVF_CONNECTOR_BOTTOM)),3),
        'xvf_connector_xy_not_measured':True,
        'candidates_clear_shell_and_chamber':candidates,
        'connector_sensitivity_NOT_MEASURED':sensitivity,
        'connector_photo_measured_size_estimated_centre':photo_sensitivity,
        'status':'GEOMETRIC_SCREENING_ONLY_NOT_PRINT_VALIDATED',
        'pending':[
            'position XY et largeur du connecteur XVF le plus bas, prise branchee',
            'chemin et rayon de courbure de la nappe et faisceaux',
            'position des ports et prises ESP cables raccordes',
            'fixation du PCB, acces au demontage et vibrations',
            'passage de la carte lors du montage par dessous',
            'gabarit ESP complet et trois fixations XVF definitives',
        ],
    }
    out=Path(__file__).resolve().parent/'AUDIT_ESP32_A4_RESULTAT.json'
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k != 'candidates_clear_shell_and_chamber'},
                     indent=2,ensure_ascii=False))
    print('POSITIONS CANDIDATES (SANS TEST CONNECTEUR XVF):',len(candidates))
    for label,info in sensitivity.items():
        print('SCENARIO',label,':',info['viable_positions_if_proxy_true'],
              'positions restantes', info['viable_centres_xy_mm'])
    for label,info in photo_sensitivity.items():
        print('PHOTO_XVF',label,':',info['viable_positions_if_proxy_true'],
              'positions restantes', info['viable_centres_xy_mm'])
    print('Sortie:',out)
    return report

if __name__ == '__main__':
    evaluate()
