"""A8 exhaustive-ish envelope search, no change to physical or acoustic parts.
Test 3 orthogonal PCB orientations, including vertical with long edge across Y.
Require board footprint inside silhouette, and check shell+real speaker proxy.
This is ONLY a free space search before creating an acoustic sealed notch.
"""
import json
from pathlib import Path
from shapely.geometry import box
import generer_kimia_v7_audio_a3_design as a3
a1=a3.a1;v6=a3.v6
out=Path(__file__).parent/'AUDIT_ESP32_A8.json'
def run():
    a3.a2.original_shell=a3.design_shell
    shell=a3.a2.smooth_shell().val()
    hp,prs,_,screen,xvf,_=a1.envelopes()
    pieces={'shell':shell,'hp':hp.val(),'pr_left':prs[0].val(),
            'pr_right':prs[1].val(),'screen':screen.val(),'xvf':xvf.val()}
    inner=a1.P.buffer(-4.)
    cases=[
        ('vertical_64Z', (28.,13.,64.), range(-20,21,5),range(15,61,3),range(42,76,3)),
        ('vertical_64X', (64.,13.,28.), range(-12,13,4),range(10,61,4),range(44,91,4)),
        ('vertical_64Y', (13.,64.,28.), range(-20,21,5),range(-5,36,5),range(45,96,5)),
    ]
    outputs={}
    for name,dims,xs,ys,zs in cases:
        good=[];tested=0;fail={k:0 for k in ['silhouette',*pieces]}
        for x in xs:
            for y in ys:
                footprint=box(x-dims[0]/2,y-dims[1]/2,
                              x+dims[0]/2,y+dims[1]/2)
                if not inner.contains(footprint):
                    fail['silhouette']+=len(zs);continue
                for z in zs:
                    if z-dims[2]/2<7 or z+dims[2]/2>102:
                        continue
                    tested+=1
                    b=a1.B(x,y,z,*dims).val()
                    collision=None
                    for typ,s in pieces.items():
                        if b.intersect(s).Volume()>.05:
                            collision=typ;fail[typ]+=1;break
                    if collision is None:good.append([x,y,z])
        outputs[name]={'dims_xyz_mm':dims,'tested_contained':tested,
                       'collision_free_count':len(good),
                       'collision_free_positions':good[:200],
                       'rejections':fail}
        print('A8_ORIENT',name,'count',len(good),'sample',good[:30])
    result={'status':'DIAGNOSTIC_ONLY','note':'free shell space is NOT yet outside sealed acoustic cavity',
            'search':outputs}
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('A8_COUNTS',json.dumps({k:v['collision_free_count'] for k,v in outputs.items()}))
    return result
if __name__=='__main__':run()
