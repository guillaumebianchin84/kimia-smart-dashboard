"""V7 A14 - Prototype de paroi arrière échancrée à mi-hauteur.

Architecture conforme au souhait : ESP32 vertical dans l'espace électronique,
à l'extérieur du volume acoustique. La paroi arrière du caisson est évidée
uniquement dans la hauteur de la carte (et non de haut en bas).
Le toit est rehaussé au centre dans l'ancien emplacement ESP.
Aucune modification de A1/A2/A3 ni de la silhouette externe.
Cette étude ne fournit PAS encore une pièce imprimable.
"""
import json
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1; v6=a3.v6
OUT=Path(__file__).parent/'audio_a14_esp_arriere'
OUT.mkdir(exist_ok=True)
PCB_DIMS=(64.,13.,28.)             # vrai gabarit ESP nu, 64X,13Y,28Z
PCB_X=0.
PCB_Z=65.
PCB_CENTRES_Y=(35.,39.,43.,47.,51.)
PCB_CLEARANCE=2.
WALL=a1.WALL
EXT_TOP=93.                  # toit acoustique local, ancien centre Z80
XTOP_MIN,XTOP_MAX=-20.,11.  # la prise XVF nominale se trouve en X+18
YTOP_MIN,YTOP_MAX=-41.,31.
XVF_XY_CENTRE=(18.,v6.TOP_CENTER_Y)
def wrap(shape):
    return shape.val() if isinstance(shape,cq.Workplane) else shape

def chamber_with_board(board_y,roof_z=EXT_TOP):
    caisson,air=a1.chamber()
    # Plaque supérieure centrale : ne touche pas les lobes des PR.
    top=a1.F.intersection(box(XTOP_MIN,YTOP_MIN,XTOP_MAX,YTOP_MAX))
    if top.geom_type != 'Polygon' or top.is_empty:raise ValueError('top invalid')
    top_inner=top.buffer(-WALL)
    ext=a1.solid(top,a1.LOW_TOP-.3,roof_z-a1.LOW_TOP+.3)
    extra_air=a1.solid(top_inner,a1.LOW_TOP-a1.CAP-.3,
                       roof_z-a1.CAP-(a1.LOW_TOP-a1.CAP)+.3)
    caisson=caisson.union(ext)
    air=air.union(extra_air)
    caisson=caisson.cut(extra_air)
    # Encoche OUVERTE derrière, de la taille du PCB + 2mm par côté,
    # uniquement en z=49..81. Contrairement à A12/A13, on garde le
    # volume sous et au-dessus de l'ESP32.
    min_y=board_y-PCB_DIMS[1]/2-PCB_CLEARANCE
    slot_z0=PCB_Z-PCB_DIMS[2]/2-PCB_CLEARANCE
    slot_z1=PCB_Z+PCB_DIMS[2]/2+PCB_CLEARANCE
    slot_x=PCB_DIMS[0]+2*PCB_CLEARANCE
    notch=a1.B(0.,(min_y+90.)/2,(slot_z0+slot_z1)/2,
               slot_x,90.-min_y,slot_z1-slot_z0)
    # Réserve d'épaisseur en continu autour de la découpe : ceci ne forme
    # pas une enceinte autour de l'ESP, simplement un rebord acoustique.
    safety=a1.B(0.,(min_y-WALL+90.)/2,(slot_z0-WALL+slot_z1+WALL)/2,
                slot_x+2*WALL,90.-(min_y-WALL),
                slot_z1-slot_z0+2*WALL)
    reinforcement=air.intersect(safety)
    caisson=caisson.union(reinforcement).cut(notch)
    # L'air est retranché au voisinage de l'évidement : il ne doit pas
    # communiquer avec l'ouverture électronique.
    air=air.cut(safety)
    pcb=a1.B(PCB_X,board_y,PCB_Z,*PCB_DIMS)
    return caisson,air,pcb,notch

def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    conn=a1.B(XVF_XY_CENTRE[0],XVF_XY_CENTRE[1],
              v6.BODY_TOP+4.8-10.,8.,33.,20.)
    ref_caisson,ref_air=a1.chamber()
    occupied=hp.union(prs[0]).union(prs[1])
    ref_net=(ref_air.val().Volume()-ref_air.intersect(occupied).val().Volume())/1000
    ref_hardware={label:ref_caisson.intersect(shape).val().Volume()
                  for label,shape in [
                    ('hp',hp),('pr_left',prs[0]),('pr_right',prs[1]),
                    ('xvf_conn',conn),('shell',shell)]}
    output=[]
    best=None
    for y in PCB_CENTRES_Y:
        ch,air,pcb,notch=chamber_with_board(y)
        pcb_hits={key:pcb.intersect(shape).val().Volume()
                  for key,shape in [
                    ('shell',shell),('chamber',ch),('hp',hp),
                    ('pr_left',prs[0]),('pr_right',prs[1]),
                    ('screen',screen),('xvf_conn',conn)]}
        hardware={key:ch.intersect(shape).val().Volume()
                  for key,shape in [
                    ('shell',shell),('hp',hp),('pr_left',prs[0]),
                    ('pr_right',prs[1]),('screen',screen),
                    ('xvf_board',xvf),('xvf_conn',conn)]}
        net=(air.val().Volume()-air.intersect(occupied).val().Volume())/1000
        # The original A1 speaker overlap is already present in A3,
        # so call these existing overlaps 'baseline', not new collisions.
        new_hardware={k:round(max(0.,v-ref_hardware.get(k,0.)),2)
                      for k,v in hardware.items() if k in ref_hardware}
        valid_pcb=all(v<.05 for v in pcb_hits.values())
        row={
            'centre_esp_xyz_mm':[PCB_X,y,PCB_Z],
            'roof_central_z_mm':EXT_TOP,
            'air_net_ml_estimated':round(net,2),
            'baseline_same_method_ml':round(ref_net,2),
            'difference_ml':round(net-ref_net,2),
            'pcb_intersections_mm3':{k:round(v,2) for k,v in pcb_hits.items()},
            'chamber_intersections_mm3':{k:round(v,2) for k,v in hardware.items()},
            'additional_intersections_over_baseline_mm3':new_hardware,
            'pcb_clear_envelope':valid_pcb,
            'final_mfg_valid':False}
        output.append(row)
        print('A14_CANDIDATE',json.dumps(row,ensure_ascii=False),flush=True)
        if valid_pcb and (best is None or net>best[0]):best=(net,y,ch,pcb,air)
    if best:
        net,y,ch,pcb,air=best
        for name,obj in [('01_CAISSON_INTERNE_A14',ch),
                         ('02_ESP32_VERTICAL_GABARIT',pcb),
                         ('03_COQUE_A3_NON_MODIFIEE',shell),
                         ('04_HP_CE70PR_GABARIT',hp),
                         ('05_PASSIF_GAUCHE',prs[0]),
                         ('06_PASSIF_DROIT',prs[1]),
                         ('07_XVF3800_GABARIT',xvf)]:
            cq.exporters.export(obj,str(OUT/(name+'.stl')))
        asm=cq.Compound.makeCompound([wrap(o) for o in
            (shell,a1.base(),ch,pcb,hp,prs[0],prs[1],xvf)])
        cq.exporters.export(asm,str(OUT/'00_KIMIA_A14_ASSEMBLAGE.stl'))
        cq.exporters.export(asm,str(OUT/'00_KIMIA_A14_ASSEMBLAGE.step'))
    report={'status':'ETUDE_3D_SEULEMENT_NON_IMPRIMABLE',
            'exterior_A3_unchanged':True,
            'architecture':'ESP32 vertical derrière la paroi arrière localement échancrée, externe au volume acoustique, toit central rehaussé',
            'candidates':output,'best_export_y':best[1] if best else None,
            'limitations':['gabarits HP/PR simplifiés et collisions héritées A1',
              'câbles ESP et XVF non modélisés','jeu et fixation carte non fabriqués',
              'étanchéité CAO non validée','sous-assemblages/insertion non vérifiés',
              'gabarits mécanique et transducteurs à confirmer avant impression']}
    (OUT/'AUDIT_A14.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('A14_SUMMARY',json.dumps({'positions_esp_sans_collision':sum(r['pcb_clear_envelope'] for r in output),
                               'best_y':report['best_export_y'],
                               'best_net':round(best[0],2) if best else None},ensure_ascii=False),flush=True)
if __name__=='__main__':run()
