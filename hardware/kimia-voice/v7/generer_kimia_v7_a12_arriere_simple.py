"""V7 A12 concept CORRIGE: reculer la paroi du caisson, ESP à l'extérieur.

Aucun logement ESP creusé dans le caisson. Un mur arrière continu ferme le
caisson. L'ESP reste dans le volume électronique entre caisson et coque.
Extension du toit central seulement; montage et câbles non validés.
"""
import json
from pathlib import Path
from shapely.geometry import box
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'audio_a12_arriere_simple'
OUT.mkdir(exist_ok=True)
WALL=a1.WALL
ESP_DIMS=(64.,13.,28.)  # 64 suivant X, carte dans plan XZ
ESP_Y=35.
ESP_Z=65.
ESP_X=0.
ESP=a1.B(ESP_X,ESP_Y,ESP_Z,*ESP_DIMS)
ROOF_TARGETS=(88.,92.,94.)
REAR_LIMITS=(22.,25.,28.)
# Narrow central roof extension below XVF, avoids its measured plug on +X.
CENTRE_LEFT=-17.
CENTRE_RIGHT=11.
FRONT_Y=-40.
def make(rear,roof):
    # Fully enclosed truncated envelope with its own 3.5mm rear wall.
    F=a1.F.intersection(box(-100.,-100.,100.,rear))
    I=F.buffer(-WALL)
    c=a1.solid(F,v6.BASE_H,a1.LOW_TOP-v6.BASE_H)
    air=a1.solid(I,v6.BASE_H-.2,a1.LOW_TOP-a1.CAP-v6.BASE_H+.2)
    for xa,xb in ((-100.,-a1.SIDE_START),(a1.SIDE_START,100.)):
        sf=F.intersection(box(xa,-100.,xb,100.))
        if not sf.is_empty:
            c=c.union(a1.solid(sf,a1.LOW_TOP-.3,a1.HIGH_TOP-a1.LOW_TOP+.3))
            si=sf.buffer(-WALL)
            if not si.is_empty:
                air=air.union(a1.solid(si,a1.LOW_TOP-a1.CAP-.3,
                                       a1.HIGH_TOP-a1.CAP-(a1.LOW_TOP-a1.CAP)+.3))
    # Add central bridge; roof increase stops short of XVF connector plane.
    sf=F.intersection(box(CENTRE_LEFT,FRONT_Y,CENTRE_RIGHT,rear-4.))
    if not sf.is_empty and roof>a1.LOW_TOP:
        c=c.union(a1.solid(sf,a1.LOW_TOP-.3,roof-a1.LOW_TOP+.3))
        si=sf.buffer(-WALL)
        if not si.is_empty:
            air=air.union(a1.solid(si,a1.LOW_TOP-a1.CAP-.3,
                                   roof-a1.CAP-(a1.LOW_TOP-a1.CAP)+.3))
    # Manufacturer PR geometry in A1 includes side mounting bosses and cavities.
    for sign in (-1,1):
        def inward(r,depth,offset=0):
            x=a1.PR_X-offset-depth if sign>0 else -a1.PR_X+offset
            return a1.xcyl(r,depth,x,a1.PR_Y,a1.PR_Z)
        c=c.union(inward(30.6,25.6))
        air=air.union(inward(27.6,22.6,1.))
    c=c.cut(air)
    for sign in (-1,1):
        c=c.cut(a1.xcyl(a1.PR_CUT/2,20.,sign*a1.PR_X-10,a1.PR_Y,a1.PR_Z))
    return c,air
def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    connector=a1.B(18.,v6.TOP_CENTER_Y,
                    (v6.BODY_TOP+4.8 + (v6.BODY_TOP+4.8-20.))/2.,
                    8.,33.,20.)
    other={
        'esp/coque':ESP.intersect(shell).val().Volume(),
        'esp/hp':ESP.intersect(hp).val().Volume(),
        'esp/passif_g':ESP.intersect(prs[0]).val().Volume(),
        'esp/passif_d':ESP.intersect(prs[1]).val().Volume(),
        'esp/ecran':ESP.intersect(screen).val().Volume(),
        'esp/connecteur_xvf':ESP.intersect(connector).val().Volume()
    }
    out=[]
    for rear in REAR_LIMITS:
        for roof in ROOF_TARGETS:
            c,air=make(rear,roof)
            coll={
                'esp/caisson':ESP.intersect(c).val().Volume(),
                'caisson/coque':c.intersect(shell).val().Volume(),
                'caisson/hp':c.intersect(hp).val().Volume(),
                'caisson/PR_g':c.intersect(prs[0]).val().Volume(),
                'caisson/PR_d':c.intersect(prs[1]).val().Volume(),
                'caisson/ecran':c.intersect(screen).val().Volume(),
                'caisson/connecteur_XVF':c.intersect(connector).val().Volume(),
                'caisson/XVF_PCB':c.intersect(xvf).val().Volume(),
                **other}
            net=(air.val().Volume()-
                 air.val().intersect(hp.union(prs[0]).union(prs[1]).val()).Volume())/1000
            row={'rear_y_mm':rear,'roof_z_mm':roof,'esp_xyz_mm':[ESP_X,ESP_Y,ESP_Z],
                 'air_net_ml_estimated':round(net,2),
                 'delta_vs_A2_ml':round(net-376.14,2),
                 'intersections_mm3':{k:round(v,2) for k,v in coll.items()},
                 'test_pass':all(v<.05 for v in coll.values())}
            out.append(row)
            print('A12_CANDIDATE',json.dumps(row,ensure_ascii=False),flush=True)
            if rear==25. and roof==92.:
                cq.exporters.export(c,str(OUT/'01_CAISSON_AR_SIMPLE.stl'))
                cq.exporters.export(c,str(OUT/'01_CAISSON_AR_SIMPLE.step'))
                cq.exporters.export(cq.Compound.makeCompound(
                    [shell.val(),c.val(),ESP.val(),hp.val(),xvf.val()]),
                    str(OUT/'00_ASSEMBLAGE_A12_ETUDE.stl'))
    result={'status':'DIAGNOSTIC_ONLY','plan':'rear flat wall, ESP externally in electronics zone',
            'exterior_A3_unchanged':True,
            'physical_extras_not_modelled':['ESP cabling','ESP fixing','speaker rear excursion',
                'power jack rear','sealed cable port','assembly swept insertion'],
            'candidates':out}
    (OUT/'AUDIT_A12.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('A12_SUMMARY',json.dumps({'passing':sum(x['test_pass'] for x in out),
                                  'best_net':max(x['air_net_ml_estimated'] for x in out)}),flush=True)
    return result
if __name__=='__main__':run()
