"""A70: seal the missing rear ESP recess floor by reconstructing the profile transition.
No change to the A67 front, shell, base or electronic positions."""
import json, math
from pathlib import Path
import cadquery as cq
from shapely.geometry import box
from shapely.ops import unary_union
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a72_diagnostic_arriere"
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
    # No new design: reconstruct the exact 3.2 mm A70 floor and
    # compare the actual rear surfaces at every stage of their history.
    q=ca.union(solid(footprint,z0-3.2,3.25)).clean()
    assert abs(V(q.cut(ca))-981.42998)<.1
    old26=a.load(a.HERE/"preview_a26_consolidation_FIXATIONS/00_A26_CAISSON_4VIS_8PR.step")
    old29=a.load(a.HERE/"audit_a29_montage/A29_CAISSON_DEGAGEMENT_MONTAGE_ESSAI.step")
    from etudier_a29_montage import screw_profile
    from PIL import Image,ImageDraw
    guard=solid(unary_union([screw_profile(x,y,4.8).buffer(.5) for x,y in a.a1.SCREWS[2:]]),5.,94.)
    r={"revision":"A72","diagnostic_only":True,"geometry_changed":False,"rear_sections":{},"wire":{"diameter_mm":4,"axis_start_xyz":[0,35,68],"axis_end_xyz":[0,55,68]},"seal_A70":seal(q)}
    stages={"A26":old26,"A29":old29,"A67":ca,"A70":q}
    # Rear-facing actual CAD, no guessed geometry. Orthographic depth-sorted
    # triangles, identical scale, camera and crop for comparison.
    def rear_render(model,name):
        img=Image.new("RGB",(680,720),"white");dr=ImageDraw.Draw(img)
        tri=[]
        for sol in model.val().Solids():
            verts,faces=sol.tessellate(.12)
            for ids in faces:
                pp=[verts[i] for i in ids]
                normal=(pp[1]-pp[0]).cross(pp[2]-pp[0])
                if normal.Length<1e-8:continue
                light=max(0.,min(1.,normal.normalized().dot(cq.Vector(.2,.94,.27))))
                rgb=tuple(int(c*(.56+.44*light)) for c in (71,139,203))
                tri.append((sum(x.y for x in pp)/3,[(340+x.x*5.2,650-x.z*5.2) for x in pp],rgb))
        for _,pts,col in sorted(tri,key=lambda t:t[0]):dr.polygon(pts,fill=col)
        dr.text((18,15),name+" | rear +Y | exact CAD projection",fill="black")
        img.save(OUT/(name+"_ARRIERE.png"))
    for name,w in stages.items():rear_render(w,name)
    for z in (18.,19.4,19.6,22.,29.,32.2,32.5,36.,44.5,50.,60.,68.,75.):
        img=Image.new("RGB",(1040,360),"white");dr=ImageDraw.Draw(img)
        rr={}
        slab=B(0,51,z,88,40,.08)
        for k,(name,w) in enumerate(stages.items()):
            part=w.intersect(slab)
            rr[name]=[]
            dr.text((k*260+8,12),name+" Z="+str(z),fill="black")
            for sol in part.val().Solids():
                wp=cq.Workplane("XY").newObject([sol])
                rr[name].append({"bbox":bbox(wp),"area_mm2":round(V(wp)/.08,4),"overlap_guard_mm3":ih(wp,guard)})
                verts,faces=sol.tessellate(.1)
                for ids in faces:dr.polygon([(k*260+130+verts[i].x*2.7,300-(verts[i].y-31)*6.5) for i in ids],fill="#3475bb")
            # Mark original guard cross-section without changing model.
            g=guard.intersect(slab)
            for sol in g.val().Solids():
                bb=sol.BoundingBox()
                dr.rectangle((k*260+130+bb.xmin*2.7,300-(bb.ymax-31)*6.5,k*260+130+bb.xmax*2.7,300-(bb.ymin-31)*6.5),outline="#d45743",width=1)
        r["rear_sections"][str(z)]=rr
        img.save(OUT/("COUPE_ARRIERE_Z"+str(z)+".png"))
    # Determine the actual remaining leak AFTER the A70 repair, not the
    # old A67 path. Functional ports are capped as in A69.
    import numpy as np
    import trimesh
    from scipy import ndimage
    from skimage.graph import MCP
    pitch=.5
    bb=q.val().BoundingBox()
    lo=np.floor(np.array([bb.xmin-4,bb.ymin-4,bb.zmin-4])/pitch).astype(int)
    hi=np.ceil(np.array([bb.xmax+4,bb.ymax+4,bb.zmax+4])/pitch).astype(int)
    shape=tuple((hi-lo+1).tolist())
    blocked=np.zeros(shape,dtype=bool)
    for sol in q.val().Solids():
        vv,ff=sol.tessellate(.12)
        mesh=trimesh.Trimesh(vertices=[(p.x,p.y,p.z) for p in vv],faces=ff,process=True)
        pts=np.rint(mesh.voxelized(pitch).points/pitch).astype(int)-lo
        pts=pts[np.all((pts>=0)&(pts<np.array(shape)),axis=1)]
        blocked[tuple(pts.T)]=True
    xs,ys,zs=[(np.arange(n)+l)*pitch for n,l in zip(shape,lo)]
    blocked|=np.broadcast_to(abs(zs[None,None,:]-4.9)<=1.0,shape)
    for cap in [wire]+rcaps:
        b=cap.val().BoundingBox()
        ix=np.where((xs>=b.xmin-.01)&(xs<=b.xmax+.01))[0]
        iy=np.where((ys>=b.ymin-.01)&(ys<=b.ymax+.01))[0]
        iz=np.where((zs>=b.zmin-.01)&(zs<=b.zmax+.01))[0]
        for i in ix:
            for j in iy:
                for k in iz:
                    if cap.val().isInside(cq.Vector(float(xs[i]),float(ys[j]),float(zs[k])),1e-6):blocked[i,j,k]=True
    labels,n=ndimage.label(~blocked)
    seed=tuple((np.rint(np.array([0.,0.,50.])/pitch).astype(int)-lo).tolist())
    target=int(labels[seed])
    border=np.zeros(shape,dtype=bool)
    border[[0,-1],:,:]=True;border[:,[0,-1],:]=True;border[:,:,[0,-1]]=True
    linked=bool(target and np.any(labels[border]==target))
    r["residual_A70"]={"connected_to_boundary":linked,"pitch_mm":pitch}
    if linked:
        ends=np.argwhere(border&(labels==target))
        graph=MCP(np.where(labels==target,1.,np.inf),fully_connected=False)
        d,_=graph.find_costs([seed],[tuple(x) for x in ends],find_all_ends=False)
        end=tuple(ends[np.argmin(d[tuple(ends.T)])])
        xyz=[[(int(i)+int(l))*pitch for i,l in zip(k,lo)] for k in graph.traceback(end)]
        r["residual_A70"]["path_xyz"]=xyz
        inside=[air.val().isInside(cq.Vector(*p),1e-6) for p in xyz]
        r["residual_A70"]["air_exit_candidates"]=[xyz[i] for i in range(1,len(xyz)) if inside[i-1] and not inside[i]]
    r["limits"]=["No new geometry: exact A70 floor for diagnostic, A67 and all previous STL unchanged","Voxel is not a physical leak test; mesh and virtual cap limitations","Red section outlines show guard bounding boxes, not exact outlines"]
    (OUT/"AUDIT_A72.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
