"""A69: targeted verification only. Keep the approved A67 chamber unchanged."""
import math,json
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,volume,bbox
OUT=Path(__file__).parent/"audit_a76_xvf_incline"
OUT.mkdir(exist_ok=True)
v=a.v6
def V(w):return volume(w.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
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
    def radbox(theta,width,length,outer,height):
        return B(0,-(outer-length/2),zpcb-height/2,width,length,height).rotate((0,0,0),(0,0,1),theta+90).translate((0,cy,0))
    def mods(m):
        return [radbox(0,10,8,54.25,3.41),radbox(m*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1),radbox(90,5,4,52.25,3.7),radbox(-90,5,4,52.25,3.7),radbox(180,18.5,23,50.25,4.56)]
    # Search backwards from installed pose, with strong variable tilt.
    # Mesh collision screening via FCL, exact CAD verification of path.
    import numpy as np
    import trimesh
    from scipy.spatial.transform import Rotation
    import heapq
    center=np.array([0.,cy,zpcb])
    def mesh(w):
        vs,fs=w.val().tessellate(.12)
        return trimesh.Trimesh(vertices=[(p.x,p.y,p.z) for p in vs],faces=fs,process=True)
    manager=trimesh.collision.CollisionManager()
    manager.add_object("shell",mesh(sh))
    r={"revision":"A76","geometry_changed":False,"hypotheses":{}}
    def save(): (OUT/"AUDIT_A76.json").write_text(json.dumps(r,indent=2)+"\n")
    for m in (-1,1):
        parts=[xv]+mods(m)+[plugs[(m+1)//2]]
        bm=trimesh.util.concatenate([mesh(w) for w in parts])
        row={"selected":None};r["hypotheses"][str(m)]=row
        cache={}
        def matrix(s):
            d,x,y,rx,ry=s
            R=Rotation.from_euler("xy",[rx,ry],degrees=True).as_matrix()
            T=np.eye(4);T[:3,:3]=R;T[:3,3]=center-R@center+[x,y,-d]
            return T
        def free(s):
            if s not in cache:cache[s]=not manager.in_collision_single(bm,transform=matrix(s))
            return cache[s]
        # Beam search in 2 mm depth layers, allowing translation and
        # rotation simultaneously. Up to 60 degrees around either axis.
        beam=[((0,0,0,0,0),[])]
        for d in range(2,161,2):
            candidates={}
            for prev,path0 in beam:
                _,x,y,rx,ry=prev
                for dx,dy,da,db in [(0,0,0,0),(2,0,0,0),(-2,0,0,0),(0,2,0,0),(0,-2,0,0),(0,0,5,0),(0,0,-5,0),(0,0,0,5),(0,0,0,-5),(0,2,5,0),(0,-2,-5,0),(2,0,0,5),(-2,0,0,-5)]:
                    s=(d,x+dx,y+dy,rx+da,ry+db)
                    if abs(s[1])>20 or abs(s[2])>20 or math.hypot(s[3],s[4])>65 or s in candidates:continue
                    mid=tuple((u+v)/2 for u,v in zip(prev,s))
                    if free(s) and free(mid):candidates[s]=path0+[prev]
            if not candidates:row["blocked_depth_mm"]=d;break
            def score(s):return abs(s[1])+abs(s[2])+.15*(abs(s[3])+abs(s[4]))
            beam=sorted(candidates.items(),key=lambda z:score(z[0]))[:180]
            if d>=150:
                row["mesh_path"]=beam[0][1]+[beam[0][0]];break
        row["mesh_tests"]=len(cache);save()
        if "mesh_path" not in row:continue
        route=row["mesh_path"];errors=[];minimum=999.
        for u,vv in zip(route,route[1:]):
            for f in (0,.25,.5,.75,1):
                d,x,y,rx,ry=[a0+(b0-a0)*f for a0,b0 in zip(u,vv)]
                for i,p in enumerate(parts):
                    t=p.rotate(tuple(center),tuple(center+[1,0,0]),rx).rotate(tuple(center),tuple(center+[0,1,0]),ry).translate((x,y,-d))
                    h=ih(t,sh)
                    if h>.001:errors.append({"pose":[d,x,y,rx,ry],"part":i,"mm3":h})
                    minimum=min(minimum,t.val().distance(sh.val()))
        row["exact_collisions"]=errors;row["minimum_gap_mm"]=minimum
        row["max_tilt_deg"]=max(math.hypot(s[3],s[4]) for s in route)
        if not errors:row["selected"]=route
        save()
    r["limits"]=["Approximate connector envelopes; sampled path, not physical proof","No shell or chamber modification"]
    save()
if __name__=="__main__":main()
