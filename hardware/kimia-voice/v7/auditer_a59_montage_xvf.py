"""A59: targeted visible screen rim + rounded PCB relief, independent global audit.
Use actual exported A57 chamber. Preserve A49 Y reinforcement and A47 base.
Never mark physical fit, acoustic seal or FDM release as proven.
"""
import json, math, itertools, struct
from pathlib import Path
import cadquery as cq
from shapely.geometry import Polygon
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a59_montage_xvf"
OUT.mkdir(exist_ok=True)
v=a.v6
def V(w):return volume(w.val())
def save(r): (OUT/"AUDIT_A59.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def clear(h):return max(h.values(),default=0)<.001
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    r={"revision":"A59","source":"A57 + A49 + A47","liberation_impression":False,"selection":None,"checks":{},"paths":{}}
    def stop(reason):
        r["reject"]=reason;save(r);print("A59 rejected",reason,flush=True)
    rep=a.HERE/"audit_a57_consolidation_volume/AUDIT_A57.json"
    if not rep.exists():return stop("A57_report_unavailable")
    prev=json.loads(rep.read_text())
    if not prev.get("selection"):return stop("A57_no_selected_candidate")
    ca=a.load(a.HERE/"audit_a57_consolidation_volume/A57_CAISSON_CONSOLIDE_ESSAI.step")
    ref=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    B=a.B;hp=a.hp_model();pr=[a.pr_model(s,True) for s in (-1,1)]
    prs=[p[0] for p in pr]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    bme=B(0,-52,4,13.5,10.5,19).cut(a.zc(1.5,19.2,-4.25,-54.75,-5.6))
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    # Original V6 front recess radius 30, depth 1.35; A33 relief was
    # a rectangle clipped by radius 27.7. Replace its sharp transitions
    # by a smooth polar blend behind the glass, not a full circular cut
    # that would destroy the annular glass seat.
    points=[]
    for i in range(360):
        theta=2*math.pi*i/360
        bottom=abs(math.atan2(math.sin(theta+math.pi/2),math.cos(theta+math.pi/2)))*180/math.pi
        t=max(0.,min(1.,(bottom-34.)/15.))
        smooth=(1+math.cos(math.pi*t))/2
        radius=25.7+2.*smooth
        points.append((radius*math.cos(theta),z+radius*math.sin(theta)))
    poly=Polygon(points)
    blend=a.a1.solid(poly,-(y+4.86),4.86-1.65).rotate((0,0,0),(1,0,0),90)
    # After rotation, positive extrusion maps to decreasing Y.
    # Retain exact 60mm mouth, do not cut behind the original recess.
    candidate=sh.cut(cyl(30.,1.55,-.2)).cut(blend)
    witness=cyl(27.5,.1,1.65).cut(cyl(25.5,.1,1.65))
    def radial(q,offset):
        solid=q.val()
        vals=[]
        for i in range(36):
            ang=2*math.pi*i/36
            def inside(rad):return solid.isInside(cq.Vector(rad*math.cos(ang),y+offset,z+rad*math.sin(ang)),1e-6)
            if inside(0) or not inside(33.):vals.append(None);continue
            lo,hi=0.,33.
            for k in range(13):
                mid=(lo+hi)/2
                if inside(mid):hi=mid
                else:lo=mid
            vals.append(round((lo+hi)/2,4))
        return vals
    before=radial(sh,.3);after=radial(candidate,.3)
    rear_before=radial(sh,1.75);rear_after=radial(candidate,1.75)
    r["face"]={"mouth_radius_before":before,"mouth_radius_after":after,"rear_radius_before":rear_before,"rear_radius_after":rear_after,"seat_before":round(hit(witness,sh)/V(witness),5),"seat_after":round(hit(witness,candidate)/V(witness),5),"removed_mm3":round(V(sh)-V(candidate),5),"rear_shape":"smooth variable radius for PCB clearance; not a single circle","bbox_preserved":bbox(sh)==bbox(candidate)}
    save(r)
    if not valid(candidate) or not r["face"]["bbox_preserved"] or r["face"]["seat_after"]<.5:return stop("screen_seat_or_shape")
    if any(x is None or abs(x-30.)>.15 for x in after):return stop("visible_mouth_not_round")
    if r["face"]["removed_mm3"]<.01:return stop("no_actual_face_correction")
    sh=candidate
    parts=dict(coque=sh,caisson=ca,socle=ba)
    components=dict(HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,ecran=screen,BME=bme)
    objs=dict(parts,**components)
    r["pieces"]={n:{"valid":valid(w),"bbox":bbox(w)} for n,w in parts.items()}
    r["static"]={n+"/"+m:measure(w,q) for (n,w),(m,q) in itertools.combinations(objs.items(),2)}
    r["static_hits"]={n:x for n,x in r["static"].items() if x["intersection_mm3"]>.001}
    r["plugs"]=[{n:measure(p,w) for n,w in objs.items() if n!="XVF"} for p in plugs]
    r["excursion_PR"]=[{n:measure(front,w) for n,w in parts.items() if n!="caisson"} for _,front in pr]
    r["joint"]={"caisson":round(hit(joint,ca)/V(joint),6),"socle":round(hit(joint.translate((0,0,-.5)),ba)/V(joint),6)}
    r["screen_tool"]=[round(hit(cyl(2.2,24,11.85,x,zz),sh),6) for x,zz in pts]
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]
    added=ca.cut(ref)
    r["shell_screw_new_hits"]=[round(hit(a.zc(5.5,35.,x,y0,-3.),added),6) for x,y0 in axes]
    save(r)
    if r["static_hits"] or any(x["intersection_mm3"]>.001 for d in r["plugs"]+r["excursion_PR"] for x in d.values()) or min(r["joint"].values())<.999 or max(r["screen_tool"]+r["shell_screw_new_hits"])>.001:return stop("global_static")
    def route(name,w,obs,offsets):
        r["paths"][name]=a.path(w,obs,offsets);save(r)
        print(name,r["paths"][name]["ok"],flush=True)
    def down(end=108):return [(0,0,-d) for d in sorted(set([0,.25,.5,1,2,4,6,8,12,16,24,32,40,52,60,80,100,end])) if d<=end]
    route("screen",screen,{"coque":sh},[(0,-i/4,0) for i in range(81)])
    # Search a real insertion path, without changing board final location.
    # Nominal vertical trajectory from A58 has small mid-height contacts.
    # At d<=8mm the PCB returns gradually to its final X/Y axes.
    # Reproduce the discrepancy on fresh STEP imports using identical
    # positions and record actual collision locations, not just volumes.
    # No shell is altered in this diagnostic.
    base_shells={"A42":"audit_a42_toit_xvf/A42_COQUE_XVF_m1_1_ESSAI.step","A49":"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step"}
    r["XVF_reference_comparison"]={}
    critical=(0,16,24,32,40,52)
    # Export/reimport the corrected candidate before comparing paths:
    # avoid transient Boolean history effects from the global matrix.
    temporary=OUT/"_candidate_diagnostic.step"
    cq.exporters.export(sh,str(temporary))
    fresh=a.load(temporary)
    temporary.unlink()
    for name,file in base_shells.items():
        w=a.load(a.HERE/file)
        r["XVF_reference_comparison"][name]=[]
        for d in critical:
            inter=xv.translate((0,0,-d)).val().intersect(w.val())
            r["XVF_reference_comparison"][name].append({"offset_z":-d,"mm3":round(volume(inter),6),"solids":[{"volume_mm3":round(t.Volume(),6),"bbox": [round(getattr(t.BoundingBox(),k),4) for k in ("xmin","ymin","zmin","xmax","ymax","zmax")]} for t in inter.Solids()]})
    r["XVF_reference_comparison"]["A59_fresh"]=[]
    for d in critical:
        inter=xv.translate((0,0,-d)).val().intersect(fresh.val())
        r["XVF_reference_comparison"]["A59_fresh"].append({"offset_z":-d,"mm3":round(volume(inter),6),"solids":[{"volume_mm3":round(t.Volume(),6),"bbox":[round(getattr(t.BoundingBox(),k),4) for k in ("xmin","ymin","zmin","xmax","ymax","zmax")]} for t in inter.Solids()]})
    sh=fresh
    save(r)
    r["XVF_route_search"]=[]
    def route_offsets(dx,dy):
        ds=sorted(set([0,.25,.5,1,2,3,4,5,6,7,8,10,12,16,20,24,28,32,36,40,44,48,52,60,70,80,90,100,108]))
        return [(dx*min(1.,d/8.),dy*min(1.,d/8.),-d) for d in ds]
    def radbox(theta,width,length,outer,height):
        return B(0,-(outer-length/2),zpcb-height/2,width,length,height).rotate((0,0,0),(0,0,1),theta+90).translate((0,cy,0))
    def mods(m):
        return [radbox(0,10,8,54.25,3.41),radbox(m*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1),radbox(90,5,4,52.25,3.7),radbox(-90,5,4,52.25,3.7),radbox(180,18.5,23,50.25,4.56)]
    # Use short precheck at the five collision heights before a full path.
    # Test the two mirrored board-envelope hypotheses independently.
    r["XVF_hypotheses"]={}
    for m in (-1,1):
        board=a.union([xv]+mods(m))
        for dx,dy in [(0,0),(0,.5),(0,-.5),(.5,0),(-.5,0),(0,1),(0,-1),(1,0),(-1,0),(0,1.5),(0,-1.5)]:
            pre=a.path(board,{"coque":sh},[(dx,dy,-d) for d in (16,24,32,40,52)])
            row={"mirror":m,"dx":dx,"dy":dy,"pre":pre}
            r["XVF_route_search"].append(row)
            if not pre["ok"]:continue
            # Must fit as a single rigid board + edge components.
            ds=route_offsets(dx,dy)
            full=a.path(board,{"coque":sh},ds)
            row["full"]=full;save(r)
            if full["ok"]:
                r["XVF_hypotheses"][str(m)]={"dx":dx,"dy":dy,"route":full}
                r["paths"]["XVF_"+str(m)]=full
                break
        if str(m) not in r["XVF_hypotheses"]:
            r["paths"]["XVF_"+str(m)]={"ok":False,"max":{"coque":"no tested path"}}
        save(r)
    route("ESP",esp,{"coque":sh,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]},[(0,-d,0) for d in range(13)]+[(0,-12,p[2]) for p in down(104)])
    for sign,p in zip((-1,1),prs):
        ds=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
        route("PR_nominal_"+str(sign),a.pr_model(sign,False)[0],{"caisson":ca},ds)
        route("PR_majoration_nouvelle_"+str(sign),p,{"nouvelle_matiere":added},ds)
    route("BME_top",bme,{"socle":ba,"HP":hp,"caisson":ca,"PR1":prs[0],"PR2":prs[1]},[(0,0,d) for d in (0,.25,.5,1,2,3,5,8,12,16,20,25,30,40)])
    # Chamber and PRs mounted onto the HP/BME-equipped base before shell.
    for n,w in (("caisson",ca),("PR1",prs[0]),("PR2",prs[1])):
        route(n+"_sur_socle",w,{"socle":ba,"HP":hp,"BME":bme},[(0,0,-p[2]) for p in down(52)])
    # Relative inverse: entire equipped lower assembly moves down from
    # final position while screen/ESP/XVF remain fixed with shell.
    fixed=dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1])
    for n,w in (("caisson",ca),("PR1",prs[0]),("PR2",prs[1]),("socle",ba),("HP",hp),("BME",bme)):
        route(n+"_coque_equipee",w,fixed,down())
    r["gain_net_proxy_ml"]=prev["selection"]["gain_net_proxy_ml"]
    r["volume_net_proxy_ml"]=round(413.9267+r["gain_net_proxy_ml"],5)
    r["limits"]=["XVF insertion paths use rigid A42 edge component envelopes, mirrored hypotheses independently, no physical cable validation","rear PCB opening not mathematically circular; rounded transition while visible mouth nominal 60mm","PR 54mm conservative absolute insertion overlap pre-existing; actual hardware measurement needed","no physical seal/FDM validation; wires and power connector not modeled","paths sampled; contact surfaces intentional"]
    if not all(p["ok"] for p in r["paths"].values()):return stop("global_paths")
    p=OUT/"A59_COQUE_ECRAN_ARRONDI.step"
    cq.exporters.export(sh,str(p));a.load(p)
    cq.exporters.export(sh,str(p.with_suffix(".stl")),tolerance=.08,angularTolerance=.12)
    out=OUT/"A59_VUE_ECLATEE_3_PIECES.stl"
    comp=cq.Compound.makeCompound([sh.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()])
    cq.exporters.export(comp,str(out),tolerance=.13,angularTolerance=.15)
    data=out.read_bytes()
    n=struct.unpack_from("<I",data,80)[0]
    assert len(data)==84+50*n and n>0
    r["selection"]={"export":True,"triangles":n,"three_parts":True,"shell_mouth_round":True,"rear_relief_smoothed":True}
    save(r);print("A59 complete",r["selection"],flush=True)
if __name__=="__main__":main()
