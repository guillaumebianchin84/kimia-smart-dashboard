"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box, Point, Polygon
from shapely.affinity import scale
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a75_correction_finale"
OUT.mkdir(exist_ok=True)
v=a.v6
def V(w):return volume(w.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a68_montage_global/A68_CAISSON_A67_REFERENCE_NON_LIBERE.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model();B=a.B;prs=[a.pr_model(s,True)[0] for s in (-1,1)]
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
    obs=dict(coque=sh,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1],ecran=screen,BME=bme)
    _,air,_=a.a19.chamber(0.,54.5,65.)
    _,mid=a.a19.pcesp(0.,54.5)
    high=a.a19.F_HIGH;low=a.a19.F_LOW
    z0=65.-32.-.65
    # In A19 the lower air and upper air are simply joined. Wherever the
    # lower air projects outside the upper outer perimeter, the recess
    # has no floor. Restore the missing horizontal wall from the actual
    # profile difference, including a continuous overlap with the rear
    # wall and sides. Extrude down so the ESP support plane stays at z0.
    hole=high.buffer(-a.a1.WALL).difference(mid)
    footprint=hole.buffer(2.0,resolution=16).intersection(high)
    # A second analogous transition exists at the lower screw step.
    lower_hole=high.buffer(-a.a1.WALL).difference(low)
    lower_patch=lower_hole.buffer(2.,resolution=16).intersection(high)
    r={"revision":"A70","reference":"A67 exact STEP from A68","liberation_impression":False,"transition_z_mm":z0,"missing_floor_xy_area_mm2":hole.area,"repair_profile_area_mm2":footprint.area,"lower_transition_missing_xy_mm2":lower_hole.area,"trials":[],"selection":None}
    def save(): (OUT/"AUDIT_A70.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    def ih(w,t):
        n=hit(w,t)
        if n>min(V(w),V(t))+.01 or n<-.001:raise ValueError("invalid intersection volume")
        return round(n,6)
    def hits(w,objs):return {k:ih(w,t) for k,t in objs.items()}
    def clean(h):return max(h.values(),default=0)<.001
    def solid(poly,z,h):
        return a.a1.solid(poly,z,h)
    domain=B(0,0,52,180,180,120)
    bot=B(0,0,4.9,170,170,2.)
    wire=v.axis_y_cylinder(2.5,24.,0,33.,a.a19.Z_TOP-12)
    rcaps=[a.xc(29.,2.,a.a1.PR_X-1 if s>0 else -a.a1.PR_X-1,a.a1.PR_Y,a.a1.PR_Z) for s in (-1,1)]
    caps=[bot,wire]+rcaps
    occupied=a.union([hp]+prs)
    def seal(w):
        d=domain.cut(w)
        for c in caps:d=d.cut(c)
        ss=sorted(d.val().Solids(),key=lambda x:x.Volume(),reverse=True)
        rows=[]
        for i,s in enumerate(ss):
            q=cq.Workplane("XY").newObject([s])
            overlap=ih(q,air)/1000.
            rows.append({"i":i,"vol_ml":round(V(q)/1000.,5),"nominal_overlap_ml":round(overlap,5),"bbox":bbox(q)})
            if i>0 and overlap>50:
                rows[-1]["net_ml"]=round((V(q)-ih(q,occupied))/1000.,5)
        mains=[x for x in rows[1:] if x["nominal_overlap_ml"]>50]
        total=sum(x["nominal_overlap_ml"] for x in rows)
        return {"bounded_main":bool(mains),"isolated_fraction":round(sum(x["nominal_overlap_ml"] for x in mains)/max(total,1e-9),6),"regions":rows}
    # Keep the actual A73 rod cleanup and all untouched hardware.
    src=a.load(a.HERE/"audit_a73_nettoyage_cible/A73_CAISSON_NON_LIBERE.step")
    from etudier_a29_montage import screw_profile
    guard=unary_union([screw_profile(x,y,4.8).buffer(.5) for x,y in a.a1.SCREWS[2:]])
    # Restore the original continuous A29 clearance, only in the A70
    # floor thickness. Do not cut into the pre-existing screw liner.
    cutzone=solid(guard.intersection(footprint.buffer(.1)),z0-3.25,3.35)
    original=ca.intersect(cutzone)
    rear=src.cut(cutzone)
    if V(original)>.0001:rear=rear.union(original)
    rear=rear.clean()
    r={"revision":"A75","source":"exact A73 STEP; restore A29 screw clearance; actual A67 profile seam","trials":[],"selection":None,"liberation_impression":False,"rear_valid":valid(rear),"rear_removed_mm3":round(V(src)-V(rear),5)}
    def save(): (OUT/"AUDIT_A75.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    save()
    assert valid(rear) and 0<V(src)-V(rear)<1000
    # Recreate the exact approved A67 9 mm forward profile so the
    # transition floor covers the real outline, not only the wall
    # fragments obtained from an open CAD section.
    projected=[]
    scope=B(0,-62.,51.5,140.,50.,85.)
    for w in (sh,screen,B(0,-52,4,13.5,10.5,19),ba):
        clipped=w.intersect(scope)
        for t in clipped.val().Solids():
            verts,tris=t.tessellate(.18)
            for ii in tris:
                poly=Polygon([(verts[i].x,verts[i].y) for i in ii])
                if poly.is_valid and poly.area>1e-7:projected.append(poly)
    keepout=unary_union(projected).buffer(1.5,resolution=16)
    keepout=keepout.union(scale(keepout,xfact=-1,yfact=1,origin=(0,0)))
    def smoothstep(t):
        t=max(0.,min(1.,t));return t*t*(3.-2.*t)
    xx=[-70.+i*.25 for i in range(561)]
    limit=Polygon([(x,-43.-9.*smoothstep((abs(x)-12.)/15.)) for x in xx]+[(70.,100.),(-70.,100.)])
    nominal=v.PROFILE.buffer(-6.).intersection(box(-a.a1.PR_X,-90.,a.a1.PR_X,90.))
    def profile(old):
        f=nominal.intersection(limit).intersection(box(-80.,-90.,80.,-31.)).difference(keepout)
        for x,y in a.a1.SCREWS[:2]:f=f.difference(Point(x,y).buffer(7.5,resolution=24))
        f=f.buffer(-2.5,resolution=16).buffer(2.5,resolution=16).intersection(f)
        return f.union(old.intersection(box(-90.,-34.,90.,90.))).simplify(.035,preserve_topology=True)
    low_new=profile(low);high_new=profile(high)
    assert low_new.geom_type=="Polygon" and high_new.geom_type=="Polygon"
    # Overlap the lower existing wall, extend ONLY across the forward
    # footprint change. Protect the useful bottom opening and joint.
    front_scope=box(-80.,-90.,80.,-30.5)
    seam=low_new.difference(low.buffer(-1.5)).intersection(front_scope)
    # Where the two profiles shrink, cap the part of the old lower air
    # exposed by that shrink too. Both directions of the discontinuity.
    seam=seam.union(low.buffer(-a.a1.WALL).difference(low_new).buffer(1.5).intersection(low).intersection(front_scope))
    seam=seam.buffer(0)
    # Second existing profile transition, same construction, no external
    # protrusions in the screw channels.
    step=high_new.buffer(-a.a1.WALL).difference(low_new).buffer(1.5).intersection(high_new).difference(guard)
    r["profiles"]={"front_seam_mm2":seam.area,"lower_transition_mm2":step.area}
    # Virtual functional ports and actual assembled parts. Seed-based
    # region test, not a threshold against the obsolete nominal air.
    interface=joint.union(joint.translate((0,0,-.15))).union(joint.translate((0,0,.15)))
    fullpr=[B(s*a.a1.PR_X,a.a1.PR_Y,a.a1.PR_Z,1.2,64.,64.) for s in (-1,1)]
    assembled=[ba,interface,hp,*prs,wire,*fullpr]
    def region_test(w,parts):
        d=domain.cut(w)
        for t in parts:d=d.cut(t)
        ss=sorted(d.val().Solids(),key=lambda z:z.Volume(),reverse=True)
        for i,z in enumerate(ss):
            if z.isInside(cq.Vector(0,0,50),1e-6):
                q=cq.Workplane("XY").newObject([z])
                return {"isolated":i>0,"region_index":i,"vol_ml":round(V(q)/1000,5),"bbox":bbox(q)}
        return {"isolated":False,"error":"seed missing"}
    def export(w,tag):
        cq.exporters.export(w,str(OUT/(tag+"_CAISSON.step")))
        for name,objs in ((tag+"_CAISSON",[w]),(tag+"_ECLATE",[sh.translate((0,0,130)),w,ba.translate((0,0,-45))]),(tag+"_EQUIPE",[ba,w,hp,*prs,esp,xv,bme,screen])):
            cq.exporters.export(cq.Compound.makeCompound([u.val() for u in objs]),str(OUT/(name+".stl")),tolerance=.1,angularTolerance=.15)
    # Same shape, only seam height / optional existing lower transition.
    # No exploratory exterior geometry or modifications of the shell.
    candidates=[("fond_esp_seul",False,0.,False),("raccord_avant",True,8.5,False),("raccord_avant_et_transition",True,8.5,True),("raccord_avant_recouvrement",True,7.8,True)]
    best=None
    for label,do_front,zlow,do_step in candidates:
        row={"label":label};r["trials"].append(row)
        try:
            q=rear
            if do_front and not seam.is_empty:
                q=q.union(solid(seam,zlow,12.2-zlow))
            if do_step and not step.is_empty:
                q=q.union(solid(step,19.5-.35,3.55))
            q=q.clean()
            row["valid"]=valid(q)
            if not row["valid"]:save();continue
            row["static"]=hits(q,obs)
            row["joint_coverage"]=round(ih(joint,q)/V(joint),6)
            row["HP_gap_mm"]=measure(q,hp)["jeu_mm"]
            row["ESP_gap_mm"]=measure(q,esp)["jeu_mm"]
            row["material_change_vs_A73_ml"]=round((V(q)-V(src))/1000.,5)
            if not clean(row["static"]) or row["joint_coverage"]<.999 or row["HP_gap_mm"]<.5 or row["ESP_gap_mm"]<.59:row["reject"]="static";save();continue
            row["pilot_backing"]=[]
            for sign in (-1,1):
                face=sign*a.a1.PR_X
                for dy in (-23.,23.):
                    for dz in (-23.,23.):
                        back=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                        row["pilot_backing"].append(round(ih(q,back)/V(back),6))
            if min(row["pilot_backing"])<.999:row["reject"]="PR_pilot";save();continue
            # Audit the complete solid, not unreliable boolean deltas.
            offsets=[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,20,24,28,32,40,52,60,80,100,108)]
            row["closure"]=a.path(q,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),offsets)
            row["HP_insertion"]=a.path(hp,{"caisson":q},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60)])
            row["PR_insertion"]=[a.path(a.pr_model(s,False)[0],{"caisson":q},[(s*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]) for s in (-1,1)]
            row["mounting_ok"]=row["closure"]["ok"] and row["HP_insertion"]["ok"] and all(z["ok"] for z in row["PR_insertion"])
            if not row["mounting_ok"]:row["reject"]="mounting";save();continue
            row["seal_assembled"]=region_test(q,assembled)
            row["seal_caps"]=region_test(q,caps)
            save()
            if best is None or (row["seal_assembled"]["isolated"] and not best[0]["seal_assembled"]["isolated"]):
                best=(row,q)
            if row["seal_assembled"]["isolated"] and row["seal_caps"]["isolated"]:
                tag="A75_CA0_NUMERIQUE_NON_LIBERE"
                export(q,tag)
                re=a.load(OUT/(tag+"_CAISSON.step"))
                row["reimport_seal"]=region_test(re,assembled)
                if row["reimport_seal"]["isolated"]:
                    r["selection"]=label;r["export"]=tag;save();break
        except Exception as e:row["error"]=repr(e);save()
    if r["selection"] is None and best is not None:
        row,q=best;export(q,"A75_VISUEL_MONTAGE_OK_ETANCHEITE_NON_VALIDEE")
        r["preview"]=row["label"]
    r["limits"]=["No change to shell, electronics, driver holes or joint","Physical FDM/gasket/wire sealing still required","Conservative PR actual fit and independent XVF insertion not certified"]
    save()
if __name__=="__main__":main()
