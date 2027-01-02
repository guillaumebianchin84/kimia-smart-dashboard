"""V7 A3 design study: centred screen, three honeycomb openings.
A1/A2 remain untouched. Lower grille is a separate aesthetic mock-up:
attachment, actual membrane excursion, airflow and printability not validated.
"""
import json
import math
from pathlib import Path
from shapely.geometry import Point, Polygon
import generer_kimia_v7_audio_a2_top as a2
a1=a2.a1
v6=a1.v6
cq=a1.cq
OUT=Path(__file__).resolve().parent/'audio_a3_design'
OUT.mkdir(exist_ok=True)
a1.OUT=OUT
a2.OUT=OUT
OLD_SCREEN_Z=v6.SCREEN_Z
v6.SCREEN_Z=(v6.BASE_Z+a2.TOP_Z)/2
PITCH=9.5
WEB=1.5
APOTHEM=(PITCH-WEB)/2
R_HEX=APOTHEM/math.cos(math.pi/6)
SIDE_R=29.
BOTTOM_R=32.5

def pattern(radius):
    # Triangular array, hexagons have opposing flat faces 8 mm apart.
    # Clip to circular opening while retaining a continuous outside rim.
    limit=Point(0,0).buffer(radius,resolution=64)
    holes=[]
    for j in range(-8,9):
        for i in range(-8,9):
            u=PITCH*(i+.5*(j%2))
            w=PITCH*math.sqrt(3)/2*j
            hexagon=Polygon([(u+R_HEX*math.cos(math.radians(30+60*k)),
                              w+R_HEX*math.sin(math.radians(30+60*k))) for k in range(6)])
            p=hexagon.intersection(limit)
            if p.geom_type=='Polygon' and p.area>=8.:
                holes.append(p)
    return holes

def cut_pattern(body,plane,length,holes):
    tools=[]
    for p in holes:
        coords=list(p.exterior.coords)[:-1]
        tools.append(cq.Workplane(plane).polyline(coords).close().extrude(length).val())
    return body.cut(cq.Compound.makeCompound(tools))

def design_shell():
    s=a1.mono.shell_mono()
    for x in (-33.,33.):
        s=s.cut(a1.B(x,v6.FRONT_Y+a1.SCREEN_BOSS_END+3.,v6.SCREEN_Z,11.6,6.,11.6))
    for sign in (-1,1):
        # Same relief as A1: preserve swept membrane clearance.
        start=a1.PR_X+2. if sign>0 else -(a1.PR_X+9.)
        s=s.cut(a1.xcyl(27.5,7.,start,a1.PR_Y,a1.PR_Z))
        plane=cq.Plane(origin=(45. if sign>0 else -85.,a1.PR_Y,a1.PR_Z),
                       xDir=(0,1,0),normal=(1,0,0))
        s=cut_pattern(s,plane,40.,pattern(SIDE_R))
    return s

def lower_grille():
    # Standalone mock-up: do not fuse to the validated A2 socle or guess
    # attachment. It is placed provisionally below the nominal flange.
    s=v6.cylinder(35.5,1.8,0,a1.HP_Y,-7.)
    plane=cq.Plane(origin=(0,a1.HP_Y,-7.2),xDir=(1,0,0),normal=(0,0,1))
    return cut_pattern(s,plane,2.2,pattern(BOTTOM_R))

def export(obj,name):
    a1.export(obj,name)

def run():
    a2.original_shell=design_shell
    a1.shell=a2.smooth_shell
    sh=a1.shell()
    ba=a1.base()
    gr=lower_grille()
    hp,prs,esp,screen,xvf,fronts=a1.envelopes()
    export(sh,'01_COQUE_A3_DESIGN_NID_ABEILLE')
    export(gr,'05_GRILLE_INFERIEURE_A3_MAQUETTE')
    # Exterior preview intentionally does not display internal PCB or chamber
    # as visible surfaces; the screen proxy remains in its new position.
    display=v6.axis_y_cylinder(27.5,.7,0,v6.FRONT_Y+.65,v6.SCREEN_Z)
    export(cq.Compound.makeCompound([p.val() for p in [sh,ba,gr,display]]),
           '00_KIMIA_A3_DESIGN_EXTERIEUR')
    assert all(p.val().isValid() and len(p.solids().vals())==1 for p in (sh,ba,gr))
    checks={'screen_z_old_mm':OLD_SCREEN_Z,'screen_z_new_mm':v6.SCREEN_Z,
            'screen_center_shift_mm':v6.SCREEN_Z-OLD_SCREEN_Z,
            'pitch_mm':PITCH,'web_mm':WEB,
            'projected_side_pattern_open_cm2':round(sum(p.area for p in pattern(SIDE_R))/100,2),
            'projected_bottom_pattern_open_cm2':round(sum(p.area for p in pattern(BOTTOM_R))/100,2),
            'bottom_grille_mockup_z_mm':[-7.,-5.2],
            'bottom_grille_nominal_table_gap_mm':3.,
            'shell/XVF nominal mm3':round(sh.val().intersect(xvf.val()).Volume(),3),
            'shell/ESP nominal mm3':round(sh.val().intersect(esp.val()).Volume(),3),
            'grille/HP static envelope mm3':round(gr.val().intersect(hp.val()).Volume(),3),
            'grille/base mm3':round(gr.val().intersect(ba.val()).Volume(),3),
            'status':'DESIGN_PREVIEW_ONLY',
            'limitations':['projected areas, not effective shell airflow',
                           'bottom grille not attached; actual moving membrane clearance and underbody airflow unverified',
                           'all mounting and power connector dimensions pending',
                           'chamber geometry unchanged; expansion pending',
                           'microphone openings and actual XVF fasteners pending']}
    (OUT/'DESIGN_A3.json').write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2),flush=True)
    # Full existing A1 audit, including screen reposition and side ribs.
    # Export design preview before audit so failed checks can be investigated.
    a1.run()
    assert max(checks[k] for k in ('shell/XVF nominal mm3','shell/ESP nominal mm3',
                                   'grille/HP static envelope mm3','grille/base mm3'))<.05
if __name__=='__main__': run()
