"""A41: find usable front underside volumes before designing the holder.
A40 rejected before final validation; report every filter rather than
assuming the sensor cannot fit. No STEP changes.
"""
import json,itertools
from collections import Counter
from pathlib import Path
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,bbox,valid
OUT=Path(__file__).parent/"audit_a41_bme_avant_compact"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(*x):return a.zc(*x)
def overlaps(w,q):
    b=w.val().BoundingBox();c=q.val().BoundingBox()
    return all(getattr(b,k+"max")>getattr(c,k+"min") and getattr(c,k+"max")>getattr(b,k+"min") for k in "xyz")
def hits(w,obs):
    return {n:round(hit(w,q),5) for n,q in obs.items() if overlaps(w,q)}
def fail(w,obs):return [n for n,val in hits(w,obs).items() if val>=.001]
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
    sh=a.load(a.HERE/"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step")
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model()
    p=a.HERE/"preview_a26_consolidation_FIXATIONS"
    old=a.load(p/"00_A26_SOCLE_6VIS_HP_CORRIGE.step")
    cage=a.load(p/"complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step")
    base=ba.cut(cage.cut(old));assert valid(base)
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]+[(x,a.a1.HP_Y+y) for x in (-27.5,27.5) for y in (-27.5,27.5)]+[(41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965)]
    guards={"vis"+str(i):Z(3.5,10,x,y,-10) for i,(x,y) in enumerate(axes)}
    blockers=dict(HP=hp,base=base,coque=sh,caisson=ca,joint=joint,**guards)
    wires=dict(HP=hp,coque=sh,caisson=ca,joint=joint,**guards)
    r={"revision":"A41","liberation_impression":False,"status":"enveloppes seulement, aucun support exporte","sizes":[]}
    def save(): (OUT/"AUDIT_A41.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    for sx,sy in ((24,18),(20,16),(18,15),(16.5,13.5)):
        count=Counter();cand=[];samples=[]
        for x,y,ang in itertools.product(range(-24,25,4),range(-56,-33,2),(0,90)):
            dx,dy=(sx,sy) if ang==0 else (sy,sx)
            rect=a.a1.box(x-dx/2,y-dy/2,x+dx/2,y+dy/2)
            if not v.PROFILE.buffer(-5).contains(rect):
                count["retrait_peripherique"]+=1;continue
            w=B(x,y,-4.025,dx,dy,7.95)
            f=fail(w,blockers)
            if f:
                count.update("collision_"+n for n in f);continue
            # Module envelope at z=-0.3 to -6.3, cover nominal bottom -8.
            mx,my=(13.5,10.5) if ang==0 else (10.5,13.5)
            module=B(x,y,-3.3,mx,my,6)
            # Candidate wire passage through base up into front electronics.
            # May exit slightly outside enclosure and be routed beneath an
            # extended opaque cap; such route is explicitly not final.
            routes=[]
            for ox,oy in ((0,-dy/2+1.6),(0,dy/2-1.6),(-dx/2+1.6,0),(dx/2-1.6,0),(0,-dy/2-2),(0,dy/2+2)):
                wx,wy=x+ox,y+oy
                if not v.PROFILE.buffer(-3).contains(a.a1.box(wx-1.5,wy-1.5,wx+1.5,wy+1.5)):continue
                wire=Z(1.5,10,wx,wy,-2)
                if fail(wire,wires):continue
                if hit(wire,module)>=.001:continue
                routes.append([wx,wy])
            if not routes:count["aucun_passage_fil"]+=1
            cand.append({"center":[x,y],"rotation":ang,"wire_candidates":routes,"setback_mm":round(rect.distance(v.PROFILE.boundary),3)})
        cand.sort(key=lambda t:(not t["wire_candidates"],abs(t["center"][0]),abs(t["center"][1]+48),-t["setback_mm"]))
        r["sizes"].append({"size":[sx,sy],"rejections":dict(count),"free_envelopes":len(cand),"with_wire":sum(bool(t["wire_candidates"]) for t in cand),"candidates":cand[:30]})
        save();print("A41",sx,sy,len(cand),r["sizes"][-1]["with_wire"],dict(count),flush=True)
    r["limitations"]=["6 mm BME hypothetical compact wiring","2 mm nominal clearance to floor","no screw retention, cover or thermal/visibility validation","old vents retained until final placement"]
    save()
if __name__=="__main__":main()
