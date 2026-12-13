"""A11 feasibility study: ESP32 vertical in front below an elevated display.
Separate design study; no approved A3 exports are replaced.
32 mm high space below display required for 28 mm PCB and clearance.
The actual PCB connector, power access, mounting screws and cables remain unknown.
"""
import json
from pathlib import Path
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1;v6=a3.v6
OUT=Path(__file__).parent/'AUDIT_ESP32_AVANT_A11.json'
def run():
    old=v6.SCREEN_Z
    results=[]
    hp,prs,_,_,xvf,_=a1.envelopes()
    caisson=a1.chamber()[0]
    for screen_z in (53.5,59.,64.):
        v6.SCREEN_Z=screen_z
        a3.a2.original_shell=a3.design_shell
        shell=a3.a2.smooth_shell().val()
        screen=a1.envelopes()[3].val()
        retainer=a1.screen_retainer().val()
        good=[];near=[]
        for x in (0.,):
            for y in (-57.,-53.,-49.,-45.):
                for z in (19.,24.,29.):
                    board=a1.B(x,y,z,64.,13.,28.).val()
                    checks={}
                    for key,obj in [
                        ('coque',shell),('caisson',caisson.val()),
                        ('HP',hp.val()),('PR_gauche',prs[0].val()),
                        ('PR_droit',prs[1].val()),
                        ('ecran',screen),('retenue_ecran',retainer),
                        ('PCB_XVF',xvf.val())]:
                        checks[key]=round(board.intersect(obj).Volume(),3)
                        if checks[key]>.05:break
                    collisions={k:v for k,v in checks.items() if v>.05}
                    if not collisions:good.append([x,y,z])
                    elif len(collisions)==1:
                        near.append({'xyz':[x,y,z],'collision':collisions})
        results.append({'screen_center_z':screen_z,'screen_lift_mm':screen_z-old,
                        'esp_vertical_orientation':'64 X, 13 Y, 28 Z',
                        'fully_clear_positions':good,'one_obstacle':near[:10]})
        print('A11',screen_z,'clear',good,'near',near[:6])
    v6.SCREEN_Z=old
    result={'status':'DIAGNOSTIC_ONLY','exterior_A3_unchanged_in_repo':True,
            'screen_changes_only_virtual':True,'front_screen_shifts':results,
            'missing':['ESP connectors and screws','bottom insertion','usable wall thickness',
                       'screen ribbon clearance','thermal and cable harness']}
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':run()
