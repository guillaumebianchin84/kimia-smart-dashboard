"""Front underside BME study requested by Guillaume. No old CAD overwritten."""
import json, math, itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a40_bme_avant"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(r,h,x,y,z):return a.zc(r,h,x,y,z)
def save(r): (OUT/"AUDIT_A40.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def chk(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clear(w,obs):return all(x<.001 for x in chk(w,obs).values())
def export(w,name):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    a.load(p)
    cq.exporters.export(w,str(p.with_suffix(".stl")))
    return True
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
    sh=a.load(a.HERE/"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64)
    r={"revision":"A40","liberation_impression":False,
       "user_constraint":"BME concealed under FRONT of base, preferentially centred; preserve outline and feet",
       "BME":{"trials":[],"selection":None}}
    # Remove ONLY added legacy cage by comparison with the A26 base
    # before BME support. Current A32 HP opening and lip relief retained.
    p=a.HERE/"preview_a26_consolidation_FIXATIONS"
    old=a.load(p/"00_A26_SOCLE_6VIS_HP_CORRIGE.step")
    cage=a.load(p/"complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step")
    extra=cage.cut(old)
    base=ba.cut(extra)
    r["BME"]["legacy_cage_removed_mm3"]=round(volume(ba.val())-volume(base.val()),4)
    if not valid(base):raise ValueError("base after legacy cage removal invalid")
    # Low-profile module: 6 mm is an engineering target requiring side
    # soldered wires or equivalent connector; full 19mm cannot be hidden
    # in the 10mm foot envelope in any axis-aligned orientation.
    obs={"coque":sh,"caisson":ca,"HP":hp,"PR1":prs[0],"PR2":prs[1],"joint":joint}
    # include all screw axes as keep-outs, with tool diameters below base
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]+[(x,a.a1.HP_Y+y) for x in (-27.5,27.5) for y in (-27.5,27.5)]+[(41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965)]
    guards=[Z(3.5,10,x,y,-10) for x,y in axes]
    # Avoid down-firing membrane, air path and feet, keep enclosure well
    # recessed from perimeter. Opaque sidewalls + bottom perforations.
    trials=sorted(itertools.product((0.,-8.,8.,-16.,16.,-24.,24.),(-48.,-45.,-51.,-42.,-54.,-39.),(0,90)),key=lambda t:(abs(t[0])+abs(t[1]+48)*.7))
    for bx,by,ang in trials:
        def local(w):return w.rotate((0,0,0),(0,0,1),ang).translate((bx,by,0))
        sx,sy=(24,18) if ang==0 else (18,24)
        if not v.PROFILE.buffer(-7).contains(a.a1.box(bx-sx/2,by-sy/2,bx+sx/2,by+sy/2)):continue
        # Avoid base fastener heads and speaker opening with holder envelope.
        guard=local(B(0,0,-4.,24,18,8.))
        if not clear(guard,obs) or any(hit(guard,g)>.001 for g in guards) or hit(guard,base)>.001:continue
        module=local(B(0,0,-3.3,13.5,10.5,6))
        # Module top -0.3mm. Hole measured 2.5
        # from two adjacent edges; no assumption about electronic side
        # beyond the low profile envelope. Board can be flipped if needed.
        px,py=-4.25,-2.75
        # Full footprint is a conservative proxy; subtract only measured hole.
        pcb_hole=local(Z(1.5,8,px,py,-8))
        module=module.cut(pcb_hole)
        # 1.4mm side walls, from -6.8 to +0.35; 0.35 overlap with base.
        ring=local(B(0,0,-3.225,24,18,7.15).cut(B(0,0,-3.3,21.2,15.2,8)))
        post=local(Z(2.5,.7,px,py,-.3))
        # Two cover bosses outside the measured PCB area.
        bosses=[local(Z(2.3,7.15,x,0,-6.8)) for x in (-9.5,9.5)]
        holder=ring.union(post)
        for q in bosses:holder=holder.union(q)
        if not clear(holder,obs):continue
        if hit(holder,module)>.001:continue
        # Screw access and pilot: closed above, no piercing of acoustic box.
        holder=holder.cut(local(Z(1.25,3,px,py,-.3)))
        for x in (-9.5,9.5):holder=holder.cut(local(Z(.85,5,x,0,-6.81)))
        # Cable exits through a 3mm bore to electronics compartment only.
        # Test four corners: must not enter the caisson, gasket or any screw.
        selected_wire=None
        for wx,wy in ((0,6.1),(0,-6.1),(6.9,5.8),(-6.9,5.8)):
            wire=local(Z(1.5,8,wx,wy,-2.5))
            if bbox(wire)[4]<-44.5 and clear(wire,obs) and all(hit(wire,g)<.001 for g in guards) and hit(wire,module)<.001:
                selected_wire=(wx,wy,wire);break
        if selected_wire is None:continue
        wx,wy,wire=selected_wire
        newbase=base.union(holder).cut(wire).cut(local(Z(1.25,3,px,py,-.3)))
        # Cover with downward vents: side opaque; plate bottom Z=-8.0.
        cover=B(0,0,-7.4,24,18,1.2)
        for x in (-9.5,9.5):
            cover=cover.cut(Z(1.15,2,x,0,-8.2))
            # Flush M2 countersunk head proxy: 4.2 mm diameter on lower face.
            cs=cq.Workplane("XY").newObject([cq.Solid.makeCone(2.1,1.15,.95,cq.Vector(x,0,-8.0),cq.Vector(0,0,1))])
            cover=cover.cut(cs)
        for yy in (-4.2,0,4.2):
            cover=cover.cut(B(0,yy,-7.4,9.5,1.6,2))
        cover=local(cover)
        row={"center":[bx,by],"rotation":ang,"wire_local":[wx,wy],
          "base_valid":valid(newbase),"cover_valid":valid(cover),
          "base_bbox":bbox(newbase),"cover_bbox":bbox(cover),
          "floor_clearance_mm":round(bbox(cover)[2]+10,4),
          "interference_base":chk(newbase,obs),
          "interference_cover":chk(cover,dict(obs,base=newbase,module=module)),
          "module_vs_base":round(hit(module,newbase),6),
          "joint_coverage":round(hit(joint.translate((0,0,-.5)),newbase)/volume(joint.val()),6)}
        row["ok"]=row["base_valid"] and row["cover_valid"] and row["floor_clearance_mm"]>=1.99 and bbox(newbase)==bbox(ba) and max(row["interference_base"].values())<.001 and max(row["interference_cover"].values())<.001 and row["module_vs_base"]<.001 and row["joint_coverage"]>.999
        # joint touches caisson nominally; base/joint intersection is not
        # permitted here (contact plane only), coverage tested under it.
        r["BME"]["trials"].append(row);save(r)
        if row["ok"]:
            row["base_export"]=export(newbase,"A40_SOCLE_BME_CACHE_ESSAI")
            row["cover_export"]=export(cover,"A40_CACHE_BME_VENTILE_ESSAI")
            if row["base_export"] and row["cover_export"]:
                r["BME"]["selection"]=row
                vis=cq.Compound.makeCompound([w.val() for w in (newbase,cover,module)])
                cq.exporters.export(vis,str(OUT/"A40_BME_ASSEMBLAGE_GABARIT.stl"))
                break
    r["BME"]["limits"]=["6mm cable target not verified on real module","cover opaque sides, bottom ventilation; no optical/thermal test","2mm nominal table clearance below cover; flush countersunk screw proxy, actual screw and airflow to check","if no front candidate retain A32, do not move rearward without review"]
    save(r)
    print("A40 BME",r["BME"]["selection"],flush=True)
    (OUT/"README.md").write_text("# A40 — BME sous socle côté avant\n\nÉtude indépendante de la géométrie A32/A34. Gabarit 6 mm conditionnel (fils directs/connexion coudée), cache opaque ventilé dessous, garde table 2 mm. Les anciennes ouïes restent jusqu’à validation. Voir AUDIT_A40.json. Non libéré pour impression.\n",encoding="utf-8")
if __name__=="__main__":main()
