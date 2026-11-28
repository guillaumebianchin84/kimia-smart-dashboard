"""V7 EXPERIMENTALE: V6 monobloc + chambre acoustique agrandie + toit imprime.
Les modules V6 sont importes et adaptes uniquement en memoire; aucun fichier V6 modifie.
Sans positions micro mesurees, les exports de coque sont des apercus NON imprimables.
"""
import argparse
import json
import math
import sys
from pathlib import Path
import cadquery as cq
from shapely import affinity
from shapely.geometry import Point

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent/'v6'))
import generer_kimia_v6 as v6
import generer_fixations_v6 as fx
import generer_coque_monobloc_v6 as mono

SCALE=1.12
CHAMBER_D=104.0
CHAMBER_H=72.0
FEET_H=15.0
LED_SKIN=0.8
LED_INNER_R=33.0
LED_OUTER_R=49.0
CENTER_SKIN=1.8
SCREWS=((-30.,-63.),(30.,-63.),(-26.,56.),(26.,56.))
BME_SHIFT=-7.2

def configure():
    v6.PROFILE=affinity.scale(v6.PROFILE,xfact=SCALE,yfact=SCALE,origin=(0,0))
    v6.FRONT_Y*=SCALE
    v6.FRONT_HALF_WIDTH*=SCALE
    v6.CAISSON_R=CHAMBER_D/2
    v6.CAISSON_H=CHAMBER_H
    v6.FOOT_H=FEET_H
    mono.UNDER_BASE_SCREWS=SCREWS
    # Ecran, XVF et support ESP inchanges; BME deplace avec le flanc.

def shell_v7(mic_holes):
    s=v6.shell(v6.BODY_Z,v6.BODY_TOP-v6.BODY_Z)
    for radius,length,y,z in (
        (23.7,15.,v6.FRONT_Y-1,v6.SCREEN_Z),
        (30.,1.45,v6.FRONT_Y-.1,v6.SCREEN_Z),
        (28.3,9.4,v6.FRONT_Y+2.1,v6.SCREEN_Z),
    ):
        s=s.cut(v6.axis_y_cylinder(radius,length,0,y,z))
    for x in (-33.,33.):
        s=s.union(v6.axis_y_cylinder(5.7,12.5,x,v6.FRONT_Y+3.5,v6.SCREEN_Z))
        s=s.cut(v6.axis_y_cylinder(1.25,11.5,x,v6.FRONT_Y+5,v6.SCREEN_Z))
    for x,y in SCREWS:
        s=v6.linked_post(s,x,y,v6.BODY_Z,12,v6.BASE_BOSS_R)
        s=s.cut(v6.cylinder(v6.BASE_INSERT_R,4.8,x,y,v6.BODY_Z-.1))
    for z in (26,32,38):
        s=s.cut(fx.box(15,15,1.6,-64+BME_SHIFT,2,z))
    for z in (26,38):
        s=s.cut(fx.box(6,7.6,1.18,-54.2+BME_SHIFT,2,z))
    s=s.cut(fx.box(20,22,10,0,65*SCALE,39))
    # Coque monobloc avec membrane imprimee integree, sans feuillure plexi.
    topz=v6.BODY_TOP+v6.TOP_H
    cy=v6.TOP_CENTER_Y
    top=v6.slab(v6.BODY_TOP,v6.TOP_H)
    # Siege PCB et clips historiques. Pas de changement de diametre XVF.
    top=top.cut(v6.cylinder(50.8,6.6,y=cy,z=v6.BODY_TOP-.2))
    top=top.cut(v6.cylinder(LED_OUTER_R,topz-LED_SKIN-v6.BODY_TOP+.2,
                            y=cy,z=v6.BODY_TOP-.2))
    # Noyau central renforce, uniquement si degagement des composants confirme.
    top=top.union(v6.cylinder(LED_INNER_R,CENTER_SKIN,y=cy,z=topz-CENTER_SKIN))
    for angle in mono.XVF_CLIPS:
        x,y=fx.polar(angle)
        top=top.cut(v6.cylinder(fx.XVF_CLIP_WELL_R,5.05,x,y,v6.BODY_TOP-.05))
    # Positions absolues XY du modele, en mm; aucune position micro inventee.
    for x,y,d in mic_holes:
        top=top.cut(v6.cylinder(d/2,v6.TOP_H+1,x,y,v6.BODY_TOP-.5))
    return s.union(top)

def validate(s,base,chamber,screen,bme,tray):
    for obj,name in ((s,'coque'),(base,'socle'),(chamber,'caisson')):
        assert obj.val().isValid() and len(obj.solids().vals())==1,name
    assert v6.PROFILE.buffer(-v6.WALL).contains(Point(0,0).buffer(CHAMBER_D/2+2.5))
    for x,y in SCREWS:
        assert v6.PROFILE.contains(Point(x,y).buffer(v6.BASE_BOSS_R)),(x,y)
        assert math.hypot(x,y)>CHAMBER_D/2+2.5+v6.BASE_BOSS_R,(x,y)
    for obj,name in ((base,'socle'),(chamber,'caisson'),(screen,'bague ecran'),(bme,'BME')):
        assert s.val().intersect(obj.val()).Volume()<.02,('coque collision',name)
    traveling=chamber.union(tray).val()
    for shift in (-75.,-60.,-45.,-30.,-20.,-10.,-5.,0.):
        item=traveling.translate((0,0,shift))
        for obstacle,name in ((s.val(),'coque'),(screen.val(),'ecran'),(bme.val(),'BME')):
            assert item.intersect(obstacle).Volume()<.02,('insertion caisson',shift,name)
    for z in (5.,10.,14.,17.,25.,45.,80.,92.):
        pcb=v6.cylinder(50.,1.6,y=v6.TOP_CENTER_Y,z=z)
        assert s.val().intersect(pcb.val()).Volume()<.02,('insertion XVF',z)

def coupon():
    # 4 zones d'essai de transmission, imprimer avec le filament final.
    solid=None
    for i,t in enumerate((.6,.8,1.,1.2)):
        x=(i-1.5)*22
        patch=fx.box(22,22,t,x,0,t/2)
        solid=patch if solid is None else solid.union(patch)
    return solid

def export(obj,name):
    cq.exporters.export(obj,str(OUT/(name+'.stl')),tolerance=.10,angularTolerance=.15)
    cq.exporters.export(obj,str(OUT/(name+'.step')))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mic-holes',type=Path,help='JSON de 4 triples [x,y,diametre] mesures')
    args=parser.parse_args()
    holes=[] if args.mic_holes is None else json.loads(args.mic_holes.read_text())
    if holes:
        assert len(holes)==4 and all(len(p)==3 and p[2]>0 and math.hypot(p[0],p[1]-v6.TOP_CENTER_Y)+p[2]/2<50.8 for p in holes)
    configure()
    shell=shell_v7(holes)
    base=mono.base_mono()
    chamber=fx.caisson_avec_ancrages()
    tray=fx.support_esp32_amovible()
    screen=fx.support_ecran_assemble()
    bme=fx.porte_bme280_sur_fentes_existantes().translate((BME_SHIFT,0,0))
    # Apercus avant audit : utiles pour localiser une collision eventuelle.
    # Aucun fichier de cette revision ne constitue une piece validee physique.
    export(shell,'01_coque_MONOBLOC_V7_PREVIEW_MIC_A_VALIDER')
    export(base,'02_socle_V7_PREVIEW_HP_V6')
    export(chamber,'03_caisson_V7_D104')
    export(bme,'04_support_BME_V7')
    export(coupon(),'05_coupons_LED_06_08_10_12')
    export(cq.Compound.makeCompound([shell.val(),base.val(),chamber.val()]),'00_KIMIA_V7_MONOBLOC_APERCU')
    export(cq.Compound.makeCompound([base.val(),chamber.translate((0,0,40)).val(),shell.translate((0,0,140)).val()]),'00_KIMIA_V7_MONOBLOC_ECLATE')
    validate(shell,base,chamber,screen,bme,tray)
    print('Audit CAD nominal OK; validation physique et micros toujours requis')
    print('Volume acoustique brut cm3:',math.pi*(CHAMBER_D/2-v6.CAISSON_WALL)**2*(CHAMBER_H-v6.CAISSON_CAP)/1000)

if __name__=='__main__':
    main()
