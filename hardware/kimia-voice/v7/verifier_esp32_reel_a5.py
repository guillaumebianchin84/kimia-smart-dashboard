"""A5: exploration fine de l'implantation ESP32 seul sur le caisson A3.

Ce diagnostic conserve la CAO A1/A2/A3 inchangée. Il prend en compte une
enveloppe connecteur du XVF, des incertitudes de position et les pieces CAO.
Les dimensions du corps de connecteur sont mesurées; le centre est approximatif
(18 mm du centre du XVF, signe déduit de la photo verso).
La nappe hors connecteur et les fils de l'ESP ne sont pas encore modélisés.
"""
import json
import math
from pathlib import Path
import cadquery as cq
import generer_kimia_v7_audio_a3_design as a3

a1 = a3.a1
v6 = a3.v6
OUT = Path(__file__).parent / "AUDIT_ESP32_A5_RESULTAT.json"

BOARD_X = 28.0
BOARD_Y = 64.0
BOARD_Z = 13.0
SUPPORT_Z = 2.0  # hypothesis, no footprint outside 28x64
Z0 = a1.LOW_TOP + SUPPORT_Z
PCB_XVF_Z = v6.BODY_TOP + 4.8
CONNECTOR_BOTTOM = PCB_XVF_Z - 20.0

# With USB-C oriented to +Y, photo of reverse side suggests the connector
# on the X side, 33 mm long approximately parallel to Y.
# The centre is relative to centre of board (0, TOP_CENTER_Y), NOT origin.
CONNECTOR_X = 18.0
CONNECTOR_Y = v6.TOP_CENTER_Y
CONNECTOR_SIZE_X = 8.0
CONNECTOR_SIZE_Y = 33.0
CLEARANCE_XY = 3.0
UNCERTAINTY_X = (-3., 0., 3.)
UNCERTAINTY_Y = (-5., 0., 5.)

def board(x,y):
    return a1.B(x,y,Z0+BOARD_Z/2.,BOARD_X,BOARD_Y,BOARD_Z).val()

def support(x,y):
    # A placeholder narrow plate entirely inside the board footprint.
    # Actual clip/boss positions and screws are not yet measured.
    return a1.B(x,y,a1.LOW_TOP+SUPPORT_Z/2.,20.,50.,SUPPORT_Z).val()

def rect_gap(x,y,cx,cy):
    dx=abs(x-cx)-(BOARD_X+CONNECTOR_SIZE_X)/2.
    dy=abs(y-cy)-(BOARD_Y+CONNECTOR_SIZE_Y)/2.
    if dx>0 and dy>0:
        return math.hypot(dx,dy)
    return max(dx,dy)  # positive = disjoint; <=0 = overlap

def evaluate():
    shell=a3.design_shell().val()
    chamber=a1.chamber()[0].val()
    screen=a1.screen_retainer().val()
    hp,prs,_,screen_envelope,xvf,_=a1.envelopes()
    others={"screen_retainer":screen,"screen_envelope":screen_envelope,
            "passif_gauche":prs[0].val(),"passif_droit":prs[1].val(),
            "xvf_board_nominal":xvf.val()}
    good=[]
    rejected={"shell":0,"chamber":0,"support_on_chamber":0,
              "other":0}
    # Fine scan X, sparse Y around the best region; orientation Y only.
    for x in range(-9,10):
        for y in range(-30,31,5):
            b=board(x,y)
            sp=support(x,y)
            if b.intersect(shell).Volume()>.05:
                rejected["shell"]+=1; continue
            if b.intersect(chamber).Volume()>.05:
                rejected["chamber"]+=1; continue
            if sp.intersect(chamber).Volume()>.05:
                rejected["support_on_chamber"]+=1; continue
            overlaps={name:round(b.intersect(shape).Volume(),3)
                      for name,shape in others.items()}
            if any(val>.05 for val in overlaps.values()):
                rejected["other"]+=1; continue
            gaps=[]
            for offsetx in UNCERTAINTY_X:
                for offsety in UNCERTAINTY_Y:
                    gaps.append(rect_gap(x,y,CONNECTOR_X+offsetx,
                                         CONNECTOR_Y+offsety))
            nominal=rect_gap(x,y,CONNECTOR_X,CONNECTOR_Y)
            worst=min(gaps)
            good.append({"x":x,"y":y,"board_z_mm":[Z0,Z0+BOARD_Z],
                         "connector_xy_nominal_clear_mm":round(nominal,2),
                         "connector_xy_worst_case_clear_mm":round(worst,2),
                         "nominal_3mm_margin":nominal>=CLEARANCE_XY,
                         "robust_3mm_margin":worst>=CLEARANCE_XY,
                         "other_intersections_mm3":overlaps})
    nominal=[v for v in good if v["nominal_3mm_margin"]]
    robust=[v for v in good if v["robust_3mm_margin"]]
    # Named examples with best margin (if any), do not label them confirmed.
    nominal.sort(key=lambda q:(-q["connector_xy_nominal_clear_mm"],
                                abs(q["y"]),abs(q["x"])))
    robust.sort(key=lambda q:(-q["connector_xy_worst_case_clear_mm"],
                              abs(q["y"]),abs(q["x"])))
    output={
        "scope":"Fine X scan ESP32 28x64x13 + underside 20x50x2 support proxy",
        "model":"V7 A3 design shell + A1 caisson and audio envelopes",
        "position_reference":"PCB XVF centre y=-5.8, connecteur suppose X+18",
        "measured":{"esp32_mm":[64.,28.,13.],
                    "xvf_connector_body_mm":[33.,8.],
                    "xvf_connector_depth_mm":20.,
                    "xvf_connector_distance_from_centre_mm_approx":18.},
        "assumptions":{"connector_centre_xy_mm":[CONNECTOR_X,CONNECTOR_Y],
                       "x_error_mm":list(UNCERTAINTY_X),
                       "y_error_mm":list(UNCERTAINTY_Y),
                       "clearance_min_mm":CLEARANCE_XY,
                       "board_installation":"sur toit central avec cale de 2 mm",
                       "pcb_connector_effective_height":"unknown",
                       "centre_sign":"mirror remains to verify"},
        "positions_without_solid_collision":len(good),
        "nominal_3mm_count":len(nominal),
        "robust_3mm_count":len(robust),
        "best_nominal":nominal[:12],
        "best_robust":robust[:12],
        "rejected":rejected,
        "remaining_unknowns":[
            "XY orientation of XVF real board relative to A3 support",
            "ribbon departure, loop and wires are larger than connector body",
            "ESP pins/wires power and heat, screw mounting pattern",
            "insertion/removal of ESP+caisson with populated cable bundle",
            "the proxy 20x50x2 support is not a designed fixing",
        ],
        "status":"screening_only_not_print_ready",
    }
    OUT.write_text(json.dumps(output,indent=2,ensure_ascii=False)+"\n")
    print("A5",json.dumps({k:v for k,v in output.items()
                            if k not in ("best_nominal","best_robust")},
                           ensure_ascii=False))
    print("BEST_NOMINAL",json.dumps(nominal[:12],ensure_ascii=False))
    print("BEST_ROBUST",json.dumps(robust[:12],ensure_ascii=False))
    return output

if __name__=="__main__":
    evaluate()
