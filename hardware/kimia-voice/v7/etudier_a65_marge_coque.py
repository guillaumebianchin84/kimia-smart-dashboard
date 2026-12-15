"""A65: continuous front cheek profile with localized swept shell clearance and lower skin audit, using A49 shell and A47 base.
Study only. Preserve PR mounting plane, original lower joint, and A42.
"""
import json,math,itertools
from pathlib import Path
import cadquery as cq
from shapely.geometry import box,Point
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a65_marge_coque"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clean(d):return max(d.values(),default=0)<.001
def save(r): (OUT/"AUDIT_A65.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def xz(poly,front,back):
    # XY polygon interpreted as XZ, extrusion direction -Y.
    return a.a1.solid(poly,-back,back-front).rotate((0,0,0),(1,0,0),90)
def rounded_lower(poly,zlo,zhi,r=3.0):
    # Keep one continuous solid: the A60 union of touching loft caps
    # failed validity. Try native edge rounding on the actual prism.
    full=a.a1.solid(poly,zlo,zhi-zlo)
    if not valid(full):raise ValueError("invalid lower prism")
    for rad in (r,2.,1.):
        try:
            q=full.faces(">Z or <Z").edges().fillet(rad)
            if valid(q) and V(q)<=V(full)+.001:
                return q,rad,"native_fillet"
        except Exception as e:
            print("lower fillet",rad,repr(e),flush=True)
    # The profile is already rounded in XY; retain its valid vertical
    # walls if OCC cannot roll the cap edges of the screw notch.
    return full,0.,"rounded_profile_only"

def front_round(x0,x1,z0,z1,front,back,r=5.,end_r=3.):
    # Analytic rounds on XZ edges and exposed forward perimeter.
    w=B((x0+x1)/2,(front+back)/2,(z0+z1)/2,x1-x0,back-front,z1-z0)
    w=w.edges("|Y").fillet(r)
    try:
        q=w.faces("<Y").edges().fillet(end_r)
        if valid(q):return q
    except Exception as e:print("front fillet",repr(e),flush=True)
    return w

def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    # Reserve both PR mounting regions (including real 46mm square screw
    # pattern) and retain A42 face planes. Do not move the membranes.
    guards={};bores={};tools={}
    for s in (-1,1):
      for dy,dz in itertools.product((-23.,23.),repeat=2):
        key="PR_vis_%s_%s_%s"%(s,dy,dz)
        face=s*a.a1.PR_X;fy=a.a1.PR_Y+dy;fz=a.a1.PR_Z+dz
        # Actual CAD A26: blind pilot Ø2.6 x 3.8, pad Ø8.5 x 5.8.
        guards[key]=a.xc(4.25,5.8,face-5.8 if s>0 else face,fy,fz)
        bores[key]=a.xc(1.3,3.8,face-3.8 if s>0 else face,fy,fz)
        tools[key]=a.xc(3.5,25.,face+1 if s>0 else face-26,fy,fz)
    bme=B(0,-52,4,13.5,10.5,19)
    obs=dict(coque=sh,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1],ecran=screen,BME=bme)
    _,nom_air,_=a.a19.chamber(0.,54.5,65.)
    oldair=nom_air.cut(ca)
    occupied=a.union([hp]+prs)
    # A32 accepted an actual 53 mm bore over the first 5.1 mm.
    # This void is not fully included in the nominal A19 air. Reusing
    # only oldair in a union can therefore refill the existing opening.
    pr_bores={}
    for sign in (-1,1):
        start=a.a1.PR_X-5 if sign>0 else -a.a1.PR_X-.1
        pr_bores[str(sign)]=a.xc(26.5,5.1,start,a.a1.PR_Y,a.a1.PR_Z)
    # Preserve the measured existing free bore, never cut new holes
    # into A42 itself. Confirm geometry using the original STEP.
    baseline_bores=hits(ca,pr_bores)
    baseline_pr=hits(ca,{"PR1":prs[0],"PR2":prs[1]})
    r={"revision":"A65","source":"A42+A49+A47","liberation_impression":False,"trials":[],"selection":None,"baseline_net_A44_ml":413.9267,"baseline_bore_material_mm3":baseline_bores,"baseline_PR_hits":baseline_pr,"PR_bore_diameter_mm":53.}
    good=[]
    # A53 second-best lower geometry: retain 1.5mm shell gap instead of
    # maximizing to the 0.5mm threshold. One combined candidate only.
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]
    screw_reserves={str(i):a.zc(5.5,35.,x,y,-3.) for i,(x,y) in enumerate(axes)}
    low_profile=v.PROFILE.buffer(-5.5)
    low_polys=[low_profile.intersection(box(-80.,-53.,-32.,28.)),low_profile.intersection(box(32.,-53.,80.,28.))]
    for x0,y0 in axes:
        low_polys=[p.difference(Point(x0,y0).buffer(6.,resolution=24)) for p in low_polys]
    low_polys=[p.buffer(-2.0).buffer(2.0).simplify(.05,preserve_topology=True) for p in low_polys]
    low_inner=[p.buffer(-3.5) for p in low_polys]
    assert all(not p.is_empty and p.geom_type=="Polygon" for p in low_polys+low_inner)
    low_results=[(a.a1.solid(p,9.,30.-9.),0.,'same_symmetric_profile_no_cap_fillet') for p in low_polys]
    low_outer=[w for w,_,_ in low_results]
    low_void=[a.a1.solid(p,12.5,14.) for p in low_inner]
    low_overlap=[round(hit(w,oldair),5) for w in low_void]
    assert min(low_overlap)>20.
    if not all(valid(w) for w in low_outer):
        r["reject"]="lower_invalid";save(r);return
    for i,(w,o) in enumerate(zip(low_void,low_outer)):
        if hit(w,o)/V(w)<.999:
            low_outer[i]=a.a1.solid(low_polys[i],9.,21.)
            low_results[i]=(low_outer[i],0.,"rounded_profile_only_void_preservation")
    r["lower"]={"edge_radius_mm":[r for _,r,_ in low_results],"method":[m for _,_,m in low_results],"profile_rounding_mm":2.,"setback":5.5,"z":[9,30],"y":[-53,28],"actual_bounds":[list(p.bounds) for p in low_polys],"air_overlap_mm3":low_overlap,"screw_axes":axes}
    pad_baseline=hits(a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step"),guards)
    r["pad_baseline_fresh"]=pad_baseline
    # Only the two zones marked in blue by Guillaume. No bridge at centre,
    # no change to lower joint, no move of PR or mounting plane.
    # PR pocket theoretical forward extremity: Y=-20-30.6=-50.6.
    for inner_x,dep,zlo,zhi in itertools.product((24.,),(10.,),(9.,),(94.,)):
        rear=-35.5;front=-43-dep
        edge=a.a1.PR_X
        # Rebuild the entire front outline in XY, not independent XZ blocks.
        # Include the existing A19 front strip in the same profile, close
        # its step using a local hull and constrain it to the shell offset.
        allowed=v.PROFILE.buffer(-6.0)
        front_polys=[]
        for sign in (-1,1):
            xl,xh=(-edge,-inner_x) if sign<0 else (inner_x,edge)
            zone=box(xl,-75.,xh,rear+.2)
            original=a.a19.F_HIGH.intersection(zone)
            target=box(xl,front,xh,rear+.2)
            poly=original.union(target).convex_hull.intersection(allowed).intersection(zone)
            for x0,y0 in axes:
                poly=poly.difference(Point(x0,y0).buffer(6.,resolution=24))
            # Keep the PR face plane flat, round concave/convex XY profile
            # corners modestly and preserve screw reserve.
            poly=poly.buffer(-.8).buffer(.8,resolution=16).intersection(zone)
            if poly.geom_type!="Polygon" or poly.is_empty:raise ValueError("front profile invalid")
            front_polys.append(poly)
        inner2=[p.buffer(-3.5) for p in front_polys]
        row={"inner_x":inner_x,"outer_x":edge,"extension":dep,"z":[zlo,zhi],"front_y":front,"central_corridor_mm":2*inner_x,"front_profile_bounds":[list(p.bounds) for p in front_polys]}
        r["trials"].append(row)
        if any(p.is_empty for p in inner2):row["reject"]="profile";continue
        # The cheek runs continuously from Z9 to Z94. Join the lower
        # extension, so there is no isolated four-mm vertical break.
        outer=a.union([a.a1.solid(p,zlo,zhi-zlo) for p in front_polys])
        void=a.union([a.a1.solid(p,zlo+3.5,zhi-zlo-7.) for p in inner2])
        row["front_void_inside_outer"]=round(hit(void,outer)/V(void),6)
        if row["front_void_inside_outer"]<.999:row["reject"]="front_void_outside";save(r);continue
        row["front_air_overlap_mm3"]=round(hit(void,oldair),5)
        if row["front_air_overlap_mm3"]<20.:row["reject"]="front_air_not_connected";save(r);continue
        outer=a.union([outer]+low_outer)
        void=a.union([void]+low_void)
        # Derive local relief from actual obstruction in the assembled and
        # sampled insertion positions. Mirror the local relief for symmetry.
        # Trim the cavity deeper than the exterior so the relief cannot
        # punch a hole through the newly formed wall.
        row["local_shell_reliefs"]=[]
        row["front_profile_setback_mm"]=6.0
        row["relief_padding_mm"]=[2.,5.5]
        sample=(0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)
        trial_added=outer.cut(ca).cut(oldair).cut(void)
        for bore in list(bores.values())+list(pr_bores.values()):
            trial_added=trial_added.cut(bore)
        for d in sample:
            contact=trial_added.val().intersect(sh.translate((0,0,d)).val())
            for piece in contact.Solids():
                if piece.Volume()<.001:continue
                bb=piece.BoundingBox()
                bounds=(bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax)
                row["local_shell_reliefs"].append({"offset":d,"bbox":list(bounds),"volume_mm3":round(piece.Volume(),5)})
        def local_box(bounds,pad,sign):
            x0,y0,z0,x1,y1,z1=bounds
            xc=sign*(x0+x1)/2.
            return B(xc,(y0+y1)/2.,(z0+z1)/2.,x1-x0+2*pad,y1-y0+2*pad,z1-z0+2*pad)
        # Keep the reference A42 intact. Only newly designed outer
        # extensions and their cavities are trimmed.
        for item in row["local_shell_reliefs"]:
            for sign in (-1,1):
                outer=outer.cut(local_box(item["bbox"],2.0,sign))
                void=void.cut(local_box(item["bbox"],5.5,sign))
        if not valid(outer) and not outer.val().isValid():
            row["reject"]="relief_invalid";save(r);continue
        row["relieved_void_inside_outer"]=round(hit(void,outer)/V(void),6)
        if row["relieved_void_inside_outer"]<.999:
            row["reject"]="relieved_void_outside";save(r);continue
        # Keep existing blind pilot void and backing material; allow merging with pads.
        for pad in guards.values():void=void.cut(pad)
        newouter=outer.cut(oldair)
        for bore in bores.values():newouter=newouter.cut(bore)
        raw_added=newouter.cut(ca).cut(void)
        row["PR_hits_before_preserving_bores"]=hits(raw_added,{"PR1":prs[0],"PR2":prs[1]})
        row["bore_intrusion_before"]=hits(raw_added,pr_bores)
        for bore in pr_bores.values():newouter=newouter.cut(bore)
        added=newouter.cut(ca).cut(void)
        row["added_hits"]=hits(added,dict(obs,**screw_reserves))
        row["bore_intrusion_after"]=hits(added,pr_bores)
        if not clean(row["bore_intrusion_after"]):row["reject"]="bore_refilled";continue
        if not clean(row["added_hits"]):row["reject"]="added_collision";continue
        # Preserve PR channel voids wherever new solid overlaps the
        # existing nominal air or modeled occupied envelope.
        q=ca.union(newouter).cut(void)
        # Check the actual lower outside wall on both sides, including the
        # suspect narrow opening, against a 3.5 mm designed wall envelope.
        # The screw recesses are excluded by construction, not plugged.
        row["lower_outer_skin"]={}
        for i,sign in enumerate((-1,1)):
            # Test the actual exterior band of the rounded XY contour,
            # excluding designed reliefs and screw reservations.
            band=low_outer[i].cut(a.a1.solid(low_polys[i].buffer(-1.5),9.,21.))
            side_skin=band.intersect(outer).intersect(B(sign*65.,-12.5,19.5,2*(65.-edge-.2),81.,13.))
            # A local void cannot be described as a cosmetic recess unless
            # the required skin is present. Quantify any missing material.
            missing=side_skin.cut(q)
            row["lower_outer_skin"][str(sign)]={"required_mm3":round(V(side_skin),5),"missing_mm3":round(V(missing),5)}
        if any(t["missing_mm3"]>.05 for t in row["lower_outer_skin"].values()):
            row["reject"]="lower_skin_gap";save(r);continue
        row["bore_after"]=hits(q,pr_bores)
        if any(abs(row["bore_after"][k]-baseline_bores[k])>.001 for k in pr_bores):
            row["reject"]="original_bore_changed";continue
        row["pilot_before"]=hits(ca,bores);row["pilot_after"]=hits(q,bores)
        row["pad_before"]=pad_baseline;row["pad_after"]=hits(q,guards)
        row["outside_tool_added"]=hits(q.cut(ca),tools)
        # Directly test the material behind the eight pilot bores (not just pad volume).
        row["pilot_backing"]={}
        for sign in (-1,1):
            face=sign*a.a1.PR_X
            for dy,dz in itertools.product((-23.,23.),repeat=2):
                k="PR_vis_%s_%s_%s"%(sign,dy,dz)
                backing=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                row["pilot_backing"][k]={"baseline_fraction":round(hit(ca,backing)/V(backing),6),"candidate_fraction":round(hit(q,backing)/V(backing),6)}
        if any(t["candidate_fraction"]<.999 for t in row["pilot_backing"].values()):
            row["reject"]="pilot_backing_not_solid";save(r);continue
        if any(row["pilot_after"][k]>row["pilot_before"][k]+.001 or row["pad_after"][k]<row["pad_before"][k]-.001 for k in bores) or not clean(row["outside_tool_added"]):
            row["reject"]="PR_pilot_pad_tool";continue
        row["valid"]=valid(q);row["solids"]=len(q.val().Solids())
        # Save intermediate diagnostics even if the trial is rejected later.
        save(r)
        if not row["valid"] or row["solids"]!=1:row["reject"]="solid";continue
        row["static"]=hits(q,obs)
        row["new_screw_hits"]=hits(q.cut(ca),screw_reserves)
        if not clean(row["new_screw_hits"]):row["reject"]="shell_screw";continue
        row["joint_coverage"]=round(hit(joint,q)/V(joint),6)
        row["new_shell_gap"]=round(added.val().distance(sh.val()),4)
        row["new_screen_gap"]=round(added.val().distance(screen.val()),4)
        if not clean(row["static"]) or row["joint_coverage"]<.999 or row["new_shell_gap"]<.5 or row["new_screen_gap"]<2.:
            row["reject"]="static_margin_joint";continue
        # Only count additional void inside outer, not a nominal exterior.
        gained=void.cut(oldair).cut(occupied)
        for bore in pr_bores.values():gained=gained.cut(bore)
        lost=oldair.intersect(q)
        row["gain_net_proxy_ml"]=round((V(gained)-V(lost))/1000.,5)
        if row["gain_net_proxy_ml"]<17.5:row["reject"]="volume_loss_over_1_9_ml_vs_A57";continue
        good.append((row,q,added))
        save(r)
    save(r)
    good.sort(key=lambda t:-t[0]["gain_net_proxy_ml"])
    for row,q,added in good[:12]:
        offsets=[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)]
        row["path"]=a.path(q,dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),offsets)
        if not row["path"]["ok"]:row["reject"]="insertion";save(r);continue
        row["added_path_margin"]=min(round(added.translate(d).val().distance(screen.val()),4) for d in offsets)
        row["added_shell_path_margin"]=min(round(added.translate(d).val().distance(sh.val()),4) for d in offsets)
        row["PR_lateral_paths"]=[]
        row["PR_conservative_reference"]=[]
        row["PR_conservative_candidate"]=[]
        row["PR_conservative_new_hits"]=[]
        new=q.cut(ca)
        for sign,pr in zip((-1,1),prs):
            ds=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
            nominal=a.pr_model(sign,False)[0]
            row["PR_lateral_paths"].append(a.path(nominal,{"caisson":q},ds))
            row["PR_conservative_reference"].append(a.path(pr,{"caisson":ca},ds))
            row["PR_conservative_candidate"].append(a.path(pr,{"caisson":q},ds))
            row["PR_conservative_new_hits"].append(a.path(pr,{"new_material":new},ds))
        if not all(p["ok"] for p in row["PR_conservative_new_hits"]):
            row["reject"]="new_PR_insertion_collision";save(r);continue
        if row["added_shell_path_margin"]<1. or not all(p["ok"] for p in row["PR_lateral_paths"]):
            row["reject"]="shell_margin_or_PR_insertion";save(r);continue
        if row["added_path_margin"]<2:row["reject"]="screen_swept_margin";save(r);continue
        p=OUT/"A65_CAISSON_MARGE_COQUE_ESSAI.step"
        cq.exporters.export(q,str(p));a.load(p)
        cq.exporters.export(q,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
        cq.exporters.export(cq.Compound.makeCompound([sh.translate((0,0,130)).val(),q.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A65_VUE_ECLATEE_3_PIECES.stl"),tolerance=.13,angularTolerance=.15)
        row["export"]=True;r["selection"]=row
        row["net_proxy_ml"]=round(413.9267+row["gain_net_proxy_ml"],5)
        row["delta_gain_vs_A57_ml"]=round(row["gain_net_proxy_ml"]-19.39869,5)
        row["finish"]="Unified front cheek Z9–94, localized symmetric shell reliefs, lower exterior band check; visual verification required"
        save(r);break
    r["limits"]=["A65 new continuous front profile, targeted lower skin check; screenshot slot exact coordinates not established; visual review and physical seal required","rounded lower profile and optional native end fillets; nominal cavity offset preserved but local wall thickness and physical seal not certified","A59 XVF insertion remains unresolved independently; A49 shell and A47 base are unchanged","A49 face circularity unresolved","A54 front and A53 lower combined from A42, not stacked on A56; nominal insertion required and conservative pre-existing overlap reported; no physical acoustic seal or FDM release","volume incremental proxy, A44 seal diagnosis pending","PR excursion and cables approximate; no FDM release","A42/A49/A47 unchanged","PR blind pilots and pads from A26; A32 53mm bore explicitly preserved in added material; no collision test disabled","A52 constant collision cause is tested quantitatively before and after correction"]
    save(r);print("A65",r["selection"],flush=True)
if __name__=="__main__":main()
