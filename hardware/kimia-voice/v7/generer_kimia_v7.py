"""V7 acoustique, encombrement V6 strictement fige.
Seuls caisson et socle HP sont modifies. Dessus sans plexi: etude separee.
Les dimensions HP sont provisoires, les exports ne sont pas valides physiquement.
"""
import math
import sys
from pathlib import Path
import cadquery as cq
from shapely.geometry import Point, box

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent/'v6'))
import generer_kimia_v6 as v6
import generer_fixations_v6 as fx
import generer_coque_monobloc_v6 as mono

# Conserver la coque, les pieds, la hauteur, le XVF, l'ecran et les supports.
# Enveloppe XY exploitable: retrait paroi 4 mm + marge 3,5 mm pour le rebord.
# Avant: bague ecran; gauche: BME; arriere: bossages de socle.
OUTER=v6.PROFILE.buffer(-7.5).intersection(box(-45.5,-44.,60.,42.)).buffer(-5.).buffer(5.)
INNER=OUTER.buffer(-v6.CAISSON_WALL)
HP_CUT=72.0  # hypothesis, mesure du futur HP obligatoire
HP_PCD=84.0  # hypothesis, ne pas utiliser pour percer avant mesure

def chamber_core():
    z=v6.BASE_H
    h=v6.CAISSON_H
    s=v6.solid_from_profile(OUTER,z,h)
    s=s.cut(v6.solid_from_profile(INNER,z-.2,h-v6.CAISSON_CAP+.2))
    s=s.cut(v6.axis_y_cylinder(2,12,0,35,z+h-12))
    return s

def chamber():
    old=v6.caisson
    try:
        v6.caisson=chamber_core
        return fx.caisson_avec_ancrages()
    finally:
        v6.caisson=old

def base():
    old_cut,old_pcd=v6.SPEAKER_CUT_D,v6.SPEAKER_PCD
    try:
        v6.SPEAKER_CUT_D=HP_CUT
        v6.SPEAKER_PCD=HP_PCD
        s=mono.base_mono()
    finally:
        v6.SPEAKER_CUT_D,v6.SPEAKER_PCD=old_cut,old_pcd
    # Retirer exclusivement l'ancien rebord circulaire au-dessus du socle.
    z=v6.BASE_H
    s=s.cut(v6.cylinder(60,3,z=z))
    # Rebord adapte au nouveau profil, jeu radial 0,5 mm.
    rim=v6.solid_from_profile(OUTER.buffer(2.5),z,2.5)
    rim=rim.cut(v6.solid_from_profile(OUTER.buffer(.5),z-.1,2.8))
    return s.union(rim)

def export(obj,name):
    cq.exporters.export(obj,str(OUT/(name+'.stl')),tolerance=.10,angularTolerance=.15)
    cq.exporters.export(obj,str(OUT/(name+'.step')))

def main():
    assert OUTER.is_valid and INNER.is_valid
    assert INNER.contains(Point(0,0).buffer(HP_CUT/2+.5))
    assert v6.PROFILE.buffer(-v6.WALL).contains(OUTER.buffer(2.5))
    for angle in (45,135,225,315):
        a=math.radians(angle)
        p=Point(HP_PCD/2*math.cos(a),HP_PCD/2*math.sin(a))
        assert INNER.contains(p.buffer(3.3)),('HP nut clearance',angle)
    shell=mono.shell_mono()
    socle=base()
    cyl=chamber()
    tray=fx.support_esp32_amovible()
    screen=fx.support_ecran_assemble()
    bme=fx.porte_bme280_sur_fentes_existantes()
    print('Outer XY bounds',OUTER.bounds)
    print('Gross volume cm3',INNER.area*(v6.CAISSON_H-v6.CAISSON_CAP)/1000)
    # Export provisional previews; collision audit below remains mandatory.
    export(socle,'02_socle_V7_PREVIEW_HP_D72_PCD84')
    export(cyl,'03_caisson_V7_PREVIEW_optimise')
    export(cq.Compound.makeCompound([shell.val(),socle.val(),cyl.val()]),'00_KIMIA_V7_MONOBLOC_APERCU')
    export(cq.Compound.makeCompound([socle.val(),cyl.translate((0,0,40)).val(),shell.translate((0,0,140)).val()]),'00_KIMIA_V7_MONOBLOC_ECLATE')
    for item,label in ((socle,'socle'),(cyl,'caisson')):
        assert item.val().isValid() and len(item.solids().vals())==1,label
        assert shell.val().intersect(item.val()).Volume()<.02,('coque collision',label)
    assert socle.val().intersect(cyl.val()).Volume()<.02,'caisson socle'
    traveling=cyl.union(tray).val()
    for shift in (-75.,-60.,-45.,-30.,-20.,-10.,-5.,0.):
        item=traveling.translate((0,0,shift))
        for obstacle,name in ((shell.val(),'coque'),(screen.val(),'ecran'),(bme.val(),'BME')):
            assert item.intersect(obstacle).Volume()<.02,('insertion caisson',shift,name)
    print('Audit CAD nominal OK; validation physique et HP reel encore requis')

if __name__=='__main__':
    main()
