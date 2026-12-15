"""A68: continuous section-driven front profile; restart from A42, no A62 pockets, using A49 shell and A47 base.
Study only. Preserve PR mounting plane, original lower joint, and A42.
"""
import json,math,itertools,hashlib
from pathlib import Path
import cadquery as cq
from shapely.geometry import box,Point,Polygon,LineString
from shapely.ops import unary_union
from shapely.affinity import scale
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a68_montage_global"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clean(d):return max(d.values(),default=0)<.001
def save(r): (OUT/"AUDIT_A68.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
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
    r={"revision":"A68","source":"A42+A49+A47","liberation_impression":False,"trials":[],"selection":None,"baseline_net_A44_ml":413.9267,"baseline_bore_material_mm3":baseline_bores,"baseline_PR_hits":baseline_pr,"PR_bore_diameter_mm":53.}
    # A66 shows the side slit at Z15-25 in the A62 lower extension.
    # Do NOT stack on A62. Rebuild the continuous A19 front profiles and
    # transfer only the actual nominal difference to the fixed A42 STEP.
    # PR planes, base footprint, rear ESP, roof, and mounts are protected.
    ref62=a.load(a.HERE/"audit_a62_raccords_continus/A62_CAISSON_RACCORDS_ESSAI.step")
    old_low,old_high,old_sides=a.a19.F_LOW,a.a19.F_HIGH,a.a19.SIDE_HIGH
    old_nom,old_nom_air,_=a.a19.chamber(0.,54.5,65.)
    edge=a.a1.PR_X
    # Use actual mounted shell and screen to derive the available FRONT
    # footprint over the vertical insertion range (upper roof excluded).
    # Projection of solid triangles after clipping, not bbox blocks.
    front_scope=B(0,-62.,51.5,140.,50.,85.)
    projected=[]
    for name,w in (("coque",sh),("ecran",screen),("BME",bme),("socle",ba)):
        clipped=w.intersect(front_scope)
        for solid in clipped.val().Solids():
            verts,tris=solid.tessellate(.18)
            for ii in tris:
                poly=Polygon([(verts[i].x,verts[i].y) for i in ii])
                if poly.is_valid and poly.area>1e-7:projected.append(poly)
    keepout=unary_union(projected).buffer(1.5,resolution=16)
    keepout=keepout.union(scale(keepout,xfact=-1,yfact=1,origin=(0,0)))
    # Smooth front curve: leave space behind LCD, transition continuously
    # to the two shoulders. No XZ rectangles, no separate lower pods.
    # Actual projected keepout and screw reserves constrain the curve.
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]
    screws={str(i):a.zc(5.5,35.,x,y,-3.) for i,(x,y) in enumerate(axes)}
    def smoothstep(t):
        t=max(0.,min(1.,t))
        return t*t*(3.-2.*t)
    def front_curve(x,depth):
        return -43.-depth*smoothstep((abs(x)-12.)/15.)
    def make_profile(old,depth,lower=False):
        xx=[-70.+i*.25 for i in range(561)]
        limit=Polygon([(x,front_curve(x,depth)) for x in xx]+[(70.,100.),(-70.,100.)])
        # Only the existing forward region is redefined; the rear stays
        # exactly as the reference. The flat PR side planes are retained.
        nominal=v.PROFILE.buffer(-6.).intersection(box(-edge,-90.,edge,90.))
        front=nominal.intersection(limit).intersection(box(-80.,-90.,80.,-31.))
        front=front.difference(keepout)
        for x,y in a.a1.SCREWS[:2]:
            front=front.difference(Point(x,y).buffer(7.5,resolution=24))
        # Smooth the whole forward boundary, not the individual shapes.
        # Opening is inward-only relative to the safe region. Join in the
        # overlap with the rear contour, leaving existing rear unchanged.
        front=front.buffer(-2.5,resolution=16).buffer(2.5,resolution=16).intersection(front)
        rear=old.intersection(box(-90.,-34.,90.,90.))
        q=front.union(rear)
        if q.geom_type!="Polygon" or not q.is_valid or q.is_empty:
            raise ValueError("continuous front profile disconnected")
        # No holes in extrusion profile; if an internal screw keepout
        # forms a hole, reject instead of silently ignoring it.
        if len(q.interiors):raise ValueError("unexpected interior holes")
        return q.simplify(.035,preserve_topology=True)
    # Restrict nominal deltas to front and above the unchanged lower
    # joint, below the A42 roof change; do not alter rear wire routing.
    region=B(0,-52.,51.5,180.,42.,85.)
    r["method"]={"actual_shell_projection":True,"clearance_projection_mm":1.5,"front_curve":"smoothstep between X12 and X27","corner_radius_xy_mm":2.5,"base_joint_preserved_below_z":9.,"front_delta_region":bbox(region),"no_A62_lower_pockets":True}
    for depth in (9.,):
        row={"shoulder_advance_mm":depth}
        r["trials"].append(row)
        try:
            a.a19.F_LOW=make_profile(old_low,depth,True)
            a.a19.F_HIGH=make_profile(old_high,depth)
            a.a19.SIDE_HIGH=[a.a19.F_HIGH.intersection(box(lo,-100.,hi,100.)) for lo,hi in ((-100.,-a.a1.SIDE_START),(a.a1.SIDE_START,100.))]
            row["profile_areas_mm2"]=[round(x.area,3) for x in (a.a19.F_LOW,a.a19.F_HIGH)]
            new_nom,new_air,_=a.a19.chamber(0.,54.5,65.)
            # Delta rather than grafting boxes. Remove obsolete nominal
            # front walls and build the new nominal wall/cavity. A42
            # non-nominal mounting features are retained.
            remove=old_nom.cut(new_nom).intersect(region)
            add=new_nom.cut(old_nom).intersect(region)
            for g in guards.values():remove=remove.cut(g)
            for b in list(bores.values())+list(pr_bores.values()):add=add.cut(b)
            q=ca.cut(remove).union(add)
            # Restore no material into reference PR clearances and leave
            # the nominal/corrected A42 mounting features unchanged.
            q=q.clean()
            row["removed_mm3"]=round(V(remove),4);row["added_mm3"]=round(V(add),4)
            row["valid"]=valid(q)
            if not row["valid"]:row["reject"]="invalid_solid";save(r);continue
            row["static"]=hits(q,obs)
            row["screw_new_hits"]=hits(q.cut(ca),screws)
            row["pilot_before"]=hits(ca,bores);row["pilot_after"]=hits(q,bores)
            row["pad_before"]=hits(ca,guards);row["pad_after"]=hits(q,guards)
            row["bore_after"]=hits(q,pr_bores)
            row["joint_coverage"]=round(hit(joint,q)/V(joint),6)
            row["new_shell_gap"]=round(q.cut(ca).val().distance(sh.val()),4)
            row["whole_shell_gap"]=round(q.val().distance(sh.val()),4)
            if not clean(row["static"]) or not clean(row["screw_new_hits"]) or row["joint_coverage"]<.999 or any(abs(row["bore_after"][k]-baseline_bores[k])>.001 for k in pr_bores) or any(row["pilot_after"][k]>row["pilot_before"][k]+.001 or row["pad_after"][k]<row["pad_before"][k]-.001 for k in bores):
                row["reject"]="static_or_mounting_interface";save(r);continue
            row["pilot_backing"]={}
            for sign in (-1,1):
                face=sign*a.a1.PR_X
                for dy,dz in itertools.product((-23.,23.),repeat=2):
                    k="PR_vis_%s_%s_%s"%(sign,dy,dz)
                    back=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                    row["pilot_backing"][k]=round(hit(q,back)/V(back),6)
            if min(row["pilot_backing"].values())<.999:row["reject"]="pilot_backing";save(r);continue
            # Nominal cavity proxy, not a seal proof; no volume threshold.
            air=old_nom_air.cut(region).union(new_air.intersect(region))
            row["net_proxy_ml"]=round(V(air.cut(q).cut(occupied))/1000.,5)
            # Preserve approved A67 geometry, no design changes in this audit.
            preview=a.HERE/"audit_a67_contour_organique/VISUEL_A67_NON_VALIDE_CAISSON.stl"
            out=OUT/"A68_CAISSON_A67_REFERENCE_NON_LIBERE.step"
            cq.exporters.export(q,str(out))
            stl=OUT/"A68_CAISSON_A67_REFERENCE_NON_LIBERE.stl"
            cq.exporters.export(q,str(stl),tolerance=.10,angularTolerance=.15)
            row["identity"]={"A67_stl_sha256":hashlib.sha256(preview.read_bytes()).hexdigest(),"regenerated_stl_sha256":hashlib.sha256(stl.read_bytes()).hexdigest(),"volume_proxy_expected_ml":436.75363,"regenerated_proxy_ml":row["net_proxy_ml"]}
            row["identity"]["exact_stl_match"]=row["identity"]["A67_stl_sha256"]==row["identity"]["regenerated_stl_sha256"]
            q=a.load(out)
            row["identity"]["STEP_volume_mm3"]=round(V(q),5)
            if abs(row["net_proxy_ml"]-436.75363)>.01:
                row["reject"]="A67_identity_volume";save(r);continue
            # Reimported solids and physically bounded Boolean measurements.
            # Any intersection larger than either operand is a kernel error,
            # not a measured collision; report it and do not silently pass.
            def ih(w,t):
                z=hit(w,t)
                if z>min(V(w),V(t))+.01 or z<-.001:raise ValueError("invalid intersection volume "+str(z))
                return round(z,6)
            def pair(w,t):
                z=ih(w,t)
                return {"intersection_mm3":z,"jeu_mm":round(w.val().distance(t.val()),4) if z<.001 else 0.}
            pr_nom=[a.pr_model(s,False)[0] for s in (-1,1)]
            bme=B(0,-52,4,13.5,10.5,19).cut(a.zc(1.5,19.2,-4.25,-54.75,-5.6))
            parts=dict(coque=sh,socle=ba,caisson=q)
            components=dict(HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,ecran=screen,BME=bme)
            objs=dict(parts,**components)
            row["global_static"]={}
            row["errors"]=[]
            for (n,w),(m,t) in itertools.combinations(objs.items(),2):
                try:row["global_static"][n+"/"+m]=pair(w,t)
                except Exception as e:row["errors"].append({"pair":n+"/"+m,"error":repr(e)})
            row["connector_static"]=[]
            for plug in plugs:
                row["connector_static"].append({n:pair(plug,t) for n,t in objs.items() if n!="XVF"})
            row["joint_both"]={"caisson":round(ih(joint,q)/V(joint),6),"socle":round(ih(joint.translate((0,0,-.5)),ba)/V(joint),6)}
            row["PR_excursion"]=[{n:pair(a.pr_model(s,True)[1],w) for n,w in parts.items() if n!="caisson"} for s in (-1,1)]
            row["screen_tool"]=[ih(cyl(2.2,24,11.85,x,zz),sh) for x,zz in pts]
            row["PR_tool"]={n:ih(w,q) for n,w in tools.items()}
            row["paths"]={}
            save(r)
            def route(name,w,obs,offsets):
                h={n:0. for n in obs};g={n:1e6 for n in obs};collisions=[];errs=[]
                for d in offsets:
                    m=w.translate(d)
                    for n,t in obs.items():
                        try:
                            z=ih(m,t);h[n]=max(h[n],z)
                            if z>.001:collisions.append({"offset":d,"target":n,"mm3":z})
                            else:g[n]=min(g[n],round(m.val().distance(t.val()),4))
                        except Exception as e:errs.append({"offset":d,"target":n,"error":repr(e)})
                row["paths"][name]={"max":h,"min_gap_mm":g,"collisions":collisions,"errors":errs,"n":len(offsets),"ok":not collisions and not errs}
                save(r)
                print(name,row["paths"][name]["ok"],flush=True)
            dz=sorted(set([0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,28,32,36,40,44,48,52,60,70,80,90,100,108]))
            down=[(0,0,-d) for d in dz]
            # Screen seated before closing; assess both axial and bottom
            # access, not assume a final location proves insertability.
            route("ecran_axial",screen,{"coque":sh},[(0,-i/4,0) for i in range(81)])
            route("ecran_par_bas",screen,{"coque":sh},down)
            # XVF installed before ESP; check PCB, the two connector
            # hypotheses individually, and the A59 edge envelopes.
            route("XVF_disque",xv,{"coque":sh,"ecran":screen},down)
            def radbox(theta,width,length,outer,height):
                return B(0,-(outer-length/2),zpcb-height/2,width,length,height).rotate((0,0,0),(0,0,1),theta+90).translate((0,cy,0))
            def mods(m):
                return [radbox(0,10,8,54.25,3.41),radbox(m*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1),radbox(90,5,4,52.25,3.7),radbox(-90,5,4,52.25,3.7),radbox(180,18.5,23,50.25,4.56)]
            for i,plug in enumerate(plugs):
                route("XVF_prise_hypothese_"+str(i+1),plug,{"coque":sh,"ecran":screen},down)
            for m in (-1,1):
                for i,edgepart in enumerate(mods(m)):
                    route("XVF_bord_"+str(m)+"_"+str(i),edgepart,{"coque":sh,"ecran":screen},down)
            route("ESP",esp,{"coque":sh,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1],"ecran":screen},[(0,-d,0) for d in range(13)]+[(0,-12,-d) for d in dz if d<=104])
            # Both PR mounted on chamber first. Compare complete
            # candidate AND reference at identical offsets. Localize
            # positive differences rather than treating an old overlap
            # as new or trusting a malformed delta solid.
            row["PR_comparison"]={}
            for sign,nom,hi in zip((-1,1),pr_nom,prs):
                ds=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
                route("PR_nominal_"+str(sign),nom,{"caisson":q},ds)
                data=[]
                for d in ds:
                    w=hi.translate(d)
                    try:
                        base=ih(w,ca);candidate=ih(w,q)
                        inter=w.val().intersect(q.val())
                        new=volume(inter.cut(ca.val()))
                        if new>candidate+.01:raise ValueError("invalid local delta volume")
                        data.append({"offset":d,"reference_mm3":base,"candidate_mm3":candidate,"new_region_mm3":round(new,6),"delta_mm3":round(candidate-base,6)})
                    except Exception as e:data.append({"offset":d,"error":repr(e)})
                row["PR_comparison"][str(sign)]=data;save(r)
            route("BME_sur_socle",bme,{"socle":ba,"HP":hp},[(0,0,d) for d in dz if d<=40])
            route("HP_sur_socle",hp,{"socle":ba},[(0,0,d) for d in dz if d<=52])
            # Equipped chamber placed onto base from above.
            for n,w in (("caisson",q),("PR1",pr_nom[0]),("PR2",pr_nom[1])):
                route(n+"_sur_socle_equipe",w,{"socle":ba,"HP":hp,"BME":bme},[(0,0,d) for d in dz if d<=52])
            fixed=dict(coque=sh,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1])
            # Same rigid motion for every member of the equipped lower
            # assembly; separate intersection tests retain attribution.
            for n,w in (("caisson",q),("PR1",pr_nom[0]),("PR2",pr_nom[1]),("socle",ba),("HP",hp),("BME",bme)):
                route(n+"_fermeture_coque_equipee",w,fixed,down)
            # Locate the limiting new shell margin using exact contact
            # witnesses. Never change the agreed design in this audit.
            added=q.cut(ca)
            row["added_shell_gap_path"]=[{"offset":d,"mm":round(added.translate(d).val().distance(sh.val()),4)} for d in down]
            save(r)
            # Seal with actual assembled base and a virtual seal at HP
            # plane, plus overlapping PR and wire caps. Repeat with
            # alternative base caps to distinguish measuring-plane error.
            domain=B(0,0,52,200,200,130)
            row["seal_check"]={}
            for name,w in (("A42",ca),("A67",q)):
                for bottom_z in (4.9,5.5,6.5):
                    caps=[B(0,0,bottom_z,180,180,1.2),v.axis_y_cylinder(2.2,24.,0,34.,a.a19.Z_TOP-12)]
                    caps += [a.xc(28.,1.4,a.a1.PR_X-.7 if sign>0 else -a.a1.PR_X-.7,a.a1.PR_Y,a.a1.PR_Z) for sign in (-1,1)]
                    d=domain.cut(w)
                    for cap in caps:d=d.cut(cap)
                    solids=sorted(d.val().Solids(),key=lambda x:x.Volume(),reverse=True)
                    data=[]
                    for i,t in enumerate(solids):
                        ww=cq.Workplane("XY").newObject([t])
                        data.append({"i":i,"vol_ml":round(V(ww)/1000.,4),"nominal_overlap_ml":round(ih(ww,old_nom_air)/1000.,4),"bbox":bbox(ww)})
                    row["seal_check"][name+"_"+str(bottom_z)]={"regions":data,"bounded_main":any(t["nominal_overlap_ml"]>50 for t in data[1:])}
                    save(r)
            row["audit_complete"]=True
            save(r)
        except Exception as e:
            row["reject"]="audit_exception";row["error"]=repr(e);save(r)
        finally:
            a.a19.F_LOW,a.a19.F_HIGH,a.a19.SIDE_HIGH=old_low,old_high,old_sides
    r["limits"]=["No change to the A67 design; reproduction checked against existing preview and expected proxy","Rigid sampled envelopes, no physical cables or power connector, no FDM release","Any pre-existing overlap is reported, not automatically accepted","Both connector hypotheses tested separately; neither proves actual wiring orientation","Seal tests virtual only"]
    save(r)
if __name__=="__main__":main()
