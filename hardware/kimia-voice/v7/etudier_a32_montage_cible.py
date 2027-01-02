"""A32: correction ciblee A29, gabarits revus, recherche de montage.
Sources: mesures utilisateur PLAN_MONTAGE_V6.md et plans Dayton CE70PR-4/ND65-PR.
Conserver tous les anciens fichiers. Aucun verdict physique.
"""
from pathlib import Path
import math,json
import cadquery as cq
import etude_a22_allonger_arriere_esp as a22
from auditer_a27_assemblage import read,valid,hit,measure,bbox,volume,FILES
a1,a19,v6=a22.a1,a22.a19,a22.v6
HERE=Path(__file__).parent
OUT=HERE/"etude_a32_montage_cible"
OUT.mkdir(exist_ok=True)
def load(p):
    q=cq.importers.importStep(str(p))
    assert valid(q),p
    return q
def B(*a):return a1.B(*a)
def zc(*a):return v6.cylinder(*a)
def yc(*a):return v6.axis_y_cylinder(*a)
def xc(*a):return a1.xcyl(*a)
def export(name,w):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    q=load(p)
    cq.exporters.export(q,str(OUT/(name+".stl")))
    return True
def union(seq):
    a=seq[0]
    for b in seq[1:]:a=a.union(b)
    return a
def path(m,obs,offsets):
    rows=[]
    for d in offsets:
        q=m.translate(d)
        h={n:round(hit(q,w),5) for n,w in obs.items()}
        rows.append({"offset":list(d),"hits":h})
    return {"max":{n:max(r["hits"][n] for r in rows) for n in obs},
        "collisions":[r for r in rows if max(r["hits"].values(),default=0)>.001],
        "n":len(rows),"ok":all(max(r["hits"].values(),default=0)<.001 for r in rows)}
def check(q,obs):return {n:measure(q,w) for n,w in obs.items()}
def maxhit(r):return max(r["max"].values(),default=0)
def hp_model():
    # Nominal manufacturer cutout 63.8; diameter 60 +/-1.2 magnet.
    # User measured 69 max and 59 magnet, 42.5 total; 69 not a cutout.
    # Axial basket shape approximated from drawing, terminals excluded.
    plate=B(0,a1.HP_Y,-.5,70,70,1).edges("|Z").fillet(7)
    a=zc(32.05,3,0,a1.HP_Y,0)
    cone=cq.Workplane("XY").newObject([cq.Solid.makeCone(32.05,24.5,19,
        cq.Vector(0,a1.HP_Y,3),cq.Vector(0,0,1))])
    magnet=zc(30.6,19.5,0,a1.HP_Y,22)
    return union([plate,a,cone,magnet])
def pr_model(sign,conservative=False):
    # Face 1mm measured (old proxy 3mm). The drawing gives Ø52 cutout
    # and depth 20 behind flange; user measured Ø54 max and depth 38
    # with weights. Reserve 5 mm inward travel on weights.
    face=a1.PR_X
    def inw(r,depth,offset=0):
        start=face-offset-depth if sign==1 else -face+offset
        return xc(r,depth,start,a1.PR_Y,a1.PR_Z)
    flange=B(sign*(face+.5),a1.PR_Y,a1.PR_Z,1,64,64)
    throat=inw(26.15,3)
    basket=inw(27 if conservative else 26.15,17,3)
    tail=inw(11,23,20)
    # Front moving cone: independent conservative envelope for operational
    # grille clearance, not a solid occupying all this space during assembly.
    front=xc(25,6,face+1 if sign==1 else -face-7,a1.PR_Y,a1.PR_Z)
    return union([flange,throat,basket,tail]),front
def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    sh=read(FILES["coque"]);ret=read(FILES["support_ecran"])
    ca=load(HERE/"audit_a29_montage/A29_CAISSON_DEGAGEMENT_MONTAGE_ESSAI.step")
    ba=load(HERE/"audit_a29_montage/A29_SOCLE_LEVRE_DEGAGEE_ESSAI.step")
    hp=hp_model()
    prs=[pr_model(s) for s in (-1,1)]
    pr_hi=[pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64)
    z=v6.BODY_TOP+4.8
    xv=zc(50.25,1.1,0,v6.TOP_CENTER_Y,z)
    plugs=[B(0,v6.TOP_CENTER_Y+s*18,z-10,33,8,20).rotate((0,v6.TOP_CENTER_Y+s*18,0),(0,v6.TOP_CENTER_Y+s*18,1),90) for s in (-1,1)]
    obs={"coque":sh,"support_ecran":ret,"ESP":esp,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]}
    r={"revision":"A32","origine":"A29 intacte","liberation_impression":False,
       "gabarits_revises":{},"essais":{},"exports":{}}
    r["gabarits_revises"]["HP"]=check(hp,{"socle":ba,"caisson":ca,"PR1":prs[0][0],"PR2":prs[1][0]})
    for i,(p,f) in enumerate(prs):
        r["gabarits_revises"]["PR"+str(i)]=check(p,{"caisson":ca,"coque":sh,"HP":hp})
        r["gabarits_revises"]["PR"+str(i)+"_excursion_exterieure"]=check(f,{"coque":sh})
    print("A32 GABARITS",json.dumps(r["gabarits_revises"]),flush=True)
    # 1. Find insertion sequence without moving rear bosses. Insert forward
    # of final rear plane, then translate toward the clips at correct Z.
    # Search offsets / alternate final seating descent, test actual solid.
    espobs={"coque":sh,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]}
    r["essais"]["ESP"]=[]
    for front in (0,4,8,12,16,20,24):
        # reverse path final -> forward, then downward; final path first.
        h=path(esp,espobs,[(0,-d,0) for d in range(0,front+1,2)])
        if not h["ok"]:
            r["essais"]["ESP"].append({"avance":front,"translation":h})
            continue
        v=path(esp,espobs,[(0,-front,-d) for d in sorted(set([0,1,2,3,5,8,12]+list(range(15,102,3))))])
        row={"avance":front,"translation":h,"descente":v,"ok":v["ok"]}
        r["essais"]["ESP"].append(row)
        if row["ok"]:break
    print("A32 ESP",[(q["avance"],q.get("ok",False),q["translation"]["max"],q.get("descente",{}).get("max")) for q in r["essais"]["ESP"]],flush=True)
    # 2. PR flange 1 mm and measured body. Check sliding BEFORE changing
    # any screw position; thicker envelope retained as sensitivity.
    steps=sorted(set([0,.5,1,2,3,5,8,12,16,17,19]+list(range(20,105,3))))
    r["essais"]["PR_trajet"]=[path(p,obs,[(0,0,-d) for d in steps]) for p,f in prs]
    print("A32 PR",[q["max"] for q in r["essais"]["PR_trajet"]],flush=True)
    # 3. Correct bore only to fit manufacturer nominal with tolerance and
    # FDM clearance. Do not remove 69mm diameter over the entire socle.
    # Preserve the measured four screw centers, gasket land and base outline.
    r["essais"]["HP_socle"]=[]
    for d in (64.6,65.0):
        trial=ba.cut(zc(d/2,5.4,0,a1.HP_Y,-.2))
        row={"diametre_mm":d,"valid":valid(trial),"bbox":bbox(trial)==bbox(ba),
             "HP":measure(trial,hp),"caisson":measure(trial,ca),"coque":measure(trial,sh),
             "ligament_vis_min_mm":round(math.hypot(27.5,27.5)-d/2-1.7,3)}
        row["ok"]=row["valid"] and row["bbox"] and max(row[k]["intersection_mm3"] for k in ("HP","caisson","coque"))<.001 and row["ligament_vis_min_mm"]>2
        if row["ok"]:
            row["export"]=export("A32_SOCLE_OUVERTURE_HP_ESSAI",trial)
            if row["export"]:ba=trial
        r["essais"]["HP_socle"].append(row)
        if row.get("export"):break
    # 4. PR entry: 52 nominal, add tolerance, retain 8 bosses and blind
    # screw floors, test larger measured body only after first throat.
    r["essais"]["PR_caisson"]=[]
    for d in (53.0,54.0,54.8):
        trial=ca
        for sign in (-1,1):
            start=a1.PR_X-5 if sign==1 else -a1.PR_X-.1
            trial=trial.cut(xc(d/2,5.1,start,a1.PR_Y,a1.PR_Z))
        row={"diametre_mm":d,"valid":valid(trial),"bbox":bbox(trial)==bbox(ca),
             "PR":[measure(trial,p) for p,f in prs],
             "PR_max_mesure":[measure(trial,p) for p in pr_hi],
             "HP":measure(trial,hp),"coque":measure(trial,sh)}
        # No pilot bore may approach new hole with < 2mm ligament.
        row["ligament_pilote_mm"]=round(math.hypot(23,23)-d/2-1.3,3)
        row["ok"]=row["valid"] and row["bbox"] and max([v["intersection_mm3"] for v in row["PR"]+row["PR_max_mesure"]+[row["HP"],row["coque"]]])<.001 and row["ligament_pilote_mm"]>=2
        if row["ok"]:
            row["export"]=export("A32_CAISSON_OUVERTURES_PR_ESSAI",trial)
            if row["export"]:ca=trial
        r["essais"]["PR_caisson"].append(row)
        if row.get("export"):break
    # 5. Screen: preserve front glass seat. Only remove the hidden PCB
    # envelope along its insertion, with .3 radial clearance; no cut
    # beyond the glass diameter (55mm). Lower arc is user's measured
    # no-setback region. Screen stand-offs/side flex need separate check.
    y0=v6.FRONT_Y+.4
    glass=yc(27.5,1,0,y0,v6.SCREEN_Z)
    pcb=yc(25.5,3.2,0,y0+1,v6.SCREEN_Z).union(yc(27.5,3.2,0,y0+1,v6.SCREEN_Z).intersect(B(0,y0+2.6,v6.SCREEN_Z-22,29.5,3.2,20)))
    screen=cq.Workplane("XY").newObject([cq.Compound.makeCompound([glass.val(),pcb.val()])])
    r["essais"]["ecran"]=[]
    for clear in (.2,.35):
        # sweep bore through the seat, keep 1.65mm nominal annular land
        # except the narrow lower arc. Lower sector must support on sides.
        main=yc(25.5+clear,9,0,y0-.4,v6.SCREEN_Z)
        low=yc(27.5+clear,9,0,y0-.4,v6.SCREEN_Z).intersect(B(0,y0+4,v6.SCREEN_Z-22,29.5+2*clear,10,20+2*clear))
        trial=sh.cut(main.union(low))
        route=path(screen,{"coque":trial},[(0,d,0) for d in (-15,-10,-6,-4,-3,-2,-1,-.5,0)])
        row={"jeu_radial_mm":clear,"valid":valid(trial),"bbox":bbox(trial)==bbox(sh),
             "route":route,"support":measure(trial,ret),"caisson":measure(trial,ca),
             "volume_retire_mm3":round(volume(sh.val())-volume(trial.val()),4)}
        # Keep exterior silhouette, but opening is deliberately altered
        # under display. No approval of appearance or glass retention.
        row["ok"]=row["valid"] and row["bbox"] and route["ok"] and max(row[k]["intersection_mm3"] for k in ("support","caisson"))<.001
        if row["ok"]:
            row["export"]=export("A32_COQUE_DEGAGEMENT_ECRAN_ESSAI",trial)
            if row["export"]:sh=trial
        r["essais"]["ecran"].append(row)
        if row.get("export"):break
    # Support screen offset path if straight fails; no geometry changed.
    r["essais"]["support_ecran"]=[]
    for dy in (0,1,2,3,4,5):
        h=path(ret,{"coque":sh,"XVF":xv},[(0,d,0) for d in range(dy+1)])
        if h["ok"]:
            v=path(ret,{"coque":sh,"XVF":xv},[(0,dy,-d) for d in (0,1,2,3,5,8,10,15,20,25,30,40,50,60,70,80,90)])
            row={"offset_y":dy,"horizontal":h,"vertical":v,"ok":v["ok"]}
        else:row={"offset_y":dy,"horizontal":h,"ok":False}
        r["essais"]["support_ecran"].append(row)
        if row["ok"]:break
    # Recheck joint land and corrected assembly. Separate physical unknowns.
    joint=load(HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    under=joint.translate((0,0,-.5))
    r["joint"]={"portee_socle":round(hit(under,ba)/volume(under.val()),6),
                "portee_caisson":round(hit(joint,ca)/volume(joint.val()),6)}
    r["final"]={"coque_caisson":measure(sh,ca),"socle_caisson":measure(ba,ca),
      "socle_coque":measure(ba,sh),"HP":check(hp,{"caisson":ca,"socle":ba,"PR1":prs[0][0],"PR2":prs[1][0]}),
      "PR": [check(p,{"caisson":ca,"coque":sh}) for p,f in prs]}
    r["limites"]=["gabarits approximes, cote HP 69 a localiser sur piece, bornes et cable HP non modelises",
      "PR course des masses et grille a verifier, profil exact de la platine non mesure",
      "chemins discretises, maintien, outil et connectique reels non valides",
      "ecran nappe/entretoises et appui reel non valides; aucune liberation impression"]
    (OUT/"AUDIT_A32.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    print("A32 FINAL",json.dumps({"final":r["final"],"joint":r["joint"],"exports":list(p.name for p in OUT.glob("*.step"))}),flush=True)
if __name__=="__main__":main()
