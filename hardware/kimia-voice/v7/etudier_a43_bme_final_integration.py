"""A43: front BME enclosure on actual A42/A32 exports.
No older STEP overwritten. A 6mm low profile BME is conditional on
side wiring; exact connector, screws and thermal behaviour not certified.
Keep the original external shape and feet, and old vents until a
BME candidate is geometrically successful. Report rejects at every stage.
"""
import json,math,itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a43_integration"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(*x):return a.zc(*x)
def save(r): (OUT/"AUDIT_A43.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def overlap(w,q):
    b=w.val().BoundingBox();c=q.val().BoundingBox()
    return all(getattr(b,k+"max")>getattr(c,k+"min") and getattr(c,k+"max")>getattr(b,k+"min") for k in "xyz")
def hits(w,obs):return {n:round(hit(w,q),6) if overlap(w,q) else 0. for n,q in obs.items()}
def clean(d):return max(d.values(),default=0)<.001
def export(w,name):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    a.load(p)
    cq.exporters.export(w,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
    return True
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a42_toit_xvf/A42_COQUE_XVF_m1_1_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=Z(50.25,1.1,0,cy,zpcb)
    p=a.HERE/"preview_a26_consolidation_FIXATIONS"
    old=a.load(p/"00_A26_SOCLE_6VIS_HP_CORRIGE.step")
    cage=a.load(p/"complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step")
    base=ba.cut(cage.cut(old));assert valid(base)
    obs=dict(coque=sh,caisson=ca,support=ret,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,joint=joint)
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]+[(x,a.a1.HP_Y+y) for x in (-27.5,27.5) for y in (-27.5,27.5)]+[(41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965)]
    guards={"outil"+str(i):Z(3.5,10,x,y,-10) for i,(x,y) in enumerate(axes)}
    r={"revision":"A43","liberation_impression":False,"BME":{"trials":[],"selection":None},"assembly":{}}
    selected=None
    # Prefer central front. The previous box could fail on cable bore
    # crossing the 6mm solid module proxy. Reserve wire lane alongside it.
    for sx,sy in ((24.,18.),(23.,17.),(22.,17.)):
      for bx,by,ang in itertools.product((0.,-8.,8.,-16.,16.),(-50.,-48.,-52.,-46.),(0,90)):
        def L(w):return w.rotate((0,0,0),(0,0,1),ang).translate((bx,by,0))
        dx,dy=(sx,sy) if ang==0 else (sy,sx)
        rect=a.a1.box(bx-dx/2,by-dy/2,bx+dx/2,by+dy/2)
        row={"center":[bx,by],"rotation":ang,"size":[sx,sy],"reject":None}
        r["BME"]["trials"].append(row)
        if not v.PROFILE.buffer(-5).contains(rect):
            row["reject"]="profile";continue
        row["setback_mm"]=round(rect.distance(v.PROFILE.boundary),4)
        guard=L(B(0,0,-4.025,sx,sy,7.95))
        row["guard_hits"]=hits(guard,dict(obs,base=base,**guards))
        if not clean(row["guard_hits"]):row["reject"]="envelope";continue
        module=L(B(0,0,-3.4,13.5,10.5,6.))
        # Module screw at measured hole, centered 2.5mm from adjacent edges.
        px,py=-4.25,-2.75
        module=module.cut(L(Z(1.5,8,px,py,-8)))
        # Cover screw bosses stay outside module. Side walls fuse into base.
        postx=sx/2-2.55
        ring=L(B(0,0,-3.225,sx,sy,7.15).cut(B(0,0,-3.3,sx-2.6,sy-2.6,8.)))
        post=L(Z(2.2,.7,px,py,-.4))
        bosses=[L(Z(2.15,7.15,x,0,-6.8)) for x in (-postx,postx)]
        holder=ring.union(post)
        for q in bosses:holder=holder.union(q)
        row["holder_hits"]=hits(holder,dict(obs,module=module,**guards))
        if not clean(row["holder_hits"]):row["reject"]="holder";continue
        # Hole may be at front/rear of module, not across the sensor box.
        # 2.4mm minimum through-hole; check independent clearance to all
        # parts at the internal exit. Existing actual front cavity is used.
        wire=None
        row["wire_trials"]=[]
        for wx,wy in ((0,-(sy/2-2.525)),(0,sy/2-2.525),(-6.,-(sy/2-2.525)),(6.,-(sy/2-2.525)),(-8.6,4.8),(8.6,4.8)):
          for rad in (1.2,1.35):
            q=L(Z(rad,9,wx,wy,-2.5))
            h=hits(q,dict(obs,module=module,**guards))
            # Stay off side wall and screw bosses, including wiring lane.
            h.update({"holder":round(hit(q,holder),6)})
            row["wire_trials"].append({"local":[wx,wy],"radius":rad,"hits":h})
            if clean(h):
                wire=q;row["wire_local"]=[wx,wy];row["wire_diameter"]=2*rad;break
          if wire is not None:break
        if wire is None:row["reject"]="wire";continue
        newbase=base.union(holder)
        newbase=newbase.cut(L(Z(1.25,3,px,py,-.401)))
        for x in (-postx,postx):
            newbase=newbase.cut(L(Z(.85,5,x,0,-6.81)))
        newbase=newbase.cut(wire)
        # Opaque cover vents off the footprint, with nominal 2 mm floor gap.
        cover=B(0,0,-7.4,sx,sy,1.2)
        for x in (-postx,postx):
            cover=cover.cut(Z(1.15,2,x,0,-8.2))
            cs=cq.Workplane("XY").newObject([cq.Solid.makeCone(2.1,1.15,.95,cq.Vector(x,0,-8),cq.Vector(0,0,1))])
            cover=cover.cut(cs)
        for yy in (-sy/2+2.,sy/2-2.):
            cover=cover.cut(B(0,yy,-7.4,9.,1.2,2.))
        cover=L(cover)
        row.update({"base_valid":valid(newbase),"cover_valid":valid(cover),
            "bbox_preserved":bbox(newbase)==bbox(ba),
            "floor_clearance_mm":round(bbox(cover)[2]+10,4),
            "base_hits":hits(newbase,obs),
            "cover_hits":hits(cover,dict(obs,base=newbase,module=module,**guards)),
            "module_hits":hits(module,dict(obs,base=newbase)),
            "joint_coverage":round(hit(joint.translate((0,0,-.5)),newbase)/volume(joint.val()),6)})
        ok=row["base_valid"] and row["cover_valid"] and row["bbox_preserved"] and row["floor_clearance_mm"]>=1.99 and clean(row["base_hits"]) and clean(row["cover_hits"]) and clean(row["module_hits"]) and row["joint_coverage"]>.999
        if not ok:row["reject"]="assembly";save(r);continue
        # Service: PCB removable downwards with cover off, using the
        # same body envelope. Cover removable independently.
        row["module_removal"]=a.path(module,{"base":newbase,"HP":hp},[(0,0,-i) for i in (0,.25,.5,1,2,4,6,8,10,14)])
        row["cover_removal"]=a.path(cover,{"base":newbase,"HP":hp},[(0,0,-i) for i in (0,.25,.5,1,2,4,8,12)])
        if not row["module_removal"]["ok"] or not row["cover_removal"]["ok"]:row["reject"]="service";continue
        row["base_export"]=export(newbase,"A43_SOCLE_BME_AVANT_ESSAI")
        row["cover_export"]=export(cover,"A43_CACHE_BME_AVANT_ESSAI")
        if not (row["base_export"] and row["cover_export"]):row["reject"]="export";continue
        selected=(newbase,cover,module);r["BME"]["selection"]=row;save(r);break
      if selected:break
    print("A43 BME selection",r["BME"]["selection"],flush=True)
    save(r)
    if selected:
        base,cover,module=selected
        # Remove original lateral BME openings only after success, by
        # restoring original wall in the exact inherited vent boxes.
        wall=v.shell(v.BODY_Z,v.BODY_TOP-v.BODY_Z)
        fill=[]
        for z in (26,32,38):fill.append(B(-64,2,z,15.02,15.02,1.62))
        for z in (26,38):fill.append(B(-54.2,2,z,6.02,7.62,1.20))
        restore=wall.intersect(a.union(fill))
        shell2=sh.union(restore)
        vent={"valid":valid(shell2),"bbox_preserved":bbox(shell2)==bbox(sh),
          "added_mm3":round(volume(shell2.val())-volume(sh.val()),6),
          "hits":hits(shell2,dict(caisson=ca,socle=base,support=ret,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv))}
        vent["candidate"]=vent["valid"] and vent["bbox_preserved"] and clean(vent["hits"])
        if vent["candidate"]:vent["export"]=export(shell2,"A43_COQUE_OUIES_BME_FERMEES_ESSAI")
        if vent.get("export"):sh=shell2
        r["vent_closure"]=vent;save(r)
    else:
        # Keep original A32 base if no BME candidate. Never show a
        # rejected module as a validated installation.
        base=ba;cover=None;module=None
    # Full static matrix from actual candidate parts and existing proxies.
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    parts=dict(coque=sh,support_ecran=ret,caisson=ca,socle=base)
    models=dict(parts,HP=hp,PR_gauche=prs[0],PR_droit=prs[1],ESP=esp,XVF=xv,ecran=screen)
    if selected:models.update(BME=module,cache_BME=cover)
    r["assembly"]["static"]={n+"/"+m:round(hit(w,q),6) if overlap(w,q) else 0. for (n,w),(m,q) in itertools.combinations(models.items(),2)}
    r["assembly"]["interferences"]={k:x for k,x in r["assembly"]["static"].items() if x>=.001}
    # Recheck equipped chamber and base paths on corrected geometry.
    xobs=dict(coque=sh,support=ret,ecran=screen,ESP=esp,XVF=xv)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    xobs.update(prise1=plugs[0],prise2=plugs[1])
    r["assembly"]["routes"]={}
    for n,w in (("caisson",ca),("PR_gauche",prs[0]),("PR_droit",prs[1])):
        r["assembly"]["routes"][n]=a.path(w,xobs,[(0,0,-i) for i in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
    for n,w in [("socle",base),("HP",hp)]+([("BME",module),("cache_BME",cover)] if selected else []):
        r["assembly"]["routes"][n]=a.path(w,dict(xobs,caisson=ca,PR_gauche=prs[0],PR_droit=prs[1]),[(0,0,-i) for i in (0,.25,.5,1,2,4,6,8,12,16,24,40,52)])
    # Existing A42 XVF proxy modules again in combined model; mirror
    # alternatives are checked individually, not assembled simultaneously.
    def radbox(theta,width,length,outer,height):
        return B(0,-(outer-length/2),zpcb-height/2,width,length,height).rotate((0,0,0),(0,0,1),theta+90).translate((0,cy,0))
    r["assembly"]["XVF"]=[]
    for mirror in (-1,1):
        xm={"USB":radbox(0,10,8,54.25,3.41),"jack":radbox(mirror*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1),"bouton1":radbox(90,5,4,52.25,3.7),"bouton2":radbox(-90,5,4,52.25,3.7),"XIAO":radbox(180,18.5,23,50.25,4.56)}
        rr={"mirror":mirror,"static":{n:hits(w,{k:q for k,q in models.items() if k!="XVF"}) for n,w in xm.items()},
            "caisson_equipped_path":{n:a.path(w,xm,[(0,0,-i) for i in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)]) for n,w in (("caisson",ca),("PR_gauche",prs[0]),("PR_droit",prs[1]))},
            "insertion":{n:a.path(w,{"coque":sh},[(0,0,-i) for i in (0,.25,.5,1,2,4,8,12,24,40,60,80,100,108)]) for n,w in xm.items()}}
        r["assembly"]["XVF"].append(rr)
        if mirror==1:display_xm=xm
    r["assembly"]["geom_candidate"]=bool(selected) and not r["assembly"]["interferences"] and all(q["ok"] for q in r["assembly"]["routes"].values()) and all(all(clean(h) for h in m["static"].values()) and all(q["ok"] for q in m["insertion"].values()) and all(q["ok"] for q in m["caisson_equipped_path"].values()) for m in r["assembly"]["XVF"])
    save(r)
    # Actual four/five printed candidates and proxy components. No plexi.
    offsets={"coque":(0,0,155),"support_ecran":(0,-95,0),"caisson":(0,0,0),"socle":(0,0,-55),"HP":(0,0,-120),"PR_gauche":(-78,0,0),"PR_droit":(78,0,0),"ESP":(0,85,0),"XVF":(0,0,115),"ecran":(0,-145,0),"BME":(0,0,-80),"cache_BME":(0,0,-95)}
    vis=[w.translate(offsets[n]).val() for n,w in models.items()]
    vis.extend(w.translate(offsets["XVF"]).val() for w in display_xm.values())
    cq.exporters.export(cq.Compound.makeCompound(vis),str(OUT/"A43_VUE_ECLATEE_CANDIDATS.stl"),tolerance=.15,angularTolerance=.15)
    cq.exporters.export(cq.Compound.makeCompound([w.val() for w in models.values()]+[w.val() for w in display_xm.values()]),str(OUT/"A43_ASSEMBLAGE_CANDIDATS.stl"),tolerance=.15,angularTolerance=.15)
    r["limits"]=["BME 6mm requires compact cable modification; heat/ventilation untested","actual cable paths and screws not fully modelled; power inlet deferred","XVF edge shapes remain proxies; assembly paths sampled","no slicer or physical validation; no print release","if BME fails, visualization uses old A32 base and no BME proxy"]
    save(r)
    (OUT/"README.md").write_text("# A43 — assemblage candidats\n\n[Vue éclatée](A43_VUE_ECLATEE_CANDIDATS.stl) · [Vue montée](A43_ASSEMBLAGE_CANDIDATS.stl) · [Audit](AUDIT_A43.json).\n\nSTL de visualisation, non imprimables en bloc. BME représenté seulement si candidat obtenu. Aucun plexiglas séparé. Voir limites du JSON.\n",encoding="utf-8")
    print("A43 assembly",r["assembly"]["geom_candidate"],r["assembly"]["interferences"],flush=True)
if __name__=="__main__":main()
