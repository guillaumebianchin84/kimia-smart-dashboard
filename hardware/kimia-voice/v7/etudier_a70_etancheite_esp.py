"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a70_etancheite_esp"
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
    r["baseline_seal"]=seal(ca);save()
    # Test just the identified ESP floor first. Optional lower step floor
    # only if the independent seal check proves it is still necessary.
    for lower in (False,True):
      for t in (3.2,2.4,1.8):
        row={"floor_thickness_mm":t,"lower_step_also":lower};r["trials"].append(row)
        try:
            patch=solid(footprint,z0-t,t+.05)
            # restrict to original lower rear volume; top +0.05 is still
            # below the PCB bottom and helps overlap its existing wall.
            if lower and not lower_patch.is_empty:
                patch=patch.union(solid(lower_patch,a.a19.Z_SCREW_END-.05,t+.05))
            q=ca.union(patch).clean()
            row["valid"]=valid(q)
            if not row["valid"]:row["reject"]="invalid";save();continue
            add=q.cut(ca)
            row["added_mm3"]=round(V(add),5)
            row["patch_bbox"]=bbox(add)
            row["static"]=hits(q,obs)
            row["joint_coverage"]=round(ih(joint,q)/V(joint),6)
            row["HP_gap_mm"]=measure(q,hp)["jeu_mm"]
            row["ESP_gap_mm"]=measure(q,esp)["jeu_mm"]
            row["added_shell_gap_mm"]=round(add.val().distance(sh.val()),4)
            row["pilot_backing"]=[]
            for sign in (-1,1):
                face=sign*a.a1.PR_X
                for dy in (-23.,23.):
                    for dz in (-23.,23.):
                        back=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                        row["pilot_backing"].append(round(ih(q,back)/V(back),6))
            row["net_proxy_ml"]=round(436.75363-ih(add,air)/1000.,5)
            if not clean(row["static"]) or row["joint_coverage"]<.999 or min(row["pilot_backing"])<.999 or row["HP_gap_mm"]<.5 or row["ESP_gap_mm"]<.59:
                row["reject"]="clearance_or_interface";save();continue
            row["seal"]=seal(q);save()
            if not row["seal"]["bounded_main"] or row["seal"]["isolated_fraction"]<.99:
                row["reject"]="cavity_not_isolated";save();continue
            # Additional matter only: original A67 trajectory already passed.
            offsets=[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)]
            row["new_matter_closure"]=a.path(add,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),offsets)
            row["new_matter_HP_insertion"]=a.path(hp,{"new_matter":add},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60)])
            row["new_matter_PR_insertion"]=[a.path(a.pr_model(s,False)[0],{"new_matter":add},[(s*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]) for s in (-1,1)]
            if not row["new_matter_closure"]["ok"] or not row["new_matter_HP_insertion"]["ok"] or not all(p["ok"] for p in row["new_matter_PR_insertion"]):
                row["reject"]="mounting";save();continue
            path=OUT/"A70_CAISSON_ESP_ETANCHE_NUMERIQUE_NON_LIBERE.step"
            cq.exporters.export(q,str(path))
            re=a.load(path);row["seal_reimport"]=seal(re)
            if not row["seal_reimport"]["bounded_main"] or row["seal_reimport"]["isolated_fraction"]<.99:row["reject"]="step_reimport";save();continue
            for name,objs in (("A70_CAISSON_ESP_ETANCHE_NUMERIQUE_NON_LIBERE",[re]),("A70_VUE_ECLATEE_3_PIECES",[sh.translate((0,0,130)),re,ba.translate((0,0,-45))]),("A70_INTERIEUR_EQUIPE",[ba,re,hp,*prs,esp,xv,bme,screen])):
                cq.exporters.export(cq.Compound.makeCompound([w.val() for w in objs]),str(OUT/(name+".stl")),tolerance=.10,angularTolerance=.15)
            row["export"]=True;r["selection"]=row;save();break
        except Exception as e:row["error"]=repr(e);save()
      if r["selection"]:break
    r["limits"]=["Virtual caps on functional ports, no physical FDM or gasket leak test","No modification of shell or XVF placement; XVF mounting remains separate","No real cables or power connector model; conservative PR insertion still unresolved"]
    save()
if __name__=="__main__":main()
