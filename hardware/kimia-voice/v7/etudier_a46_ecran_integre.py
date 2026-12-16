"""A46: separate candidate, keep A43/A45 untouched.
Replace full ring by three shell-connected short radial supports.
Preserve screen glass seat, original three M2 coordinates and front insertion.
No automatic removal of existing shell bosses or print release.
"""
import json, math,itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a46_ecran_integre"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def save(r): (OUT/"AUDIT_A46.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clear(h):return max(h.values(),default=0)<.001
def export(w,name):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    a.load(p)
    cq.exporters.export(w,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
    return True
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a43_integration/A43_COQUE_OUIES_BME_FERMEES_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"audit_a43_integration/A43_SOCLE_BME_AVANT_ESSAI.step")
    hp=a.hp_model();prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=a.zc(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    y=v.FRONT_Y;z=v.SCREEN_Z;tip=8.85
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    obs=dict(caisson=ca,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1])
    r={"revision":"A46","source":"A43","liberation_impression":False,"mounts":pts,"trials":[],"selection":None,"baseline_retainer_mm3":round(V(ret),4)}
    # Straight radial arms at back of module. Short anchor columns
    # outside diameter 55 run forward to existing inner facade.
    # Preserve the screen-side access from front and rear M2 tool axis.
    for width,radius,depth in itertools.product((5.5,7.,8.5),(32.,34.,36.),(3.,4.)):
        arms=[];anchors=[];tools=[];cuts=[]
        row={"arm_width_mm":width,"anchor_radius_mm":radius,"arm_depth_mm":depth}
        r["trials"].append(row)
        for x,zz in pts:
            ux,uz=x,zz-z
            rr=math.hypot(ux,uz)
            ux,uz=ux/rr,uz/rr
            ex,ez=radius*ux,z+radius*uz
            length=math.hypot(ex-x,ez-zz)
            ang=-math.degrees(math.atan2(ez-zz,ex-x))
            mid=((x+ex)/2,y+tip+depth/2,(zz+ez)/2)
            arm=B(*mid,length+1.5,depth,width).rotate(mid,(mid[0],mid[1]+1,mid[2]),ang)
            anchor=cyl(max(3.2,width/2),tip+depth-2.,2.,ex,ez)
            boss=cyl(3.7,depth,tip,x,zz)
            arms.append(arm.union(anchor).union(boss))
            anchors.append(anchor)
            cuts.append(cyl(1.2,depth+.2,tip-.1,x,zz))
            tools.append(cyl(2.2,24,tip+depth,x,zz))
        row["anchor_overlap_mm3"]=[round(hit(w,sh),5) for w in anchors]
        if min(row["anchor_overlap_mm3"])<2.:
            row["reject"]="ancrage";continue
        support=a.union(arms)
        for c in cuts:support=support.cut(c)
        row["support_hits"]=hits(support,dict(obs,ecran=screen))
        if not clear(row["support_hits"]):row["reject"]="collision";continue
        # Keep the original three mounting points at Y+8.85; these
        # contacts are intentionally zero gap, not physical clamp proof.
        candidate=sh.union(support)
        for c in cuts:candidate=candidate.cut(c)
        row["valid"]=valid(candidate)
        row["bbox_preserved"]=bbox(candidate)==bbox(sh)
        if not row["valid"] or not row["bbox_preserved"]:row["reject"]="solid";continue
        row["added_mm3"]=round(V(candidate)-V(sh),5)
        row["plastic_saved_vs_ring_mm3"]=round(V(ret)-row["added_mm3"],5)
        row["final_hits"]=hits(candidate,dict(obs,ecran=screen))
        row["tool_hits"]=[round(hit(t,candidate),5) for t in tools]
        if not clear(row["final_hits"]) or max(row["tool_hits"])>.001:
            row["reject"]="final_tool";continue
        row["screen_path"]=a.path(screen,{"coque":candidate},[(0,-i/4,0) for i in range(81)])
        if not row["screen_path"]["ok"]:row["reject"]="screen_insertion";save(r);continue
        row["assembly_path"]=a.path(ca,dict(coque=candidate,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
        if not row["assembly_path"]["ok"]:row["reject"]="equipped_shell_path";save(r);continue
        row["candidate"]=True
        if row["plastic_saved_vs_ring_mm3"]>0:
            row["export"]=export(candidate,"A46_COQUE_ECRAN_INTEGRE_ESSAI")
            if row["export"]:
                r["selection"]=row
                cq.exporters.export(cq.Compound.makeCompound([w.val() for w in (candidate,screen,ca)]),str(OUT/"A46_CONTEXTE_ECRAN.stl"),tolerance=.15,angularTolerance=.15)
                save(r);break
        save(r)
    r["limitations"]=["three integrated radial arms, existing shell bosses not automatically removed","screen flex, brass insert engagement and FDM support/strength must be checked","no claim of extra acoustic volume until measured with new swept envelope","A43 remains candidate reference; no print release"]
    save(r);print("A46",r["selection"],flush=True)
if __name__=="__main__":main()
