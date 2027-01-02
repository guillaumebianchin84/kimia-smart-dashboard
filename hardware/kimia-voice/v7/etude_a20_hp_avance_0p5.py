"""V7 A20 - essais de profil acoustique et ESP vertical.
Reconstruit un NOUVEAU caisson depuis A3, sans changer coque/socle/HP/PR.
Retraits de vis arrière uniquement Z<=20; encoches ESP Z conforme PCB.
AUCUN trou pour le connecteur XVF, PAS de rehausse du toit central.
"""
import json,math
from pathlib import Path
import cadquery as cq
from shapely.geometry import Point,box,LineString
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'etude_a20_vis_arriere'
OUT.mkdir(exist_ok=True)
WALL=a1.WALL;Z_SCREW_END=19.5
Z_TOP=a1.LOW_TOP;Z_SIDE=a1.HIGH_TOP
Z_CENTERS=(64.,65.,66.)
PCB_DIMS=(28.,13.,64.)
BOARD_CLEAR=.35
LOCAL_WALL=2.1
THIN_END_Z=44.6

def V(obj):return obj.val().Volume()
def hit(a,b):return round(V(a.intersect(b)),3)
def back_profile():
    f=a1.P.buffer(-6.).intersection(box(-a1.PR_X,-60.,a1.PR_X,60.))
    f=f.difference(box(-40.,-100.,40.,-43.))
    # ONLY front bottom screws have original lifelong profile cutouts.
    for x,y in a1.SCREWS[:2]:
        pt=Point(x,y)
        nearest=a1.P.boundary.interpolate(a1.P.boundary.project(pt))
        f=f.difference(pt.buffer(7.5).union(LineString([pt,nearest]).buffer(5.)))
    return f.buffer(-.35).buffer(.35)

F_LOW=a1.F
F_HIGH=back_profile()
SIDE_HIGH=[F_HIGH.intersection(box(a,-100.,b,100.)) for a,b in
           [(-100.,-a1.SIDE_START),(a1.SIDE_START,100.)]]

def pcesp(cx,cy):
    pcb_xy=box(cx-14.,cy-6.5,cx+14.,cy+6.5)
    reserve=box(cx-14.-BOARD_CLEAR,cy-6.5-BOARD_CLEAR,
                cx+14.+BOARD_CLEAR,85.)
    f=F_HIGH.difference(reserve)
    f=f.buffer(-.2).buffer(.2)
    return pcb_xy,f

def scan2d():
    rows=[]
    hp_top=Point(0,a1.HP_Y).buffer(31.,resolution=96)
    hp_before=hp_top.difference(a1.I).area
    hp_reference=hp_top.intersection(a1.F.difference(a1.I)).area
    for cx in (-24.,-16.,-8.,0.,8.,16.,24.):
        for cy in (49.,50.,51.,52.,53.,54.,55.,56.,57.,58.):
            pcb,fp=pcesp(cx,cy)
            if fp.is_empty or fp.geom_type!='Polygon':continue
            inner=fp.buffer(-WALL)
            if inner.is_empty:continue
            hparea=hp_top.intersection(fp.difference(inner)).area
            # 2D intersection upper ring with HP, not its material at all z;
            # only applies to HP z=30...44.
            if hparea < .05:
                rows.append(dict(x=cx,y=cy,hp_wall_area=round(hparea,3),
                                 air_area=round(inner.area,1),
                                 board_front=round(cy-6.5,1),
                                 notch_front=round(cy-6.5-BOARD_CLEAR,1)))
    rows=sorted(rows,key=lambda a:(-a['air_area'],abs(a['x']),a['y']))
    return {'no_rear_profile_area_mm2':round(F_HIGH.area,2),
            'old_profile_area_mm2':round(F_LOW.area,2),
            'gain_profile_area_mm2':round(F_HIGH.area-F_LOW.area,2),
            'hp_top_outside_initial_air_area_mm2':round(hp_before,2),
            'hp_top_initial_wall_overlap_area_mm2':round(hp_reference,2),
            'feasible_2d_candidates':rows}

def chamber(cx,cy,cz):
    pcb,mid=pcesp(cx,cy)
    z0=cz-32.-BOARD_CLEAR
    assert z0>Z_SCREW_END
    # Surface outer profile by layer: old lower footprint fits A3 original
    # bottom lip; rear screw detours disappear at Z=19.5.
    outer=a1.solid(F_LOW,v6.BASE_H,Z_SCREW_END-v6.BASE_H)
    outer=outer.union(a1.solid(F_HIGH,Z_SCREW_END,z0-Z_SCREW_END))
    outer=outer.union(a1.solid(mid,z0,Z_TOP-z0))
    for side in SIDE_HIGH:
        if not side.is_empty:outer=outer.union(a1.solid(side,Z_TOP-.3,Z_SIDE-Z_TOP+.3))
    # All internal voids are continuous but sealed from exterior by positive
    # walls; the lower profile remains A3, making it match the existing base.
    air=a1.solid(F_LOW.buffer(-WALL),v6.BASE_H,Z_SCREW_END-v6.BASE_H)
    air=air.union(a1.solid(F_HIGH.buffer(-WALL),Z_SCREW_END,z0-Z_SCREW_END))
    # Local relief of the interior cavity adjacent to the HP only.
    # Everywhere else acoustic wall remains 3.5 mm. This is NOT a free
    # clearance: the thin wall and rear shell must be printed/tested.
    air_regular=mid.buffer(-WALL)
    relief=mid.buffer(-LOCAL_WALL).intersection(
        box(cx-18.,cy-15.,cx+18.,cy-6.8))
    air_thin=air_regular.union(relief)
    air=air.union(a1.solid(air_thin,z0,THIN_END_Z-z0))
    air=air.union(a1.solid(air_regular,THIN_END_Z,
                          Z_TOP-a1.CAP-THIN_END_Z))
    for side in SIDE_HIGH:
        inner=side.buffer(-WALL)
        if not inner.is_empty:
            air=air.union(a1.solid(inner,Z_TOP-a1.CAP-.3,
                                   Z_SIDE-a1.CAP-(Z_TOP-a1.CAP)+.3))
    # Side PR pockets, same positive and negative envelopes as A1 source.
    for sign in (-1,1):
        def inward(r,depth,offset=0):
            x=a1.PR_X-offset-depth if sign>0 else -a1.PR_X+offset
            return a1.xcyl(r,depth,x,a1.PR_Y,a1.PR_Z)
        outer=outer.union(inward(30.6,25.6))
        air=air.union(inward(27.6,22.6,1.))
    obj=outer.cut(air)
    for sign in (-1,1):
        start=sign*a1.PR_X-10
        obj=obj.cut(a1.xcyl(a1.PR_CUT/2,20,start,a1.PR_Y,a1.PR_Z))
    obj=obj.cut(v6.axis_y_cylinder(2.,20.,0,35.,Z_TOP-12))
    pcb3d=a1.B(cx,cy,cz,*PCB_DIMS)
    return obj,air,pcb3d

def run():
    # Mechanical study only: evaluate Guillaume's idea of moving the driver
    # 0.5mm toward the front, same outer A3 design and same passive radiators.
    # This shifts HP hole centres and grille but not the surrounding exterior.
    a1.HP_Y=12.5
    a1.HP_PCD=math.sqrt(2.)*55.  # measured 55x55 physical pitch
    scan=scan2d()
    print('A20_SCAN_2D',json.dumps(scan,ensure_ascii=False),flush=True)
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    base=a1.base()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    pr_hp_overlap=[hit(hp,pr) for pr in prs]
    original,original_air=a1.chamber()
    baseline_occup=hp.union(prs[0]).union(prs[1])
    net0=(V(original_air)-V(original_air.intersect(baseline_occup)))/1000.
    # promising positions near x0 center where the unmodified shell lets
    # a real vertical ESP pass; test even if 2D wall hits HP, report as FAIL.
    picks=[(0.,53.,65.)]
    # Stage A20 limits to centered PCB; later positioning requires real power plug.
    results=[]
    best=None
    for cx,cy,cz in picks:
        obj,air,esp=chamber(cx,cy,cz)
        pcbhits={
            'coque':hit(esp,shell),'caisson':hit(esp,obj),
            'HP':hit(esp,hp),'PR_gauche':hit(esp,prs[0]),
            'PR_droit':hit(esp,prs[1]),
            'ecran':hit(esp,screen),'XVF':hit(esp,xvf)
        }
        chamhits={
            'coque':hit(obj,shell),
            'HP':hit(obj,hp),'PR_gauche':hit(obj,prs[0]),
            'PR_droit':hit(obj,prs[1]),'ecran':hit(obj,screen),
            'XVF':hit(obj,xvf)
        }
        airsolid=hit(air,obj)
        # Z upper lobe roof vs connector XVF hypotheses. Not design a slot.
        # On the underside photo, the long ribbon socket lies near the
        # centreline of the PCB, toward its lower semicircle. The round
        # PCB MAY be oriented with this long footprint entirely above
        # the LOW central roof (Z=80). This is a feasibility case, NOT
        # as-built screw-hole registration, cable routing or approved mount.
        plug=[]
        c=a1.B(0.,v6.TOP_CENTER_Y+23.,v6.BODY_TOP-5.2,33.,8.,20.)
        plug.append(round(hit(obj,c),2))
        net=(V(air)-V(air.intersect(baseline_occup)))/1000.
        row={
            'pcb_xyz':[cx,cy,cz], 'pcb_64mm_vertical':True,
            'pcb_hit_mm3':pcbhits,'caisson_hit_mm3':chamhits,
            'airwall_mm3':airsolid,'net_ml':round(net,2),
            'delta_ml':round(net-net0,2),
            'XVF_connector_hypotheses_mm3':plug,
            'local_wall_mm':LOCAL_WALL,'local_wall_z_end_mm':THIN_END_Z,
            'new_interference_compared_A3_mm3':{
                'HP':round(max(0.,chamhits['HP']-hit(original,hp)),3),
                'PR_gauche':round(max(0.,chamhits['PR_gauche']-hit(original,prs[0])),3),
                'PR_droit':round(max(0.,chamhits['PR_droit']-hit(original,prs[1])),3)},
            'solid_valid':bool(obj.val().isValid()),
            'solid_count':len(obj.solids().vals()),
        }
        row['pass_gabarits_sans_nouveau_conflit']=(
            row['solid_valid'] and row['solid_count']==1
            and airsolid<.05
            and all(x<.05 for x in pcbhits.values())
            and all(x<.05 for k,x in chamhits.items() if k not in ('PR_gauche','PR_droit'))
            and all(x<.05 for x in row['new_interference_compared_A3_mm3'].values())
        )
        results.append(row)
        print('A20_OPTION',json.dumps(row,ensure_ascii=False),flush=True)
        score=(row['pass_gabarits_sans_nouveau_conflit'],
                -sum(pcbhits.values())-sum(
                    row['new_interference_compared_A3_mm3'].values()),
                net)
        if best is None or score>best[0]:best=(score,row,obj,air,esp)
    _,row,obj,air,esp=best
    report={
        'reference':'A3 originale, aucun changement coque/HP/PR/socle',
        'study':'A20 contour arrière: vis uniquement en bas, ESP réel vertical, toit A3 Z80 sans trou XVF',
        'status':'ETUDE_3D_NON_VALIDEE_IMPRESSION',
        'scan_2d':scan,'baseline_net_ml':round(net0,2),
        'best':row,'results':results,
        'only_run_selected_trial':True,
        'HP_shift_to_front_mm':.5,
        'measured_HP_mount_pitch_xy_mm':[55.,55.],
        'HP_PR_overlap_mm3':pr_hp_overlap,
        'minimum_shell_PCB_clearance_mm_independent_STEP_estimate':.603,
        'conditional_XVF_orientation':'ribbon long edge X 33 mm, centered X0, offset Y+23mm relative XVF, rotation à confirmer à partir des 3 trous',
        'notes':['empreinte caisson en bas identique A3, hors perte éventuelle par séquences 3D',
                 'gabarit PCB nu seul, pas ses prises ni fixations',
                 'XVF photo dessous: orientation du connecteur non déterminée; test faisabilité sans encoche seulement',
                 'prise arrière et câblage non modélisés',
                 'HP, PR et vitrage simplifiés non validés physiquement',
                 'épaisseur paroi LOCAL_WALL=2.1 mm uniquement sur Z<=44.6 au droit du HP, rigidité à valider',
                 'parois intermédiaires et étanchéité à vérifier au STL',
                 'toit central conserve Z80: aucun logement de connecteur XVF inventé',
                 'les collerettes PR ont des intersections héritées du A3']
    }
    (OUT/'AUDIT_A20.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    for name,obj2 in [
        ('00_A20_ASSEMBLAGE',cq.Compound.makeCompound([o.val() for o in
            (shell,base,obj,esp,hp,prs[0],prs[1],xvf)])),
        ('01_A20_CAISSON',obj),('02_A20_ESP_VRAI_64Z',esp),
        ('03_A3_COQUE_REF',shell),('04_SOCLE_HP_DECALE_0P5',base)
    ]:
        cq.exporters.export(obj2,str(OUT/(name+'.stl')))
        if name.startswith('01_'):
            cq.exporters.export(obj2,str(OUT/(name+'.step')))
    print('A20_SELECTED',json.dumps({'selected':row,'HP_PR_overlap_mm3':pr_hp_overlap},ensure_ascii=False),flush=True)

if __name__=='__main__':run()
