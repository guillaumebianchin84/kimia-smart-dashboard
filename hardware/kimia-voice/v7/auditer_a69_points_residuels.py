"""A69: targeted verification only. Keep the approved A67 chamber unchanged."""
import math,json
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,volume,bbox
OUT=Path(__file__).parent/"audit_a69_points_residuels"
OUT.mkdir(exist_ok=True)
v=a.v6
def V(w):return volume(w.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a68_montage_global/A68_CAISSON_A67_REFERENCE_NON_LIBERE.step")
    ref=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    sh42=a.load(a.HERE/"audit_a42_toit_xvf/A42_COQUE_XVF_m1_1_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    hp=a.hp_model();B=a.B
    zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    bme=B(0,-52,4,13.5,10.5,19).cut(a.zc(1.5,19.2,-4.25,-54.75,-5.6))
    r={"revision":"A69","source":"A67 STEP from A68; A49/A47 unchanged","liberation_impression":False,"HP":{},"PR":{},"XVF":{},"seal":{}}
    def save(): (OUT/"AUDIT_A69.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    def ih(w,t):
        z=hit(w,t)
        if z>min(V(w),V(t))+.01 or z<-.001:raise ValueError("invalid intersection volume")
        return round(z,6)
    def path(w,obs,offsets):
        rows=[];errs=[]
        for d in offsets:
            m=w.translate(d)
            try:
                h={n:ih(m,t) for n,t in obs.items()}
                if max(h.values(),default=0)>.001:rows.append({"offset":d,"hits":h})
            except Exception as e:errs.append({"offset":d,"error":repr(e)})
        return {"ok":not rows and not errs,"n":len(offsets),"collisions":rows,"errors":errs}
    # HP enters from BELOW, unlike A68. Include chamber and both already
    # installed PRs in the test as requested by the intended sequence.
    ds=sorted(set([0,.1,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,30,40,45,50,60]))
    r["HP"]["bottom_up"]=path(hp,dict(socle=ba,caisson=ca,PR1=prs[0],PR2=prs[1],BME=bme),[(0,0,-d) for d in ds])
    r["HP"]["static"]={n:measure(hp,w) for n,w in dict(socle=ba,caisson=ca,PR1=prs[0],PR2=prs[1]).items()};save()
    # Nominal and measured-majorated PR; compare entire solids at the
    # exact same offsets. Empty intersection is a valid zero, not an
    # attempt to cut a null TopoDS shape.
    for sign in (-1,1):
        ds=[(sign*d,0,0) for d in (0,.25,.5,1,2,3,4,5,6,8,10,12,16,20,24,40,60)]
        nominal=a.pr_model(sign,False)[0];hi=a.pr_model(sign,True)[0]
        row={"nominal":path(nominal,{"caisson":ca},ds),"majorated":[]}
        r["PR"][str(sign)]=row
        for d in ds:
            w=hi.translate(d)
            try:
                old=ih(w,ref);new=ih(w,ca)
                inter=w.val().intersect(ca.val())
                added=0. if new<.001 else volume(inter.cut(ref.val()))
                if added>new+.01:raise ValueError("invalid intersection delta")
                row["majorated"].append({"offset":d,"A42_mm3":old,"A67_mm3":new,"new_region_mm3":round(added,6)})
            except Exception as e:row["majorated"].append({"offset":d,"error":repr(e)})
        row["pilot_backing"]=[]
        for dy in (-23.,23.):
            for dz in (-23.,23.):
                face=sign*a.a1.PR_X
                back=a.xc(1.3,2.,face-5.8 if sign>0 else face+3.8,a.a1.PR_Y+dy,a.a1.PR_Z+dz)
                row["pilot_backing"].append(round(ih(ca,back)/V(back),6))
        save()
    # Independent exact cavity complement. Use the actual A19 wire
    # cylinder axis and oversized seal across its entire length, no
    # assumption that a closed STEP solid means an airtight enclosure.
    _,air,_=a.a19.chamber(0.,54.5,65.)
    domain=B(0,0,52,180,180,120)
    bot=B(0,0,4.9,170,170,2.)
    wire=v.axis_y_cylinder(2.5,24.,0,33.,a.a19.Z_TOP-12)
    rcaps=[a.xc(29.,2.,a.a1.PR_X-1 if s>0 else -a.a1.PR_X-1,a.a1.PR_Y,a.a1.PR_Z) for s in (-1,1)]
    caps=[bot,wire]+rcaps
    def seal(w,cs):
        d=domain.cut(w)
        for c in cs:d=d.cut(c)
        ss=sorted(d.val().Solids(),key=lambda x:x.Volume(),reverse=True)
        rows=[]
        for i,s in enumerate(ss):
            q=cq.Workplane("XY").newObject([s])
            rows.append({"i":i,"vol_ml":round(V(q)/1000.,5),"overlap_nominal_air_ml":round(ih(q,air)/1000.,5),"bbox":bbox(q)})
        return {"bounded_main":any(x["overlap_nominal_air_ml"]>50 for x in rows[1:]),"regions":rows}
    for name,w in (("A42",ref),("A67",ca)):
        r["seal"][name]={"functional_ports":seal(w,caps)};save()
    # Diagnostic whole-plane caps, not parts to print. Partition by
    # elevation to see which region remains connected to the exterior.
    for z in (12.,19.5,32.35,45.,64.,76.,80.,92.5):
        c=B(0,0,z,170,170,.8)
        r["seal"]["A67"]["partition_z_"+str(z)]=seal(ca,caps+[c]);save()
    # Independent voxel connectivity and a shortest open-air path.
    # A 0.5mm grid cannot prove sub-grid airtightness; exact results
    # above remain authoritative when voxelization cannot resolve a leak.
    try:
        import numpy as np
        import trimesh
        from scipy import ndimage
        from skimage.graph import MCP
        pitch=.5
        w=ca.val().BoundingBox()
        lo=np.floor(np.array([w.xmin-4,w.ymin-4,w.zmin-4])/pitch).astype(int)
        hi=np.ceil(np.array([w.xmax+4,w.ymax+4,w.zmax+4])/pitch).astype(int)
        shape=tuple((hi-lo+1).tolist())
        blocked=np.zeros(shape,dtype=bool)
        def raster(obj,mask):
            for sol in obj.val().Solids():
                verts,faces=sol.tessellate(.12)
                mesh=trimesh.Trimesh(vertices=[(p.x,p.y,p.z) for p in verts],faces=faces,process=True)
                vg=mesh.voxelized(pitch)
                pts=np.rint(vg.points/pitch).astype(int)-lo
                good=np.all((pts>=0)&(pts<np.array(shape)),axis=1)
                pts=pts[good]
                mask[tuple(pts.T)]=True
        raster(ca,blocked)
        # Fill cap volumes analytically at voxel centers to avoid
        # introducing mesh cap boundary holes in the diagnostic.
        xs,ys,zs=[(np.arange(n)+l)*pitch for n,l in zip(shape,lo)]
        X=xs[:,None,None];Y=ys[None,:,None];Z=zs[None,None,:]
        blocked|=np.broadcast_to(abs(Z-4.9)<=1.0,shape)
        # actual wire from Y33 through rear: use CAD cap surface and
        # filled voxels from its real bbox/cylinder centreline.
        for c in [wire]+rcaps:
            bb=c.val().BoundingBox()
            ix=np.where((xs>=bb.xmin-.01)&(xs<=bb.xmax+.01))[0]
            iy=np.where((ys>=bb.ymin-.01)&(ys<=bb.ymax+.01))[0]
            iz=np.where((zs>=bb.zmin-.01)&(zs<=bb.zmax+.01))[0]
            for i in ix:
                for j in iy:
                    for k in iz:
                        if c.val().isInside(cq.Vector(float(xs[i]),float(ys[j]),float(zs[k])),1e-6):blocked[i,j,k]=True
        free=~blocked
        lab,n=ndimage.label(free)
        seed=tuple((np.rint(np.array([0.,0.,50.])/pitch).astype(int)-lo).tolist())
        target=int(lab[seed])
        border=np.zeros(shape,dtype=bool)
        border[[0,-1],:,:]=True;border[:,[0,-1],:]=True;border[:,:,[0,-1]]=True
        linked=bool(target and np.any(lab[border]==target))
        vr={"pitch_mm":pitch,"seed_xyz":[0,0,50],"seed_label":target,"connected_to_boundary":linked}
        if linked:
            ends=np.argwhere(border&(lab==target))
            cost=np.where(lab==target,1.,np.inf)
            graph=MCP(cost,fully_connected=False)
            distances,_=graph.find_costs([seed],[tuple(x) for x in ends],find_all_ends=False)
            vals=distances[tuple(ends.T)]
            end=tuple(ends[np.argmin(vals)])
            trace=graph.traceback(end)
            xyz=[[(int(i)+int(l))*pitch for i,l in zip(k,lo)] for k in trace]
            vr["path_xyz"]=xyz
            statuses=[air.val().isInside(cq.Vector(*p),1e-6) for p in xyz]
            vr["nominal_air_exit_candidates"]=[xyz[i] for i in range(1,len(xyz)) if statuses[i-1] and not statuses[i]]
        r["seal"]["voxel_diagnostic_A67"]=vr;save()
    except Exception as e:
        r["seal"]["voxel_error"]=repr(e);save()
    # XVF: compare the previous A42 shell and A49 at identical positions,
    # including edge envelopes. Try modest translations and tilts on
    # the rigid PCB plus one connector hypothesis, never alter shell here.
    def radbox(theta,width,length,outer,height):
        return B(0,-(outer-length/2),zpcb-height/2,width,length,height).rotate((0,0,0),(0,0,1),theta+90).translate((0,cy,0))
    def mods(m):
        return [radbox(0,10,8,54.25,3.41),radbox(m*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1),radbox(90,5,4,52.25,3.7),radbox(-90,5,4,52.25,3.7),radbox(180,18.5,23,50.25,4.56)]
    levels=(0,.25,.5,1,2,4,6,8,12,16,20,24,28,32,36,40,44,48,52,60,70,80,90,100,108)
    for name,shell in (("A42",sh42),("A49",sh)):
        r["XVF"][name]={"disk":path(xv,{"coque":shell},[(0,0,-d) for d in levels]),"edges":{}}
        for i,part in enumerate(mods(-1)):
            r["XVF"][name]["edges"][str(i)]=path(part,{"coque":shell},[(0,0,-d) for d in levels])
        save()
    # Rigid paths: same transform of PCB, all edge modules and one
    # connector, separately for both mirrored hypotheses. Use fast
    # critical-height screen before full check; do not certify tilt on
    # an unmeasured board or cable. Keep final placement fixed.
    r["XVF"]["alternate_paths"]={}
    for m in (-1,1):
        board=[xv]+mods(m)+[plugs[(m+1)//2]]
        row={"tested":[],"selected":None};r["XVF"]["alternate_paths"][str(m)]=row
        for dx,dy,ax,deg in [(0,0,0,0),(0,.75,0,0),(0,-.75,0,0),(.75,0,0,0),(-.75,0,0,0),(0,0,0,2),(0,0,0,-2),(0,0,1,2),(0,0,1,-2),(0,.75,0,3),(0,-.75,0,-3),(0,0,0,5),(0,0,0,-5)]:
            def check(ds):
                center=(0,cy,zpcb);axis=(1,cy,zpcb) if ax==0 else (0,cy+1,zpcb)
                for d in ds:
                    f=min(1.,d/10.)
                    for i,p in enumerate(board):
                        t=p.rotate(center,axis,deg*f).translate((dx*f,dy*f,-d))
                        z=ih(t,sh)
                        if z>.001:return {"ok":False,"offset_z":-d,"part":i,"mm3":z}
                return {"ok":True,"n":len(ds)}
            trial={"dx":dx,"dy":dy,"axis":ax,"tilt_deg":deg,"pre":check((0,12,16,24,40,52,90))}
            row["tested"].append(trial)
            if trial["pre"]["ok"]:
                trial["full"]=check(levels)
                if trial["full"]["ok"]:row["selected"]=trial;save();break
            save()
    r["limits"]=["A67 geometry unchanged; no print release","HP and PR manufacturer profiles simplified; actual tolerances and cable not modeled","voxel result is diagnostic only; virtual seals do not demonstrate physical airtightness","XVF edge and plug envelopes are approximations; alternate sampled trajectories not physically certified"]
    save()
if __name__=="__main__":main()
