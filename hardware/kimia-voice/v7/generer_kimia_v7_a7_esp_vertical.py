"""V7 A7 concept: ESP32 vertical at rear + taller acoustic chamber.

ISOLATED preview only. Does not modify A1/A2/A3 or external silhouette.
Measured ESP envelope 28x13x64 in X,Y,Z (vertical), 13 mm includes pins.
Measured XVF plug 33x8, centre ~18 from PCB centre and 20 down.
Physical orientation, wires, fixings, solder terminals and seal remain unverified.
"""
import json
from pathlib import Path
from shapely.geometry import box
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1 = a3.a1
v6 = a3.v6
OUT = Path(__file__).parent / "audio_a7_esp_vertical_preview"
OUT.mkdir(exist_ok=True)
# All dimensions in mm; rear Y positive, front Y negative.
ROOF_Z = 94.0  # old central roof: 80
CAP = 3.5
WALL = 3.5
ESP_X, ESP_Y, ESP_Z = 0., 57., 56.
ESP_DIM = (28., 13., 64.)
ESP_STANDOFF_GAP = 3.5  # study only, measured fixing holes unavailable
# Remove the acoustic wall beyond this rear plane, inside the outer shell.
NOTCH_FRONT_Y = 47.0
NOTCH_HALF_X = 19.0
# Connector body is +X in model hypothesis, may be mirrored
CONNECTOR_SIGN = 1
CONNECTOR_CX = CONNECTOR_SIGN * 18.
CONNECTOR_CY = v6.TOP_CENTER_Y
CONNECTOR_L = 33.
CONNECTOR_W = 8.
CONNECTOR_REAR_Z = v6.BODY_TOP + 4.8 - 20.0  # 82.8
CONNECTOR_POCKET_TOP = a1.HIGH_TOP + 1.
CONNECTOR_POCKET_BOTTOM = 79.0  # 3.8 mm below measured bottom
CONNECTOR_POCKET_MARGIN = 3.0
CLEARANCE_SUPPORT = 2.
FNEW = a1.F.difference(box(-NOTCH_HALF_X, NOTCH_FRONT_Y, NOTCH_HALF_X, 100.))
assert FNEW.is_valid and FNEW.geom_type == "Polygon"
INEW = FNEW.buffer(-WALL)
assert INEW.is_valid and not INEW.is_empty

def mk_esp():
    return a1.B(ESP_X,ESP_Y,ESP_Z,*ESP_DIM)

def connector():
    return a1.B(CONNECTOR_CX,CONNECTOR_CY,
        (CONNECTOR_REAR_Z + v6.BODY_TOP + 4.8)/2,
        CONNECTOR_W, CONNECTOR_L, 20.)

def chamber():
    z=v6.BASE_H
    # Retain low roof and side lobes; only central strip is extended.
    c=a1.solid(FNEW,z,a1.LOW_TOP-z)
    sides=[FNEW.intersection(box(a,-100.,b,100.)) for a,b in
           [(-100.,-a1.SIDE_START),(a1.SIDE_START,100.)]]
    centre=FNEW.intersection(box(-19.,-100.,19.,100.))
    c=c.union(a1.solid(centre,a1.LOW_TOP-.3,ROOF_Z-a1.LOW_TOP+.3))
    for side in sides:
        if not side.is_empty: c=c.union(a1.solid(side,a1.LOW_TOP-.3,
                                               a1.HIGH_TOP-a1.LOW_TOP+.3))
    air=a1.solid(INEW,z-.2,a1.LOW_TOP-CAP-z+.2)
    inner_centre=INEW.intersection(box(-15.5,-100.,15.5,100.))
    air=air.union(a1.solid(inner_centre,a1.LOW_TOP-CAP-.3,
                            ROOF_Z-CAP-(a1.LOW_TOP-CAP)+.3))
    for side in sides:
        q=side.buffer(-WALL)
        if not q.is_empty:
            air=air.union(a1.solid(q,a1.LOW_TOP-CAP-.3,
                                    a1.HIGH_TOP-CAP-(a1.LOW_TOP-CAP)+.3))
    # Rebuild passive basket pockets and their air cavity as in A1.
    for sign in (-1,1):
        def inward(r,depth,offset=0):
            x=a1.PR_X-offset-depth if sign>0 else -a1.PR_X+offset
            return a1.xcyl(r,depth,x,a1.PR_Y,a1.PR_Z)
        c=c.union(inward(30.6,25.6))
        air=air.union(inward(27.6,22.6,1.))
    # Beneath plug pocket, reserve a 3.5 mm acoustic sealed roof and walls.
    px=CONNECTOR_W + 2*CONNECTOR_POCKET_MARGIN
    py=CONNECTOR_L + 2*CONNECTOR_POCKET_MARGIN
    exclusion=a1.B(CONNECTOR_CX,CONNECTOR_CY,(ROOF_Z+74.)/2,
                   px+2*WALL,py+2*WALL,ROOF_Z-74.)
    air=air.cut(exclusion)
    c=c.cut(air)
    pocket=a1.B(CONNECTOR_CX,CONNECTOR_CY,
                (CONNECTOR_POCKET_BOTTOM+CONNECTOR_POCKET_TOP)/2,
                px,py,CONNECTOR_POCKET_TOP-CONNECTOR_POCKET_BOTTOM)
    c=c.cut(pocket)
    # Radial openings for both passive radiators, unchanged locations.
    for sign in (-1,1):
        start=sign*a1.PR_X-10.
        c=c.cut(a1.xcyl(a1.PR_CUT/2,20.,start,a1.PR_Y,a1.PR_Z))
    # Existing audio cable passage must be rethought/resealed for new chamber.
    # Do NOT blindly cut it; it would break the acoustic seal in this preview.
    return c,air

def run():
    shell=a3.a2.smooth_shell() if False else None
    # A3 top is smoothed by applying A2 replacement to A3 design shell.
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell()
    c,air=chamber()
    esp=mk_esp()
    conn=connector()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    screen_support=a1.screen_retainer()
    checks={
        'esp/chamber':esp.intersect(c).val().Volume(),
        'esp/shell':esp.intersect(shell).val().Volume(),
        'esp/screen':esp.intersect(screen).val().Volume(),
        'esp/PR_left':esp.intersect(prs[0]).val().Volume(),
        'esp/PR_right':esp.intersect(prs[1]).val().Volume(),
        'esp/XVF_connector':esp.intersect(conn).val().Volume(),
        'chamber/shell':c.intersect(shell).val().Volume(),
        'chamber/screen':c.intersect(screen).val().Volume(),
        'chamber/screen_support':c.intersect(screen_support).val().Volume(),
        'chamber/XVF_board':c.intersect(xvf).val().Volume(),
        'chamber/XVF_connector':c.intersect(conn).val().Volume(),
        'chamber/PR_left':c.intersect(prs[0]).val().Volume(),
        'chamber/PR_right':c.intersect(prs[1]).val().Volume(),
        'chamber/HP':c.intersect(hp).val().Volume(),
    }
    gross_ml=air.val().Volume()/1000
    net_ml=gross_ml-air.val().intersect(hp.union(prs[0]).union(prs[1]).val()).Volume()/1000
    for name,obj in [('01_CAISSON_A7_PREVIEW',c),
                     ('02_ESP32_VERTICAL_GABARIT',esp),
                     ('03_CONNECTEUR_XVF_HYPOTHESE',conn)]:
        cq.exporters.export(obj,str(OUT/(name+'.stl')))
        cq.exporters.export(obj,str(OUT/(name+'.step')))
    asm=cq.Compound.makeCompound([shell.val(),a1.base().val(),
                                  c.val(),esp.val(),conn.val(),xvf.val(),
                                  prs[0].val(),prs[1].val(),hp.val()])
    cq.exporters.export(asm,str(OUT/'00_ASSEMBLAGE_A7_ETUDE.step'))
    cq.exporters.export(asm,str(OUT/'00_ASSEMBLAGE_A7_ETUDE.stl'))
    result={
      'status':'PREVIEW_ONLY_NOT_PRINT_VALIDATED',
      'exterior_unchanged':True,
      'roof_old_z':a1.LOW_TOP,
      'roof_new_z':ROOF_Z,
      'rear_notch_front_y':NOTCH_FRONT_Y,
      'esp_center_xyz':[ESP_X,ESP_Y,ESP_Z],
      'esp_dimensions_xyz':ESP_DIM,
      'connector_center_xy_assumption':[CONNECTOR_CX,CONNECTOR_CY],
      'connector_bottom_z_from_measured_20mm':CONNECTOR_REAR_Z,
      'acoustic_gross_ml_candidate':round(gross_ml,2),
      'acoustic_net_ml_candidate':round(net_ml,2),
      'acoustic_net_ml_A2_reference':376.14,
      'overlaps_mm3':{k:round(v,3) for k,v in checks.items()},
      'unknowns':['rear wall thickness, fit and real ESP connector clearance',
                  'power opening and screws in rear wall',
                  'PCB mounting and bottom insertion',
                  'cable passage and chamber sealing',
                  'actual XVF connector sign and plugged cable tail clearance',
                  'microphone cable and board fixing',
                  'thermals, manufacturing tolerances, volume acoustic resonance'],
    }
    (OUT/'AUDIT_A7.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('A7_REPORT',json.dumps(result,ensure_ascii=False))
    if any(v>.05 for v in checks.values()):
        print('A7_NOT_VALIDATED: intersections must be resolved, NOT ignored')
    return result

if __name__=='__main__': run()
