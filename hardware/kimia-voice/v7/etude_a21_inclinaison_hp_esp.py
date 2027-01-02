"""A21: test IDEA 'avancer + relever tres legerement le HP vers l'avant'.
Comparison ONLY. No changes to A3 exterior, no pretend mounting completion.
Angles front of HP UP are negative rotation about X in this CAD Y axis.
Pivot at rear flange edge keeps rear edge at its nominal mounting Z.
"""
from pathlib import Path
import json, math
import cadquery as cq
import etude_a18_vis_arriere_esp_vertical as a18
import etude_a19_paroi_locale_esp_vertical as a19

a1=a19.a1;v6=a19.v6
out=Path(__file__).parent/'etude_a21_inclinaison_hp'
out.mkdir(exist_ok=True)
def h(a,b):return round(a.val().intersect(b.val()).Volume(),3)

def run():
    a19.a3.a2.original_shell=a19.a3.design_shell
    shell=a19.a3.a2.smooth_shell()
    base=a1.base()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    original,_=a1.chamber()
    ch18,air18,pcb=a18.chamber(0.,53.,65.)
    ch19,air19,pcb=a19.chamber(0.,53.,65.)
    records=[]
    for shift in (0.,.5,1.,2.):
        for deg in (0.,1.,2.,3.,-1.,-2.,-3.):
            # IMPORTANT: Negative X rotation raises the side of the HP near
            # screen/front at Y<HP_Y. Positive rotates front DOWN.
            angle=-deg
            shifted=hp.translate((0,-shift,0))
            pivot_y=a1.HP_Y-shift+35.
            hpo=shifted.rotate((0,pivot_y,0),(1,pivot_y,0),angle)
            row={
                'avance_vers_avant_mm':shift,
                'avant_releve_angle_deg':deg,
                'avant_releve_ecart_70mm_mm':round(70.*math.sin(math.radians(deg)),3),
                'hp_caisson_3p5_mm_mm3':h(hpo,ch18),
                'hp_caisson_paroi_locale_2p1_mm_mm3':h(hpo,ch19),
                'hp_PR_gauche_mm3':h(hpo,prs[0]),
                'hp_PR_droite_mm3':h(hpo,prs[1]),
                'hp_ESP32_vertical_mm3':h(hpo,pcb),
                'hp_socle_A3_plat_mm3':h(hpo,base),
                'hp_coque_A3_mm3':h(hpo,shell),
                'hp_ecran_mm3':h(hpo,screen),
            }
            records.append(row)
            print('A21_CASE',json.dumps(row,ensure_ascii=False),flush=True)
    # Choose clearly suitable only if HP fits chamber, PR, ESP, and shell.
    filtered=[r for r in records if r['avant_releve_angle_deg']>0
              and r['hp_caisson_3p5_mm_mm3']<.05
              and r['hp_PR_gauche_mm3']<.05
              and r['hp_PR_droite_mm3']<.05
              and r['hp_coque_A3_mm3']<.05
              and r['hp_ESP32_vertical_mm3']<.05]
    report={
        'reference':'A3 exterior unchanged',
        'study':'avancer HP et relever bord vers ecran avec angles 1..3 deg, alternative front baisse also documented',
        'tilt_pivot':'rear edge at Y HP_Y+35 and Z0',
        'status':'GEOMETRIC_STUDY_ONLY_NON_PRINTABLE',
        'relevant_background':'A19 with local acoustic wall 2.1mm at Z<44.6 passes bare PCB and nominal HP',
        'CAD_limitations':[
            'inclined flange cannot seal on existing FLAT base without new tapered annular support, fixing axes, corresponding grille and gasket geometry',
            'HP envelope is conservative cylindrical, not actual manufacturer STEP geometry',
            'the original A3 speaker screw pitch and basket entrance are not physically validated',
            'PR flange overlaps inherited from A3',
            'ESP attached wire and rear power socket still unknown',
            'XVF three mounting holes and actual connector rotation not modeled'],
        'comparison':records,
        'positive_tilt_without_extra_CH18_PR_ESP_shell_collisions':filtered
    }
    (out/'AUDIT_A21_INCLINAISON_HP.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    lines=[
        '# Essai A21 — avancer et incliner légèrement le HP',
        '',
        'La valeur positive de la colonne `avant_releve_angle_deg` signifie',
        '**bord avant du HP plus haut que le bord arrière**. La pente',
        'pour une bride de 70 mm vaut ~1,22 mm à 1°, 2,44 mm à 2°, 3,66 mm à 3°.',
        '',
        '**Attention : sur cette orientation, l’aimant remonte mais bascule',
        'aussi légèrement vers l’arrière.** Il faut mesurer le conflit avec',
        'le caisson et non présumer que l’inclinaison donne du jeu.',
        '',
        '| Avance mm | Avant relevé ° | HP/paroi 3,5 mm mm³ | HP/paroi locale 2,1 mm mm³ | HP/socle plat mm³ | HP/PR mm³ |',
        '|---:|---:|---:|---:|---:|---:|'
    ]
    for row in records:
        if row['avant_releve_angle_deg']>=0:
            lines.append('| %g | %g | %.2f | %.2f | %.2f | %.2f |'%(
                row['avance_vers_avant_mm'],row['avant_releve_angle_deg'],
                row['hp_caisson_3p5_mm_mm3'],
                row['hp_caisson_paroi_locale_2p1_mm_mm3'],
                row['hp_socle_A3_plat_mm3'],
                row['hp_PR_gauche_mm3']+row['hp_PR_droite_mm3']))
    lines.extend(['','## Bilan','',
                  str(len(filtered))+' options avec avant relevé sans conflit dans les gabarits contrôlés (hors socle de support à incliner).',
                  'Ne pas utiliser ce résultat pour imprimer : **le socle plat et la bride inclinée ne sont pas un assemblage étanche**.',
                  'Le rapport JSON contient également les angles de signe opposé pour comparer le sens de bascule.',
                  ''])
    (out/'RAPPORT_A21_INCLINAISON_HP.md').write_text('\n'.join(lines),encoding='utf-8')
    print('A21_SUMMARY',json.dumps({'toutes_variantes':len(records),'favorable_count':len(filtered),'favorable':filtered},ensure_ascii=False),flush=True)
if __name__=='__main__':run()
