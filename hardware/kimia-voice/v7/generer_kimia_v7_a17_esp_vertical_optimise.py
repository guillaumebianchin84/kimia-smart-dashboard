"""V7 A17 - correction d'apres croquis: 64 mm VERTICAUX, pas horizontaux.

Gabarit ESP32 nu: X=28, Y=13, Z=64 mm. ESP HORS de l'air acoustique,
à l'arrière du caisson, avec paroi arrière rétrécie LOCALEMENT.
Pas de percage pour la nappe XVF: toit non rehaussé dans sa projection XY,
sans cavité traversante ni logement XVF dans le caisson.

Prototype de conception. A3 et ses fichiers restent inchangés.
"""
import json
from pathlib import Path
from shapely.geometry import box
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'audio_a17_esp_vertical'
OUT.mkdir(exist_ok=True)
PCB_DIMS=(28.,13.,64.)      # X, Y, Z !!! 64 mm debout
PCB_CENTRE_Z=65.
PCB_CENTRES_Y=(51.,52.,53.)
MARGIN=2.
WALL=a1.WALL
ROOF_TARGETS=(95.,97.)
XVF_CONNECTOR_X=18. # approximate centre relative XVF, handedness unconfirmed
XVF_CONNECTOR_Y=v6.TOP_CENTER_Y
XVF_BOTTOM=v6.BODY_TOP+4.8-20.
CONNECTOR=a1.B(XVF_CONNECTOR_X,XVF_CONNECTOR_Y,
                v6.BODY_TOP+4.8-10.,8.,33.,20.)
# Right edge recess in the raised roof, OPEN to the side (no enclosed hole).
# Estimated connector footprint + safety: x >= 5, y=-30 .. 20.
TOP_MINX,TOP_MAXX=-36.,36.
TOP_FRONT=-43.

def vol(s):
    return s.val().Volume()

def create(board_y,roof_z):
    ch,air=a1.chamber()
    board=a1.B(0.,board_y,PCB_CENTRE_Z,*PCB_DIMS)
    # Back of the central acoustic chamber keeps a continuous sealed wall.
    # A LOCAL side-profile recession leaves the 28 mm wide PCB vertical.
    slot_front=board_y-PCB_DIMS[1]/2.-MARGIN
    slot_width=PCB_DIMS[0]+2*MARGIN
    low=PCB_CENTRE_Z-PCB_DIMS[2]/2.-MARGIN
    high=PCB_CENTRE_Z+PCB_DIMS[2]/2.+MARGIN
    notch=a1.B(0.,(slot_front+90.)/2,(low+high)/2,
               slot_width,90.-slot_front,high-low)
    guard=a1.B(0.,(slot_front-WALL+90.)/2,(low-WALL+high+WALL)/2,
               slot_width+2*WALL,90.-(slot_front-WALL),
               high-low+2*WALL)
    # Fill acoustic air only in narrow guard next to the eventual wall;
    # then remove exterior-board volume. No PCB inside caisson.
    ch=ch.union(air.intersect(guard)).cut(notch)
    air=air.cut(guard)
    # Raise broad upper surfaces, except the actual *projected* XVF plug
    # location; this remains a stepped roof, not a cut hole.
    rear_end=min(slot_front-WALL-1.,43.)
    roof_poly=a1.F.intersection(box(TOP_MINX,TOP_FRONT,TOP_MAXX,rear_end))
    roof_poly=roof_poly.difference(box(5.,-30.,100.,20.))
    roof_poly=roof_poly.buffer(-.15).buffer(.15)
    roof_inner=roof_poly.buffer(-WALL)
    assert not roof_poly.is_empty and not roof_inner.is_empty
    raised=a1.solid(roof_poly,a1.LOW_TOP-.3,roof_z-a1.LOW_TOP+.3)
    raised_air=a1.solid(roof_inner,a1.LOW_TOP-a1.CAP-.3,
                        roof_z-a1.CAP-(a1.LOW_TOP-a1.CAP)+.3)
    # Avoid adding walls into the existing acoustic air. The new upper
    # roof is joined to the original shell, cavity connected beneath.
    ch=ch.union(raised).cut(raised_air)
    air=air.union(raised_air)
    # Nominal cavity excludes all guard space.
    air=air.cut(guard)
    ch=ch.cut(notch).cut(air)
    return ch,air,board,roof_poly

def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    screen_support=a1.screen_retainer()
    base_ch,base_air=a1.chamber()
    occupied=hp.union(prs[0]).union(prs[1])
    baseline=(vol(base_air)-vol(base_air.intersect(occupied)))/1000.
    inherited={
        'HP':vol(base_ch.intersect(hp)),
        'PR_gauche':vol(base_ch.intersect(prs[0])),
        'PR_droit':vol(base_ch.intersect(prs[1])),
        'connecteur_XVF':vol(base_ch.intersect(CONNECTOR)),
    }
    output=[]; choice=None
    for board_y in PCB_CENTRES_Y:
        for roof_z in ROOF_TARGETS:
            ch,air,pcb,roof_poly=create(board_y,roof_z)
            pcb_hits={
                'coque':vol(pcb.intersect(shell)),
                'caisson':vol(pcb.intersect(ch)),
                'HP':vol(pcb.intersect(hp)),
                'PR_gauche':vol(pcb.intersect(prs[0])),
                'PR_droit':vol(pcb.intersect(prs[1])),
                'ecran':vol(pcb.intersect(screen)),
                'connecteur_XVF':vol(pcb.intersect(CONNECTOR)),
                'carte_XVF':vol(pcb.intersect(xvf)),
            }
            ch_hits={
                'coque':vol(ch.intersect(shell)),
                'HP':vol(ch.intersect(hp)),
                'PR_gauche':vol(ch.intersect(prs[0])),
                'PR_droit':vol(ch.intersect(prs[1])),
                'connecteur_XVF':vol(ch.intersect(CONNECTOR)),
                'carte_XVF':vol(ch.intersect(xvf)),
                'ecran':vol(ch.intersect(screen)),
                'support_ecran':vol(ch.intersect(screen_support))
            }
            air_in_solid=vol(air.intersect(ch))
            net=(vol(air)-vol(air.intersect(occupied)))/1000.
            pcb_ok=all(v<.05 for v in pcb_hits.values())
            # Pass means no NEW collisions relative to initial mechanical
            # A1 (some legacy PR flange/body interfaces are not resolved).
            new_bad={k:round(max(0.,v-inherited[k]),3)
                     for k,v in ch_hits.items() if k in inherited}
            introduced_bad=sum(v>.05 for v in new_bad.values())+sum(
                ch_hits[k]>.05 for k in ('coque','carte_XVF','ecran','support_ecran'))
            score=(pcb_ok and introduced_bad==0, net)
            row={
                'pcb_center_xyz_mm':[0.,board_y,PCB_CENTRE_Z],
                'PCB_dim_XYZ_mm':list(PCB_DIMS),'roof_z_mm':roof_z,
                'roof_width_max_mm':TOP_MAXX-TOP_MINX,
                'air_net_ml':round(net,2),'baseline_net_ml':round(baseline,2),
                'delta_net_ml':round(net-baseline,2),
                'PCB_collision_mm3':{k:round(v,3) for k,v in pcb_hits.items()},
                'chamber_collision_mm3':{k:round(v,3) for k,v in ch_hits.items()},
                'introduced_collision_mm3':new_bad,
                'air_intersect_wall_mm3':round(air_in_solid,3),
                'pcb_clear':pcb_ok,'introduced_collision_count':introduced_bad,
                'print_ready':False,
            }
            output.append(row)
            print('A17_CANDIDATE',json.dumps(row,ensure_ascii=False),flush=True)
            if choice is None or score>choice[0]:
                choice=(score,row,ch,pcb,air,roof_poly)
    if choice is None:raise RuntimeError('No candidate')
    _,best,ch,pcb,air,_=choice
    parts=[
        ('00_KIMIA_A17_ASSEMBLAGE',cq.Compound.makeCompound([
            shell.val(),a1.base().val(),ch.val(),pcb.val(),hp.val(),
            prs[0].val(),prs[1].val(),xvf.val()])),
        ('01_CAISSON_A17',ch),('02_ESP32_VERTICAL_64MM',pcb),
        ('03_COQUE_A3_IDENTIQUE',shell),('04_HP_CE70PR',hp),
        ('05_PR_GAUCHE',prs[0]),('06_PR_DROIT',prs[1]),
        ('07_XVF3800',xvf),('08_CONNECTEUR_XVF_HYPOTHESE',CONNECTOR)
    ]
    for name,obj in parts:
        cq.exporters.export(obj,str(OUT/(name+'.stl')))
        if name.startswith('00_') or name.startswith('01_'):
            cq.exporters.export(obj,str(OUT/(name+'.step')))
    report={
        'status':'ETUDE_3D_NON_VALIDEE_IMPRESSION',
        'design':'ESP vertical 64mm Z, 28mm X, 13mm Y, caisson reduit localement arriere et agrandi en haut sans trou XVF',
        'exterior_A3_unchanged':True,
        'selected':best,'candidates':output,
        'selected_valid_geometry':best['pcb_clear'] and best['introduced_collision_count']==0 and best['air_intersect_wall_mm3']<.05,
        'baseline_legacy_overlaps_mm3':inherited,
        'notes':['trou XVF non ajouté; plafond localement moins haut si fiche descend',
                 'position connecteur XVF côté +/-X reste à confirmer',
                 'volume géométrique nominal, pas caractérisation acoustique'],
        'limitations':['étanchéité des surfaces, raccordements et parois a vérifier',
                       'fixations ESP, branchements et câbles manquants',
                       'volume utile réel et excursion PR/HP non vérifiés',
                       'montage et démontage non étudiés',
                       'support 3D seulement, pas STL à imprimer'],
    }
    (OUT/'AUDIT_A17.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('A17_SUMMARY',json.dumps({'selected_y':best['pcb_center_xyz_mm'][1],
                'roof_z':best['roof_z_mm'],'net_ml':best['air_net_ml'],
                'pcb_clear':best['pcb_clear'],'introduced_collision_count':
                best['introduced_collision_count']},ensure_ascii=False),flush=True)

if __name__=='__main__':run()
