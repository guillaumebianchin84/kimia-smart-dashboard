"""A39 independent corrective study. A32/A34 untouched.
BME underside: opaque recessed holder with downward-facing vented removable
cover, no change of external perimeter or foot height. Low-profile wiring
is a conditional alternative, not the existing 19 mm straight plug.
XVF: drawing-based geometry estimates; no automatic removal of shell.
"""
import json, math, itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a39_bme_cache_xvf"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(r,h,x,y,z):return a.zc(r,h,x,y,z)
def save(r): (OUT/"AUDIT_A39.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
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
    r={"revision":"A39","liberation_impression":False,
       "user_constraint":"BME entirely concealed; no protrusion beyond perimeter or feet; preserve exterior",
       "BME":{"trials":[],"selection":None},"XVF":{"cases":[]}}
    # First try concealed low-profile side placement behind existing vents.
    # This is an envelope study; support and airflow are not yet proven.
    side=[]; tested=0
    sobs={"coque":sh,"caisson":ca,"socle":ba,"support":ret,"HP":hp,"PR1":prs[0],"PR2":prs[1],"ESP":esp}
    for dims in sorted(set(itertools.permutations((13.5,10.5,6.)))):
        for bx,by,bz in itertools.product((-54.,-51.,-48.,-45.,-42.),(-6.,2.,10.),(26.,32.,38.,44.)):
            if not v.PROFILE.buffer(-1).contains(a.a1.box(bx-dims[0]/2,by-dims[1]/2,bx+dims[0]/2,by+dims[1]/2)):continue
            w=B(bx,by,bz,*dims);tested+=1
            if clear(w,sobs):side.append({"center":[bx,by,bz],"dims":list(dims),"distance_vent_proxy":abs(bx+54)+abs(by-2)+min(abs(bz-z) for z in (26,32,38))})
    side.sort(key=lambda q:q["distance_vent_proxy"])
    r["BME"]["side_low_profile"]={"tested":tested,"candidates":side,"holder_not_validated":True};save(r)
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
    trials=sorted(itertools.product((-46.,-40.,-34.,-28.,0.,28.,34.,40.,46.),(-45.,-35.,-25.,-15.,25.,35.,45.,51.),(0,90)),key=lambda t:(abs(abs(t[0])-42)+abs(t[1]-35)*.7))
    for bx,by,ang in trials:
        def local(w):return w.rotate((0,0,0),(0,0,1),ang).translate((bx,by,0))
        sx,sy=(24,18) if ang==0 else (18,24)
        if not v.PROFILE.buffer(-7).contains(a.a1.box(bx-sx/2,by-sy/2,bx+sx/2,by+sy/2)):continue
        # Avoid base fastener heads and speaker opening with holder envelope.
        guard=local(B(0,0,-4.4,24,18,8.8))
        if not clear(guard,obs) or any(hit(guard,g)>.001 for g in guards) or hit(guard,base)>.001:continue
        module=local(B(0,0,-4.15,13.5,10.5,6))
        # Module PCB plane nominal -1.15 to -2.65. Hole measured 2.5
        # from two adjacent edges; no assumption about electronic side
        # beyond the low profile envelope. Board can be flipped if needed.
        px,py=-4.25,-2.75
        # Full footprint is a conservative proxy; subtract only measured hole.
        pcb_hole=local(Z(1.5,8,px,py,-8))
        module=module.cut(pcb_hole)
        # 1.4mm side walls, from -7.9 to +0.35; 0.35 overlap with base.
        ring=local(B(0,0,-3.775,24,18,8.25).cut(B(0,0,-4,21.2,15.2,9)))
        post=local(Z(2.5,1.5,px,py,-1.15))
        # Two cover bosses outside the measured PCB area.
        bosses=[local(Z(2.45,8.25,x,0,-7.9)) for x in (-9.1,9.1)]
        holder=ring.union(post)
        for q in bosses:holder=holder.union(q)
        if not clear(holder,obs):continue
        if hit(holder,module)>.001:continue
        # Screw access and pilot: closed above, no piercing of acoustic box.
        holder=holder.cut(local(Z(1.25,3,px,py,-1.15)))
        for x in (-9.1,9.1):holder=holder.cut(local(Z(.85,5,x,0,-7.91)))
        # Cable exits through a 3mm bore to electronics compartment only.
        # Test four corners: must not enter the caisson, gasket or any screw.
        selected_wire=None
        for wx,wy in ((0,6.1),(0,-6.1),(6.9,5.8),(-6.9,5.8)):
            wire=local(Z(1.5,8,wx,wy,-2.5))
            if clear(wire,obs) and all(hit(wire,g)<.001 for g in guards) and hit(wire,module)<.001:
                selected_wire=(wx,wy,wire);break
        if selected_wire is None:continue
        wx,wy,wire=selected_wire
        newbase=base.union(holder).cut(wire).cut(local(Z(1.25,3,px,py,-1.15)))
        # Cover with downward vents: side opaque; plate bottom Z=-9.2.
        cover=B(0,0,-8.55,24,18,1.3)
        for x in (-9.1,9.1):
            cover=cover.cut(Z(1.15,2,x,0,-9.5))
            # Flush M2 countersunk head proxy: 4.2 mm diameter on lower face.
            cs=cq.Workplane("XY").newObject([cq.Solid.makeCone(2.1,1.15,.95,cq.Vector(x,0,-9.2),cq.Vector(0,0,1))])
            cover=cover.cut(cs)
        for yy in (-4.2,0,4.2):
            cover=cover.cut(B(0,yy,-8.55,9.5,1.6,2))
        cover=local(cover)
        row={"center":[bx,by],"rotation":ang,"wire_local":[wx,wy],
          "base_valid":valid(newbase),"cover_valid":valid(cover),
          "base_bbox":bbox(newbase),"cover_bbox":bbox(cover),
          "floor_clearance_mm":round(bbox(cover)[2]+10,4),
          "interference_base":chk(newbase,obs),
          "interference_cover":chk(cover,dict(obs,base=newbase,module=module)),
          "module_vs_base":round(hit(module,newbase),6),
          "joint_coverage":round(hit(joint.translate((0,0,-.5)),newbase)/volume(joint.val()),6)}
        row["ok"]=row["base_valid"] and row["cover_valid"] and row["floor_clearance_mm"]>=.79 and bbox(newbase)==bbox(ba) and max(row["interference_base"].values())<.001 and max(row["interference_cover"].values())<.001 and row["module_vs_base"]<.001 and row["joint_coverage"]>.999
        # joint touches caisson nominally; base/joint intersection is not
        # permitted here (contact plane only), coverage tested under it.
        r["BME"]["trials"].append(row);save(r)
        if row["ok"]:
            row["base_export"]=export(newbase,"A39_SOCLE_BME_CACHE_ESSAI")
            row["cover_export"]=export(cover,"A39_CACHE_BME_VENTILE_ESSAI")
            if row["base_export"] and row["cover_export"]:
                r["BME"]["selection"]=row
                vis=cq.Compound.makeCompound([w.val() for w in (newbase,cover,module)])
                cq.exporters.export(vis,str(OUT/"A39_BME_ASSEMBLAGE_GABARIT.stl"))
                break
    r["BME"]["limits"]=["6mm cable target not verified on real module","cover opaque sides, bottom ventilation; no optical/thermal test","0.8mm nominal table clearance below cover; flush countersunk screw proxy, actual screw and airflow to check","if no candidate retain A32 and investigate side vents; never expose sensor outside"]
    save(r)
    print("A39 BME",r["BME"]["selection"],flush=True)
    # XVF layout from manufacturer drawing (USB at local -Y, jack tilted
    # toward +X in this view, buttons at local +/-X, XIAO opposite USB).
    # Opposite view is mirrored: test both. Heights of drawing: PCB 1.2,
    # USB 4.51, jack 6.20, switch 4.80, XIAO 5.66. Measured PCB 1.1
    # and projection 4/2mm retained. Widths estimated from drawing;
    # depth below PCB uses conservative drawing total minus PCB.
    zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    def radbox(theta,width,length,outer,height,angle):
        # local outward along -Y at theta=0, center r = outer-length/2.
        w=B(0,-(outer-length/2),zpcb-height/2,width,length,height)
        w=w.rotate((0,0,0),(0,0,1),theta+angle).translate((0,cy,0))
        return w
    xobs={"coque":sh,"caisson":ca,"support":ret,"ESP":esp,"PR1":prs[0],"PR2":prs[1]}
    for angle,mirror in itertools.product((90,270),(-1,1)):
        modules={"USB_C":radbox(0,10,8,54.25,4.51-1.1,angle),
          "jack":radbox(mirror*math.degrees(math.asin(17/50.25)),9.5,13,54.25,6.20-1.1,angle),
          "bouton_1":radbox(90,5,4,52.25,4.80-1.1,angle),
          "bouton_2":radbox(-90,5,4,52.25,4.80-1.1,angle),
          "XIAO":radbox(180,18.5,23,50.25,5.66-1.1,angle)}
        row={"angle":angle,"mirror":mirror,"static":{n:chk(w,xobs) for n,w in modules.items()},
             "bounds":{n:bbox(w) for n,w in modules.items()},
             "routes":{n:a.path(w,{"coque":sh},[(0,0,-d) for d in (0,.5,1,2,4,8,12,16,24,40,60,80,100,108)]) for n,w in modules.items()}}
        r["XVF"]["cases"].append(row);save(r)
    r["XVF"]["limits"]=["drawing https://files.seeedstudio.com/wiki/respeaker_xvf3800_usb/respeaker_xvf3800_2d_mechanical_drawing.pdf","edge widths estimated from scale; connector mating plug and cable still separate; no geometry changed from these proxies","270 degree would require three mounting posts reworked; not automatically approved"]
    save(r)
    print("A39 XVF",[{k:c[k] for k in ("angle","mirror","static")} for c in r["XVF"]["cases"]],flush=True)
if __name__=="__main__":main()
