"""A9 independent rear ESP feasibility audit, explicitly includes CE70PR.
Does not modify the approved exterior or previous mechanical revisions.
All sample positions are preliminary PCB envelopes, not connectors or fixings.
"""
import json
from pathlib import Path
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1
OUT=Path(__file__).parent/"AUDIT_ESP32_REAR_A9.json"
def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell().val()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    ch=a1.chamber()[0].val()
    pieces={
        'coque':shell,'caisson_A3':ch,'HP_CE70PR':hp.val(),
        'PR_gauche':prs[0].val(),'PR_droit':prs[1].val(),
        'ecran':screen.val(),'PCB_XVF_nominal':xvf.val()
    }
    # Four orientations: wide or narrow vertical; axial horizontal for reference.
    orientations={
        'vertical_64Z': (28.,13.,64.),
        'vertical_64X': (64.,13.,28.),
        'vertical_64Y': (13.,64.,28.),
        'horizontal_64Y': (28.,64.,13.),
    }
    results={}
    for name,dims in orientations.items():
        matches=[];mechanical=[]
        for x in (-10,0,10):
            for y in (20,25,30,35,40,45,50):
                for z in (35,45,55,65,75,85):
                    if z-dims[2]/2<5 or z+dims[2]/2>103:
                        continue
                    board=a1.B(x,y,z,*dims).val()
                    # Fast reject: only inspect chamber after all other
                    # components (particularly CE70PR) have been cleared.
                    collides=False
                    for typ,shape in pieces.items():
                        if typ=='caisson_A3':continue
                        if board.intersect(shape).Volume()>.05:
                            collides=True
                            break
                    if collides: continue
                    chamber_hit=round(board.intersect(ch).Volume(),2)
                    mechanical.append({'xyz':[x,y,z],'chamber_overlap_mm3':chamber_hit})
                    if chamber_hit<=.05:matches.append([x,y,z])
        results[name]={
            'dimensions_xyz':list(dims),
            'clear_of_all_existing_parts':matches,
            'free_except_existing_chamber':mechanical,
            'count_full':len(matches),'count_except_chamber':len(mechanical)
        }
        print("A9",name,"clear",len(matches),"without chamber",len(mechanical),
              "candidates",[m for m in mechanical if m['chamber_overlap_mm3']>0][:10])
    output={
        'status':'DIAGNOSTIC_ONLY',
        'exterior_unchanged':True,
        'includes_CE70PR':True,
        'note':'Cases with collision only against caisson may support a future sealed local electronics pocket. No cut or acoustic net volume is validated here.',
        'orientation_results':results,
        'unknowns':['cables, mounting holes, power jack, insertions, heat, real XVF ribbon']
    }
    OUT.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print("A9_SUMMARY",json.dumps({k:[v['count_full'],v['count_except_chamber']]
                              for k,v in results.items()}))
    return output
if __name__=='__main__':run()
