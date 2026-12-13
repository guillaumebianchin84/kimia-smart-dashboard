"""KIMIA V7 A15 -- interpretation du CROQUIS de Guillaume (13/12/2026).

A3: silhouette, display and lateral passive radiators are never modified.
1) ESP32-S3 naked board 64x28x13 mm, rear vertical (64 along X).
2) Small LOCAL rear opening near the lower PCB, no enclosure for electronics.
3) Roof and acoustic ceiling grow across the upper unused shelf.
4) Avoid the XVF ribbon connector, measured 33x8, ~18mm off XVF centre,
   extends 20 mm below its PCB; XY sign is a modelling assumption.

Preview only. This run measures a geometrical nominal air volume, not acoustic
frequency response, waterproofing, fixings, print quality or cable routing.
"""
import json
from pathlib import Path
from shapely.geometry import box
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'audio_a15_croquis'
OUT.mkdir(exist_ok=True)
PCB_X,PCB_Y,PCB_Z=0.,39.,65.
PCB_SIZE=(64.,13.,28.)
CLEARANCE=2.
WALL=a1.WALL
XVF_PLUG_X=18.
XVF_PLUG_Y=v6.TOP_CENTER_Y
XVF_PLUG_W,XVF_PLUG_L=8.,33.
XVF_PLUG_BOTTOM=v6.BODY_TOP+4.8-20. # measured depth, model PCB elevation
XVF_PLUG_CLEARANCE=3. # horizontal extra; no made-up true footprint
# Different roof extents. Side lobes and side PR reliefs remain as A1.
OPTIONS=[
    {'name':'A15_1','roof_z':92.,'extension_half_width':19.,'rear_end':39.},
    {'name':'A15_2','roof_z':94.,'extension_half_width':22.,'rear_end':39.},
    {'name':'A15_3','roof_z':95.,'extension_half_width':23.,'rear_end':43.},
    {'name':'A15_4','roof_z':96.,'extension_half_width':24.,'rear_end':43.},
]
ESP=a1.B(PCB_X,PCB_Y,PCB_Z,*PCB_SIZE)
XVF_PLUG=a1.B(XVF_PLUG_X,XVF_PLUG_Y,
    (XVF_PLUG_BOTTOM+v6.BODY_TOP+4.8)/2,
    XVF_PLUG_W,XVF_PLUG_L,20.)

def volume(obj):
    return obj.val().Volume()

def build(opt):
    chamber,air=a1.chamber()
    roof=opt['roof_z']; half=opt['extension_half_width']; rear_end=opt['rear_end']
    # Preserve the full A1 acoustic chamber around PRs, and only add upwards
    # a roof extension on the *previously occupied* electronics shelf.
    profile=a1.F.intersection(box(-half,-43.,half,rear_end))
    assert not profile.is_empty
    inner=profile.buffer(-WALL)
    new_outer=a1.solid(profile,a1.LOW_TOP-.3,roof-a1.LOW_TOP+.3)
    new_air=a1.solid(inner,a1.LOW_TOP-a1.CAP-.3,
                     roof-a1.CAP-(a1.LOW_TOP-a1.CAP)+.3)
    chamber=chamber.union(new_outer)
    air=air.union(new_air)

    # Narrow rear slot confined to ESP vertical z range, not a deep cavity.
    slot_z0=PCB_Z-PCB_SIZE[2]/2-CLEARANCE
    slot_z1=PCB_Z+PCB_SIZE[2]/2+CLEARANCE
    slot_x=PCB_SIZE[0]+2*CLEARANCE
    slot_front=PCB_Y-PCB_SIZE[1]/2-CLEARANCE
    slot=a1.B(0.,(slot_front+90.)/2,(slot_z0+slot_z1)/2,
              slot_x,90.-slot_front,slot_z1-slot_z0)
    # A sealable wall rim near slot: preserve the acoustic cavity *outside*
    # this guard without putting the ESP itself inside a pocket.
    guard_z0=slot_z0-WALL
    guard_z1=slot_z1+WALL
    rear_guard=a1.B(0.,(slot_front-WALL+90.)/2,(guard_z0+guard_z1)/2,
                    slot_x+2*WALL,90.-(slot_front-WALL),guard_z1-guard_z0)
    air=air.cut(rear_guard)
    # Material for acoustic guard wall is only added where the original air
    # was, then slotted through electronic zone; intersect with outer volume
    # and keep connection to chamber.
    chamber=chamber.union(new_outer.intersect(rear_guard))
    chamber=chamber.cut(slot)

    # XVF socket is physically lower than newly raised roof. Reserve its
    # nominal occupied space + guard. The guard excludes cavity air and
    # creates material under the connector cut, retaining a sealed boundary.
    socket_xy_margin=XVF_PLUG_CLEARANCE
    socket_w=XVF_PLUG_W+2*socket_xy_margin
    socket_l=XVF_PLUG_L+2*socket_xy_margin
    socket_bot=XVF_PLUG_BOTTOM-2.  # additional vertical bottom clearance
    socket_top=roof+2.
    socket_cut=a1.B(XVF_PLUG_X,XVF_PLUG_Y,(socket_bot+socket_top)/2,
                    socket_w,socket_l,socket_top-socket_bot)
    socket_guard=a1.B(XVF_PLUG_X,XVF_PLUG_Y,
                        (socket_bot-WALL+socket_top)/2,
                        socket_w+2*WALL,socket_l+2*WALL,
                        socket_top-(socket_bot-WALL))
    air=air.cut(socket_guard)
    chamber=chamber.cut(socket_cut)

    # Carve the proposed air from the actual chamber solid, rather than
    # counting a virtual air volume hidden inside plastic. The air envelope
    # has been excluded from both rear and socket safety zones.
    chamber=chamber.cut(air).cut(slot).cut(socket_cut)
    return chamber,air,slot

def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    screen_support=a1.screen_retainer()
    base_ch,base_air=a1.chamber()
    occupied=hp.union(prs[0]).union(prs[1])
    baseline=(volume(base_air)-volume(base_air.intersect(occupied)))/1000.
    inherited={
        'caisson/PR_gauche':volume(base_ch.intersect(prs[0])),
        'caisson/PR_droit':volume(base_ch.intersect(prs[1])),
        'caisson/XVF_connecteur':volume(base_ch.intersect(XVF_PLUG)),
        'caisson/HP':volume(base_ch.intersect(hp))
    }
    evaluations=[]
    pick=None
    for opt in OPTIONS:
        ch,air,slot=build(opt)
        pcb_hits={
            'ESP/caisson':volume(ESP.intersect(ch)),
            'ESP/coque':volume(ESP.intersect(shell)),
            'ESP/HP':volume(ESP.intersect(hp)),
            'ESP/PR_gauche':volume(ESP.intersect(prs[0])),
            'ESP/PR_droit':volume(ESP.intersect(prs[1])),
            'ESP/ecran':volume(ESP.intersect(screen)),
            'ESP/connecteur_XVF':volume(ESP.intersect(XVF_PLUG)),
        }
        intersections={
            'caisson/coque':volume(ch.intersect(shell)),
            'caisson/HP':volume(ch.intersect(hp)),
            'caisson/PR_gauche':volume(ch.intersect(prs[0])),
            'caisson/PR_droit':volume(ch.intersect(prs[1])),
            'caisson/XVF_PCB':volume(ch.intersect(xvf)),
            'caisson/XVF_connecteur':volume(ch.intersect(XVF_PLUG)),
            'caisson/ecran':volume(ch.intersect(screen)),
            'caisson/support_ecran':volume(ch.intersect(screen_support)),
        }
        # A check for false volume accounting: theoretical air should not
        # intersect the chamber solid after all boolean operations.
        nominal_air_solid_overlap=volume(air.intersect(ch))
        net=(volume(air)-volume(air.intersect(occupied)))/1000.
        row={
            'nom':opt['name'],'toit_central_z_mm':opt['roof_z'],
            'largeur_centrale_mm':2*opt['extension_half_width'],
            'fin_extension_arriere_y_mm':opt['rear_end'],
            'ESP_centre_xyz_mm':[PCB_X,PCB_Y,PCB_Z],
            'air_net_estime_ml':round(net,2),
            'reference_meme_methode_ml':round(baseline,2),
            'difference_estimee_ml':round(net-baseline,2),
            'pcb_intersections_mm3':{k:round(v,3) for k,v in pcb_hits.items()},
            'caisson_intersections_mm3':{k:round(v,3) for k,v in intersections.items()},
            'additional_pr_overlaps_mm3':{
                label:round(max(0.,intersections[label]-inherited[label]),3)
                for label in ('caisson/HP','caisson/PR_gauche','caisson/PR_droit',
                              'caisson/XVF_connecteur')},
            'air_volume_inside_solid_mm3':round(nominal_air_solid_overlap,3),
            'pcb_pass':all(v<.05 for v in pcb_hits.values()),
            'print_ready':False,
        }
        evaluations.append(row)
        print('A15_CANDIDATE',json.dumps(row,ensure_ascii=False),flush=True)
        priority=(row['pcb_pass'], net)
        if pick is None or priority>pick[0]:
            pick=(priority,opt,ch,air,slot)
    _,best,ch,air,slot=pick
    for name,obj in [
        ('00_KIMIA_A15_ASSEMBLAGE',cq.Compound.makeCompound([
            shell.val(),a1.base().val(),ch.val(),ESP.val(),
            hp.val(),prs[0].val(),prs[1].val(),xvf.val()])),
        ('01_CAISSON_A15',ch),('02_ESP32_VERTICAL',ESP),
        ('03_COQUE_A3_IDENTIQUE',shell),('04_HP_CE70PR',hp),
        ('05_PR_GAUCHE',prs[0]),('06_PR_DROIT',prs[1]),
        ('07_XVF3800',xvf),('08_CONNECTEUR_XVF',XVF_PLUG)
    ]:
        cq.exporters.export(obj,str(OUT/(name+'.stl')))
        if name.startswith('00_') or name.startswith('01_'):
            cq.exporters.export(obj,str(OUT/(name+'.step')))
    report={
        'status':'ETUDE_NOMINALE_PAS_PRETE_IMPRESSION',
        'design':'Croquis ESP vertical bas arrière + toit plein rehaussé en haut',
        'exterior_A3_unchanged':True,
        'selected':best,'candidates':evaluations,
        'inherited_collision_baseline_mm3':{k:round(v,3) for k,v in inherited.items()},
        'limits':['étanchéité locale et vraie paroi autour des ouvertures à valider',
                  'fixation ESP + jeu des câbles et nappes non vérifiés',
                  'prise XVF x=+18 est hypothèse de signe de la photo',
                  'jeu d’insertion au montage par le bas non simulé',
                  'audit PR/HP utilise des gabarits simplifiés, existants A1',
                  'volume net estimé, pas une mesure acoustique',
                  'ne pas imprimer un caisson final avant corrections'],
    }
    (OUT/'AUDIT_A15.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('A15_SUMMARY',json.dumps({'selected':best,'volume':next(
        r['air_net_estime_ml'] for r in evaluations if r['nom']==best['name']),
        'pcb_clear':next(r['pcb_pass'] for r in evaluations if r['nom']==best['name'])},ensure_ascii=False),flush=True)
if __name__=='__main__':run()
