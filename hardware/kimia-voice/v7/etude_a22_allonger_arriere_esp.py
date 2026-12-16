"""KIMIA V7 A22: +1 / +2 mm allonge vers l'arriere de la coque A3.

Objectif: retrouver une paroi acoustique de 3.2 a 3.5 mm (vs 2.1 mm A19)
en reculant l'ESP32 nu 28x13x64 mm. La facade, le toit, le HP et les
deux radiateurs passifs gardent leurs implantations d'origine. Le socle
suit le contour. Aucune decoupe XVF. Seules simulations NON imprimables.
"""
import json
from pathlib import Path
import cadquery as cq
from shapely.geometry import Polygon, Point, box, LineString
import generer_kimia_v7_audio_a3_design as a3
import etude_a19_paroi_locale_esp_vertical as a19

a1=a19.a1;v6=a19.v6
OUT=Path(__file__).parent/'etude_a22_allonge_arriere'
OUT.mkdir(exist_ok=True)
P0=v6.PROFILE
B0=P0.bounds
def vol(obj):return obj.val().Volume()
def hit(a,b):return round(vol(a.intersect(b)),3)
def distance(a,b):
    if hit(a,b)>0.05:return 0.
    return round(a.val().distance(b.val()),3)

def rebuild_profile(extension):
    # Smooth rearward push from y=10 mm, zero on the visible front/side area.
    # No global scale: same maximum width, front LCD opening and height.
    y0=10.; yr=B0[3]
    def yshift(y):
        t=max(0.,min(1.,(y-y0)/(yr-y0)))
        return extension*t*t*(3.-2.*t)
    pts=[(x,y+yshift(y)) for x,y in list(P0.exterior.coords)[:-1]]
    new=Polygon(pts)
    assert new.is_valid and new.geom_type=='Polygon'
    v6.PROFILE=new;a1.P=new
    # Rebuild the ORIGINAL A3 lower footprint to keep the lip/socle aligned.
    f=new.buffer(-6.).intersection(box(-a1.PR_X,-60.,a1.PR_X,60.))
    f=f.difference(box(-40.,-100.,40.,-43.))
    for x,y in a1.SCREWS:
        center=Point(x,y)
        nearest=new.boundary.interpolate(new.boundary.project(center))
        f=f.difference(center.buffer(7.5).union(LineString([center,nearest]).buffer(5.)))
    f=f.buffer(-.35).buffer(.35)
    assert f.geom_type=='Polygon' and f.is_valid
    a1.F=f;a1.I=f.buffer(-a1.WALL)
    a1.SIDES=[f.intersection(box(a,-100.,b,100.)) for a,b
              in [(-100.,-a1.SIDE_START),(a1.SIDE_START,100.)]]
    a19.F_LOW=f
    a19.F_HIGH=a19.back_profile()
    a19.SIDE_HIGH=[a19.F_HIGH.intersection(box(a,-100.,b,100.)) for a,b
                   in [(-100.,-a1.SIDE_START),(a1.SIDE_START,100.)]]
    return new

def run():
    a3.a2.original_shell=a3.design_shell
    hp,prs,_,screen,xvf,_=a1.envelopes()
    original_net=376.14
    xvf_plug_guess=a1.B(0.,v6.TOP_CENTER_Y+23.,
                          v6.BODY_TOP-5.2,33.,8.,20.)
    # Port of rear shell: 20x22x10, centered X0,Y65,Z39. Its *hole*
    # is not the physical connector; PCB overlaps its occupied volume.
    rear_port_space=a1.B(0.,65.,39.,20.,22.,10.)
    trials=[
        (1.,54.5,3.2), # seul essai +1 sans collision mais trop serre
        (2.,54.5,3.2), # premiere option retenable (>=.8 mm PCB)
        (2.,54.7,3.5), # paroi 3.5 non amincie
        (2.,54.78,3.5),(2.,54.80,3.5),(2.,54.82,3.5),
        (2.,54.85,3.5)  # cherche le meilleur compromis HP/coque
    ]
    outputs=[]
    selected=None
    for ext,y,wall in trials:
        profile=rebuild_profile(ext)
        a19.LOCAL_WALL=wall
        a19.BOARD_CLEAR=.65
        shell=a3.a2.smooth_shell()
        base=a1.base()
        chamber,air,board=a19.chamber(0.,y,65.)
        inters={
            'ESP_coque':hit(board,shell),
            'ESP_caisson':hit(board,chamber),
            'ESP_HP':hit(board,hp),
            'ESP_PR_gauche':hit(board,prs[0]),
            'ESP_PR_droit':hit(board,prs[1]),
            'ESP_ecran':hit(board,screen),
            'ESP_XVF':hit(board,xvf),
            'caisson_coque':hit(chamber,shell),
            'caisson_HP':hit(chamber,hp),
            'caisson_ecran':hit(chamber,screen),
            'caisson_XVF':hit(chamber,xvf),
            'caisson_XVF_connecteur_hypothetique':hit(chamber,xvf_plug_guess),
            'air_paroi':hit(air,chamber),
        }
        # The PR mounting flanges already intersected the A3 by 166.5 mm3
        prhits=[hit(chamber,pr) for pr in prs]
        net=(vol(air)-vol(air.intersect(hp.union(prs[0]).union(prs[1]))))/1000.
        shell_clear=distance(board,shell)
        hp_clear=distance(chamber,hp)
        row={
            'allongement_arriere_mm':ext,
            'ESP_centre_XYZ_mm':[0.,y,65.],
            'ESP_dimensions_XYZ_mm':[28.,13.,64.],
            'epaisseur_paroi_locale_mm':wall,
            'epaisseur_paroi_ailleurs_mm':a1.WALL,
            'jeu_nu_ESP_coque_mm':shell_clear,
            'jeu_caisson_HP_mm':hp_clear,
            'collision_mm3':inters,
            'PR_contacts_herites_mm3':prhits,
            'carte_traverse_zone_prise_arriere_mm3':hit(board,rear_port_space),
            'prise_reelle_et_cable_modelises':False,
            'volume_air_net_proxy_ml':round(net,2),
            'variation_vs_A3_ml':round(net-original_net,2),
            'coque_solide_valide':bool(shell.val().isValid()),
            'caisson_solide_valide':bool(chamber.val().isValid()),
            'caisson_nb_solides':len(chamber.solids().vals()),
            'coque_bbox_mm':{
                'x':round(shell.val().BoundingBox().xlen,3),
                'y':round(shell.val().BoundingBox().ylen,3),
                'z':round(shell.val().BoundingBox().zlen,3)
            },
            'coque_avant_y_mm':round(profile.bounds[1],3),
            'coque_arriere_y_mm':round(profile.bounds[3],3),
            'coque_largeur_mm':round(profile.bounds[2]-profile.bounds[0],3),
        }
        row['aucune_collision_nouvelle_gabarits']=(
            all(v<.05 for v in inters.values()) and
            shell.val().isValid() and chamber.val().isValid()
            and len(chamber.solids().vals())==1 and
            all(r<=166.55 for r in prhits))
        # Need >0.8mm for the bare board AND >0.15mm clearance HP.
        row['geometrie_preselectionnable']=(
            row['aucune_collision_nouvelle_gabarits'] and
            shell_clear>=.8 and hp_clear>=.15)
        outputs.append(row)
        print('A22_OPTION',json.dumps(row,ensure_ascii=False),flush=True)
        rank=(row['geometrie_preselectionnable'],
              row['aucune_collision_nouvelle_gabarits'],
              min(shell_clear,2.0),
              wall,
              net)
        if selected is None or rank>selected[0]:
            selected=(rank,row,ext,y,wall)
    _,best,ext,y,wall=selected
    rebuild_profile(ext)
    a19.LOCAL_WALL=wall;a19.BOARD_CLEAR=.65
    shell=a3.a2.smooth_shell();base=a1.base()
    chamber,air,board=a19.chamber(0.,y,65.)
    compound=cq.Compound.makeCompound([
        o.val() for o in (shell,base,chamber,board,hp,prs[0],prs[1],xvf)])
    export={
        '00_A22_ASSEMBLAGE.stl':compound,
        '01_A22_COQUE_A3_ALLONGEE.stl':shell,
        '02_A22_CAISSON_ESP_VERTICAL.stl':chamber,
        '03_A22_SOCLE_ALLONGE.stl':base,
        '04_A22_ESP32_VERTICAL.stl':board,
        '05_A22_HP_RESTE_A_PLAT.stl':hp,
    }
    for name,obj in export.items():
        cq.exporters.export(obj,str(OUT/name))
        if name in ('01_A22_COQUE_A3_ALLONGEE.stl',
                    '02_A22_CAISSON_ESP_VERTICAL.stl',
                    '03_A22_SOCLE_ALLONGE.stl'):
            cq.exporters.export(obj,str(OUT/(name[:-4]+'.step')))
    report={
        'version':'A22 allonge arrière 1/2 mm',
        'source':'A3 originale, mais extension arrière paramétrique; A3 source ne change pas',
        'etat':'ETUDE_3D_NON_PRETE_A_IMPRIMER',
        'coque_et_socle_modifies_uniquement_a_l_arriere':True,
        'HAUTEUR_IDENTIQUE':True,'largeur_max_identique':True,
        'HP_et_radiateurs_passifs_non_deplaces':True,
        'toit_central_z_mm':a1.LOW_TOP,
        'connecteur_XVF_encoche':False,
        'comparatif':outputs,
        'meilleure_option_SELON_CRITERES_LIMITES':best,
        'points_non_valides':[
            'Le volume rectangulaire de la future prise d alimentation arriere '
            'se superpose a la carte verticale; aucune vraie prise/modeles cables definis',
            'La marge de la carte ne compte ni fils, ni composants saillants, ni fixation',
            'Le connecteur XVF est une hypothese d orientation non recalee par les 3 vis',
            'La bride HP sur socle et perçages PCD doivent etre corriges',
            'Les deux radiateurs ont des chevauchements de brides A3',
            '6 fixations coque, 4 fixations caisson, support ESP, LCD et BME en chantier',
            'Aucune validation impression FDM, etancheite, insertions et grilles.'
        ]
    }
    (OUT/'AUDIT_A22.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('A22_BEST',json.dumps(best,ensure_ascii=False),flush=True)

if __name__=='__main__':run()
