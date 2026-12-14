"""A49: Y-shaped reinforcement and circular visible screen recess.
Independent candidate from A46, no previous geometry overwritten.
"""
import json, math, itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a49_ecran_y"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def V(w):return volume(w.val())
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clear(h):return max(h.values(),default=0)<.001
def save(r): (OUT/"AUDIT_A49.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a42_toit_xvf/A42_CAISSON_TOIT_075_ESSAI.step")
    sh=a.load(a.HERE/"audit_a46_ecran_integre/A46_COQUE_ECRAN_INTEGRE_ESSAI.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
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
    bme=B(0,-52,-5.5+19/2,13.5,10.5,19)
    bme=bme.cut(a.zc(1.5,19.2,-4.25,-54.75,-5.6))
    obs=dict(caisson=ca,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1],BME=bme,ecran=screen)
    r={"revision":"A49","source":"A46+A47+A42","liberation_impression":False,"trials":[],"selection":None,"mounts":pts}
    # Make visible mouth round Ø55.4; leave the rear PCB relief intact.
    # Limit cut to rear glass plane, never cut the entire seating land.
    recess=cyl(27.7,2.15,-.5)
    front=sh.cut(recess)
    # Check material just outside the new visible circle in 24 sectors.
    # Any previously overcut area is reported; do not silently fill it.
    def ring_report(q):
        rows=[]
        for off in (.1,.65,1.1):
            ring=cyl(28.0,.1,off).cut(cyl(27.7,.1,off))
            vals=[]
            for i in range(24):
                ang=2*math.pi*i/24
                xx=27.85*math.cos(ang);zz=z+27.85*math.sin(ang)
                probe=ring.intersect(B(xx,y+off+.05,zz,1.5,.1,1.5))
                vals.append(round(hit(probe,q)/V(probe),4) if V(probe)>1e-8 else None)
            rows.append({"depth":off,"coverage":vals})
        return rows
    witness=cyl(27.5,.1,1.65).cut(cyl(25.5,.1,1.65))
    r["face"]={"diametre_visible_mm":55.4,"profondeur_arriere_mm":1.65,
      "removed_mm3":round(V(sh)-V(front),5),"ring_before":ring_report(sh),"ring_after":ring_report(front),
      "seat_before":round(hit(witness,sh)/V(witness),5),"seat_after":round(hit(witness,front)/V(witness),5)}
    save(r)
    if not valid(front) or bbox(front)!=bbox(sh) or r["face"]["seat_after"]+0.001<r["face"]["seat_before"]:
        r["reject"]="face_or_seat";save(r);return
    # Retain three outer radial anchors; join their screw bosses by
    # three ribs to a shared hub. All ribs behind brass standoffs.
    for width,depth,center_shift in itertools.product((4.5,5.5,3.5),(3.,2.5,2.),(0.,-3.,3.)):
        row={"rib_width_mm":width,"rib_depth_mm":depth,"hub_z":z+center_shift}
        r["trials"].append(row)
        hubz=z+center_shift
        parts=[cyl(width*.65,depth,tip,0,hubz)]
        cuts=[];tools=[];overlaps=[]
        for x,zz in pts:
            mid=(x/2,y+tip+depth/2,(zz+hubz)/2)
            length=math.hypot(x,zz-hubz)
            ang=-math.degrees(math.atan2(zz-hubz,x))
            arm=B(*mid,length+2.,depth,width).rotate(mid,(mid[0],mid[1]+1,mid[2]),ang)
            # positive overlap with existing screw boss after hole cut
            cut=cyl(1.2,depth+.2,tip-.1,x,zz)
            boss=cyl(3.7,depth,tip,x,zz).cut(cut)
            overlaps.append(round(hit(arm,boss),5))
            parts.append(arm)
            cuts.append(cut)
            tools.append(cyl(2.2,24,tip+3.,x,zz))
        row["overlap_boss_mm3"]=overlaps
        if min(overlaps)<2.:row["reject"]="boss";continue
        ribs=a.union(parts)
        for cut in cuts:ribs=ribs.cut(cut)
        row["rib_hits"]=hits(ribs,obs)
        if not clear(row["rib_hits"]):row["reject"]="rib_collision";save(r);continue
        candidate=front.union(ribs)
        for cut in cuts:candidate=candidate.cut(cut)
        row["valid"]=valid(candidate);row["bbox_preserved"]=bbox(candidate)==bbox(sh)
        row["solids"]=len(candidate.val().Solids())
        row["new_plastic_mm3"]=round(V(candidate)-V(front),5)
        row["final_hits"]=hits(candidate,obs)
        row["tool_hits"]=[round(hit(t,candidate),5) for t in tools]
        if not(row["valid"] and row["bbox_preserved"] and row["solids"]==1 and clear(row["final_hits"]) and max(row["tool_hits"])<.001):
            row["reject"]="static";save(r);continue
        row["screen_path"]=a.path(screen,{"coque":candidate},[(0,-i/4,0) for i in range(81)])
        if not row["screen_path"]["ok"]:row["reject"]="screen_insertion";save(r);continue
        row["assembly_path"]=a.path(ca,dict(coque=candidate,ecran=screen,ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1]),[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,24,40,60,80,100,108)])
        if not row["assembly_path"]["ok"]:row["reject"]="equipped_shell_path";save(r);continue
        p=OUT/"A49_COQUE_ECRAN_Y_ESSAI.step"
        cq.exporters.export(candidate,str(p));a.load(p)
        cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
        cq.exporters.export(cq.Compound.makeCompound([candidate.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A49_VUE_ECLATEE_3_PIECES.stl"),tolerance=.13,angularTolerance=.15)
        row["export"]=True;r["selection"]=row;save(r);break
    r["limits"]=["visual circularity to confirm on actual STL and ring report; rear lower PCB relief retained","Y ribs nominal, physical stiffness and FDM printing not proven","screen flex and screw engagement not modeled","paths discrete; no print release; A46/A47 untouched"]
    save(r);print("A49",r["selection"],flush=True)
if __name__=="__main__":main()
