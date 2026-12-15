"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a74_assemblage_reel"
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
    # Exact exported A73, not a reconstruction; no geometry changed.
    new=a.load(a.HERE/"audit_a73_nettoyage_cible/A73_CAISSON_NON_LIBERE.step")
    a70=ca.union(solid(footprint,z0-3.2,3.25)).clean()
    delta=new.cut(ca)
    rear=delta.intersect(a70)
    front=delta.cut(a70)
    r={"revision":"A74","diagnostic_only":True,"source":"A73 exact exported STEP","parts":{"rear_add_mm3":round(V(rear),5),"front_add_mm3":round(V(front),5)},"collision_locations":[],"seal_tests":{}}
    def report(): (OUT/"AUDIT_A74.json").write_text(json.dumps(r,indent=2)+"\n")
    from PIL import Image,ImageDraw
    for d in (16.,24.):
        moved=new.translate((0,0,-d))
        contact=moved.intersect(sh)
        row={"caisson_offset_z_mm":-d,"whole_mm3":ih(moved,sh),"baseline_mm3":ih(ca.translate((0,0,-d)),sh),"rear_mm3":ih(rear.translate((0,0,-d)),sh),"front_mm3":ih(front.translate((0,0,-d)),sh),"contacts":[]}
        for t in contact.val().Solids():
            w=cq.Workplane("XY").newObject([t])
            if V(w)<.001:continue
            row["contacts"].append({"mm3":round(V(w),5),"bbox_shell_xyz":bbox(w),"bbox_caisson_xyz":bbox(w.translate((0,0,d)))})
        r["collision_locations"].append(row);report()
        if V(contact)>.001:
            cq.exporters.export(contact,str(OUT/("CONTACT_Z"+str(int(d))+".stl")))
            cq.exporters.export(cq.Compound.makeCompound([moved.val(),sh.val()]),str(OUT/("ASSEMBLAGE_Z"+str(int(d))+".stl")),tolerance=.1,angularTolerance=.15)
        # actual contact in red over an orthographic rear view of moved chamber;
        # shell omitted from drawing for clarity, exact intersections retained.
        img=Image.new("RGB",(680,720),"white");dr=ImageDraw.Draw(img)
        for obj,col in ((moved,"#a4b9d1"),(contact,"#d73332")):
            tri=[]
            for sol in obj.val().Solids():
                vv,ff=sol.tessellate(.1)
                for ids in ff:
                    pts=[vv[i] for i in ids]
                    tri.append((sum(x.y for x in pts)/3,[(340+x.x*5,620-x.z*5) for x in pts]))
            for _,pts in sorted(tri,key=lambda t:t[0]):dr.polygon(pts,fill=col)
        dr.text((18,18),f"Z displacement -{d} mm | RED: actual intersection with shell",fill="black")
        img.save(OUT/("CONTACT_Z"+str(int(d))+".png"))
    # Actual assembled parts, then ideal compliant interface seals.
    # No broad plate across the whole device and no modification of chamber.
    # PR proxy includes full flange, HP proxy includes full bottom flange.
    # Existing A27 flat gasket is included in actual position.
    actual=[ba,joint,hp,*prs,wire]
    # The idealised gasket compensates nominal CAD face contact; its shape
    # is restricted to the real gasket footprint, not an arbitrary slab.
    interface=joint.union(joint.translate((0,0,-.15))).union(joint.translate((0,0,.15)))
    # Full-face caps at the actual PR mounting faces only, independent
    # alternative to distinguish leaks at flange contacts.
    fullpr=[B(s*a.a1.PR_X,a.a1.PR_Y,a.a1.PR_Z,1.2,64.,64.) for s in (-1,1)]
    def test(name,model,parts):
        d=domain.cut(model)
        for t in parts:d=d.cut(t)
        ss=sorted(d.val().Solids(),key=lambda z:z.Volume(),reverse=True)
        rr=[]
        seed=cq.Vector(0,0,50)
        for i,z in enumerate(ss):
            w=cq.Workplane("XY").newObject([z])
            rr.append({"i":i,"vol_ml":round(V(w)/1000,5),"nominal_overlap_ml":round(ih(w,air)/1000,5),"contains_seed":z.isInside(seed,1e-6),"bbox":bbox(w)})
        r["seal_tests"][name]={"regions":rr,"seed_in_bounded_region":any(x["i"]>0 and x["contains_seed"] for x in rr)};report()
    test("A73_actual_base_joint_HP_PR_wire",new,actual)
    test("A73_actual_with_ideal_joint_and_PR_interfaces",new,[ba,interface,hp,*prs,wire,*fullpr])
    test("A73_old_virtual_caps",new,caps)
    r["interface_checks"]={"joint_contact_caisson":round(ih(joint,new)/V(joint),6),"base_HP":measure(ba,hp),"PR_mount_gap":[measure(new,x) for x in prs],"base_joint":measure(ba,joint),"base_caisson":measure(ba,new)}
    r["limits"]=["Exact A73 and A49 CAD, nominal rigid component proxies, no physical FDM leak proof","Ideal wire plug models sealant, not actual cable","No geometry modified"]
    report()
if __name__=="__main__":main()
