"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a71_fermeture_visible"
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
    r={"revision":"A71","reference":"A67 exact STEP from A68","liberation_impression":False,"transition_z_mm":z0,"missing_floor_xy_area_mm2":hole.area,"repair_profile_area_mm2":footprint.area,"lower_transition_missing_xy_mm2":lower_hole.area,"trials":[],"selection":None}
    def save(): (OUT/"AUDIT_A71.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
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
    # User's screenshot: close the visible rear opening with a single
    # continuous thin wall matching the existing outline, not another
    # isolated block. Keep the ESP recess above Z32.35 unchanged.
    r["baseline_seal"]=seal(ca);save()
    lower_z=a.a19.Z_SCREW_END
    # Original rear wall band, derived from the exact profile, not a box.
    # Join it to the repaired recess floor and lower transition at the
    # original heights. Compare 3.2 and 2.4 mm only if necessary.
    for t in (3.2,2.4):
        row={"wall_mm":t};r["trials"].append(row)
        try:
            floor=solid(footprint,z0-t,t+.05)
            lf=solid(lower_patch,lower_z-.05,t+.05)
            rear_scope=box(-32.,44.,32.,90.)
            ring=high.difference(high.buffer(-t)).intersection(rear_scope)
            lower_ring=low.difference(low.buffer(-t)).intersection(rear_scope)
            wall=solid(ring,lower_z-.05,z0-lower_z+.10)
            bottomwall=solid(lower_ring,5.,lower_z-5.+.05)
            patch=floor.union(lf).union(wall).union(bottomwall)
            q=ca.union(patch).clean()
            row["valid"]=valid(q)
            if not row["valid"]:row["reject"]="invalid";save();continue
            add=q.cut(ca)
            row["added_mm3"]=round(V(add),5)
            row["bbox"]=bbox(add)
            row["static"]=hits(q,obs)
            row["HP_gap_mm"]=measure(q,hp)["jeu_mm"]
            row["ESP_gap_mm"]=measure(q,esp)["jeu_mm"]
            row["joint_coverage"]=round(ih(joint,q)/V(joint),6)
            row["net_proxy_ml"]=round(436.75363-ih(add,air)/1000.,5)
            if not clean(row["static"]) or row["joint_coverage"]<.999 or row["HP_gap_mm"]<.5 or row["ESP_gap_mm"]<.59:
                row["reject"]="static";save();continue
            # Export the actual visual geometry immediately, even if the
            # global seal still fails, clearly marked as an inspection part.
            tag="A71_"+str(t).replace(".","p")+"_VISUEL_NON_LIBERE"
            for name,objs in ((tag+"_CAISSON",[q]),(tag+"_EQUIPE",[ba,q,hp,*prs,esp,xv,bme,screen]),(tag+"_ECLATE",[sh.translate((0,0,130)),q,ba.translate((0,0,-45))])):
                cq.exporters.export(cq.Compound.makeCompound([w.val() for w in objs]),str(OUT/(name+".stl")),tolerance=.10,angularTolerance=.15)
            cq.exporters.export(q,str(OUT/(tag+"_CAISSON.step")))
            row["visual"]=tag;save()
            row["seal"]=seal(q)
            # Independent cut-plane images, longitudinal sections through
            # rear opening, before and after, without perspective ambiguity.
            from PIL import Image,ImageDraw
            for x in (0.,8.,14.,18.):
                img=Image.new("RGB",(900,560),"white");dr=ImageDraw.Draw(img)
                for k,model in enumerate((ca,q)):
                    dr.text((25+k*450,12),("A67" if k==0 else "A71")+f" X={x} mm",fill="black")
                    slab=B(x,48,20,.12,48,48)
                    cut=model.intersect(slab)
                    for sol in cut.val().Solids():
                        verts,tri=sol.tessellate(.1)
                        for ids in tri:dr.polygon([(25+k*450+(verts[i].y-24)*9,490-verts[i].z*10) for i in ids],fill="#3475bb")
                    dr.line((25+k*450,490-32.35*10,450+k*450,490-32.35*10),fill="#d45743",width=1)
                img.save(OUT/(tag+"_COUPE_X"+str(int(x))+".png"))
            row["new_matter_closure"]=a.path(add,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
            row["new_matter_HP"]=a.path(hp,{"ajout":add},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60)])
            row["new_matter_PR"]=[a.path(a.pr_model(s,False)[0],{"ajout":add},[(s*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]) for s in (-1,1)]
            row["mounting_ok"]=row["new_matter_closure"]["ok"] and row["new_matter_HP"]["ok"] and all(z["ok"] for z in row["new_matter_PR"])
            save()
            if row["mounting_ok"] and row["seal"]["bounded_main"] and row["seal"]["isolated_fraction"]>=.99:
                re=a.load(OUT/(tag+"_CAISSON.step"))
                row["seal_reimport"]=seal(re)
                if row["seal_reimport"]["bounded_main"] and row["seal_reimport"]["isolated_fraction"]>=.99:
                    r["selection"]=row;save();break
        except Exception as e:row["error"]=repr(e);save()
    r["limits"]=["A71 visual candidates, no release without isolated cavity and sampled mounting checks","XVF shell unchanged","No physical seal test"]
    save()
if __name__=="__main__":main()
