"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a73_nettoyage_cible"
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
    def save(): (OUT/"AUDIT_A73.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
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
    # Reproduce A70 floor. Remove only the two disconnected-in-section
    # slivers identified in A72 (not the adjacent primary walls).
    q=ca.union(solid(footprint,z0-3.2,3.25)).clean()
    assert abs(V(q.cut(ca))-981.42998)<.1
    # Remove the full vertical slivers, including their top ends.
    # Previous cut stopped at Z79.95, leaving detached fragments.
    # Work on the local envelope only; preserve the primary walls.
    r={"revision":"A73","source":"A70 exact + two local corrections","liberation_impression":False,"rod_cut_attempts":[]}
    cleaned=None
    for zlo in (32.4,32.35,32.2):
        zhi=81.
        trial=q
        for sign in (-1,1):
            trial=trial.cut(B(sign*15.3,59.15,(zlo+zhi)/2,1.9,2.4,zhi-zlo))
        trial=trial.clean()
        solids=sorted(trial.val().Solids(),key=lambda z:z.Volume(),reverse=True)
        row={"zlo":zlo,"zhi":zhi,"solids":[{"volume_mm3":round(z.Volume(),6),"bbox":bbox(cq.Workplane("XY").newObject([z])),"valid":z.isValid()} for z in solids]}
        r["rod_cut_attempts"].append(row)
        if not solids:continue
        # Drop only detached fragments proven to lie entirely in the
        # two sliver envelopes; never silently discard useful geometry.
        def residual(z):
            b=z.BoundingBox()
            return (min(abs(b.xmin),abs(b.xmax))>=14.3 and max(abs(b.xmin),abs(b.xmax))<=16.4
                    and b.ymin>=57.7 and b.ymax<=60.6 and b.zmin>=32.1 and b.zmax<=81.1)
        if len(solids)>1 and not all(residual(z) for z in solids[1:]):save();continue
        candidate=cq.Workplane("XY").newObject([solids[0]]).clean()
        if valid(candidate) and 0<V(q)-V(candidate)<250:
            cleaned=candidate;break
        save()
    if cleaned is None:
        r["reject"]="rod_cleanup_invalid";save();return
    r["removed_rods_mm3"]=round(V(q)-V(cleaned),5)
    r["cleaned_valid"]=valid(cleaned)
    save()
    # Close the Z9 front transition identified by A72. Use the actual
    # upper section's outer boundary, not an invented rectangle.
    # Preserve the old lower wall/footprint below Z9 and overlap it
    # from inside by 1.5mm. No change to the visible upper contour.
    sec_z=10.5
    sec=cleaned.intersect(B(0,0,sec_z,180,180,.1))
    faces=[f for f in sec.val().Faces() if abs(f.Center().z-(sec_z+.05))<.0001 and abs(f.normalAt().z)>.99]
    assert faces,"no horizontal upper-section faces"
    solids=[]
    for f in faces:
        w=f.outerWire().translate((0,0,9.-(sec_z+.05)))
        solids.append(cq.Workplane("XY").newObject([cq.Solid.extrudeLinear(w,[],cq.Vector(0,0,3.2))]))
    outer=a.union(solids)
    front_scope=B(0,-65.,10.6,180.,70.,3.2)
    inner_old=solid(low.buffer(-1.5),8.9,3.4)
    floor=outer.intersect(front_scope).cut(inner_old)
    new=cleaned.union(floor).clean()
    r["valid"]=valid(new)
    assert r["valid"]
    added=new.cut(ca)
    r["static"]=hits(new,obs)
    r["joint"]=round(ih(joint,new)/V(joint),6)
    r["net_proxy_ml"]=round(435.82232-ih(new.cut(cleaned),air)/1000.,5)
    r["seal"]=seal(new)
    r["path_new_material"]=a.path(added,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
    r["HP_path"]=a.path(hp,{"ajout":added},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60)])
    r["PR_path"]=[a.path(a.pr_model(s,False)[0],{"ajout":added},[(s*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]) for s in (-1,1)]
    r["pilot_backing"]=[]
    for sign in (-1,1):
        face=sign*a.a1.PR_X
        for dy in (-23.,23.):
            for dz in (-23.,23.):
                back=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                r["pilot_backing"].append(round(ih(new,back)/V(back),6))
    r["mounting_ok"]=clean(r["static"]) and r["joint"]>.999 and min(r["pilot_backing"])>.999 and r["path_new_material"]["ok"] and r["HP_path"]["ok"] and all(z["ok"] for z in r["PR_path"])
    save()
    # Export candidate for visual inspection, never declare print release.
    for name,objs in (("A73_CAISSON_NON_LIBERE",[new]),("A73_EQUIPE_NON_LIBERE",[ba,new,hp,*prs,esp,xv,bme,screen]),("A73_ECLATE_NON_LIBERE",[sh.translate((0,0,130)),new,ba.translate((0,0,-45))])):
        cq.exporters.export(cq.Compound.makeCompound([w.val() for w in objs]),str(OUT/(name+".stl")),tolerance=.10,angularTolerance=.15)
    cq.exporters.export(new,str(OUT/"A73_CAISSON_NON_LIBERE.step"))
    r["seal_reimport"]=seal(a.load(OUT/"A73_CAISSON_NON_LIBERE.step"))
    r["limits"]=["Sampled mounting paths and virtual caps only","No XVF change; physical FDM gasket and wiring validation pending"]
    save()
if __name__=="__main__":main()
