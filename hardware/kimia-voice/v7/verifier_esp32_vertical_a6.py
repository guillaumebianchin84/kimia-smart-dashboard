"""A6 diagnostic: ESP32 vertical contre la face arrière, aucun changement de CAO.
Vue du PCB: longueur 64 verticale Z, largeur 28 selon X, épaisseur
encombrement 13 selon Y. Gabarit; câbles/support non inclus.
"""
import json
from pathlib import Path
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1
out=Path(__file__).parent/'AUDIT_ESP32_VERTICAL_A6.json'
def run():
    shell=a3.design_shell().val()
    chamber=a1.chamber()[0].val()
    screen=a1.screen_retainer().val()
    hp,prs,_,screenenv,xvf,_=a1.envelopes()
    pieces={'shell':shell,'chamber':chamber,'screen':screen,'screen_env':screenenv.val(),
            'PR_l':prs[0].val(),'PR_r':prs[1].val(),'xvf_board_nominal':xvf.val()}
    good=[];near=[];counts={n:0 for n in pieces}
    # y>0 is rear from screen (front negative Y); if y too close to
    # shell outer wall, overlap expected. Z centre variable.
    for x in range(-20,21,10):
        for y in range(25,71,5):
            for z in range(35,76,10):
                b=a1.B(x,y,z,28.,13.,64.).val()
                v={}
                for name,s in pieces.items():
                    vol=round(b.intersect(s).Volume(),2)
                    v[name]=vol
                    if vol>.05:
                        break
                for name,val in v.items():
                    if val>.05: counts[name]+=1
                hits=sum(q>.05 for q in v.values())
                if hits==0:good.append([x,y,z])
                if hits<=2:
                    near.append({'x_y_z':[x,y,z],'hits':{k:v2 for k,v2 in v.items() if v2>.05}})
    output={'model':'V7 A3 unchanged','orientation':'ESP PCB 28 X, 13 Y, 64 Z',
            'search':{'x_mm':[-20,20,10],'y_mm':[25,70,5],'z_mm':[35,75,10]},
            'screened':5*10*5,'fully_collision_free':len(good),
            'collision_free_positions':good[:100],
            'near_2_intersections':near[:30],
            'collision_counts':counts,
            'warning':'Does NOT model wires, connectors, supports, or assembly sweep; rear wall power entry and fasteners not updated.'}
    out.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print('A6_SUMMARY',json.dumps({k:v for k,v in output.items() if k not in ('collision_free_positions','near_2_intersections')},ensure_ascii=False))
    print('A6_GOOD',good[:100])
    return output
if __name__=='__main__':run()
