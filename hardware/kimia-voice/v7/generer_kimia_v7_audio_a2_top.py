"""V7 Audio A2 - smooth integrated white top, no acrylic.
Visual/mechanical preview only. A1 audio geometry is unchanged.
Microphone ports and final three PCB fasteners deliberately not drilled.
"""
import json
from pathlib import Path
import generer_kimia_v7_audio_a1 as a1
v6=a1.v6
fx=a1.fx
OUT=Path(__file__).resolve().parent/'audio_a2_top'
OUT.mkdir(exist_ok=True)
a1.OUT=OUT
original_shell=a1.shell
TOP_Z=v6.BODY_TOP+v6.TOP_H
LIGHT_T=.8
CENTER_T=1.2
CLEAR_R=50.8
CENTER_R=34.0  # provisional LED region; verify on actual board

def smooth_shell():
    # Keep all A1 geometry below the crown, replace crown and acrylic recess.
    lower=original_shell().cut(v6.slab(v6.BODY_TOP,v6.TOP_H+.1))
    crown=v6.slab(v6.BODY_TOP-.15,v6.TOP_H+.15)
    crown=crown.cut(v6.cylinder(CLEAR_R,TOP_Z-LIGHT_T-(v6.BODY_TOP-.3),
                               y=v6.TOP_CENTER_Y,z=v6.BODY_TOP-.3))
    # Locally thicker centre on INSIDE, exterior remains a single flat plane.
    crown=crown.union(v6.cylinder(CENTER_R,CENTER_T,
                                  y=v6.TOP_CENTER_Y,z=TOP_Z-CENTER_T))
    # Temporary existing clip pockets until actual three fasteners are measured.
    for angle in a1.mono.XVF_CLIPS:
        x,y=fx.polar(angle)
        crown=crown.cut(v6.cylinder(fx.XVF_CLIP_WELL_R,5.05,
                                    x,y,v6.BODY_TOP-.05))
    return lower.union(crown)

def run():
    a1.shell=smooth_shell
    a1.run()
    sh=smooth_shell()
    hp,prs,esp,screen,xvf,fronts=a1.envelopes()
    checks={'shell/XVF nominal board':round(sh.val().intersect(xvf.val()).Volume(),3),
            'shell/ESP nominal envelope':round(sh.val().intersect(esp.val()).Volume(),3)}
    report=json.loads((OUT/'AUDIT_A1.json').read_text())
    report['top_revision']='A2_SMOOTH_NO_PLEXI'
    report['top_mm']={'outer_z':TOP_Z,'light_thickness':LIGHT_T,'center_thickness':CENTER_T}
    report['top_extra_overlaps_mm3']=checks
    report['unknowns']=[u for u in report['unknowns'] if u!='XVF top without plexi']+[
        '4 microphone ports, acoustic gaskets and exact coordinates not yet modelled',
        '3 actual PCB mounting points and connector/component heights',
        'white filament light transmission and roof rigidity / print orientation']
    (OUT/'AUDIT_A2_TOP.json').write_text(json.dumps(report,indent=2))
    print('A2 TOP',json.dumps(checks),flush=True)
    assert max(checks.values())<.05,'New roof interference'
    # Independent coupons, 20 x 20, to assess translucency with actual LEDs.
    for t in (.6,.8,1.,1.2):
        a1.export(a1.cq.Workplane('XY').box(20,20,t).translate((0,0,t/2)),
                  'TEST_LED_'+str(t).replace('.','p')+'mm')
if __name__=='__main__': run()
