"""A37: independent diagnostic on unchanged A32/A34 STEP parts.
No geometry is approved or overwritten. All additional envelopes labelled
as measured dimensions or hypotheses. Export exploded visualisation only.
"""
import json, math, itertools, hashlib
from pathlib import Path
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a37_contre_audit"
OUT.mkdir(exist_ok=True)
v=a.v6

def nearest(w,q):
    d=BRepExtrema_DistShapeShape(w.val().wrapped,q.val().wrapped)
    d.Perform()
    if not d.IsDone(): raise RuntimeError("distance calculation failed")
    def xyz(p):return [round(p.X(),5),round(p.Y(),5),round(p.Z(),5)]
    return {"distance_mm":round(d.Value(),6),"n":d.NbSolution(),
       "points":[{"p1":xyz(d.PointOnShape1(i)), "p2":xyz(d.PointOnShape2(i)),
          "support1":str(d.SupportTypeShape1(i)),"support2":str(d.SupportTypeShape2(i))}
          for i in range(1,min(d.NbSolution(),40)+1)]}
def check(w,obs):
    return {k:measure(w,q) for k,q in obs.items()}
def moved(w,d):return w.translate(tuple(d))
def bb_overlap(w,q):
    x=w.val().BoundingBox();y=q.val().BoundingBox()
    return all(getattr(x,k+"max")>=getattr(y,k+"min") and getattr(y,k+"max")>=getattr(x,k+"min") for k in "xyz")
def collision(w,obs):
    return {k:round(hit(w,q),6) for k,q in obs.items() if bb_overlap(w,q)}
def clean(w,obs):
    return all(x<.001 for x in collision(w,obs).values())
def route(w,obs,offsets):
    result=[]
    for d in offsets:
        q=moved(w,d); h=collision(q,obs)
        if max(h.values(),default=0)>=.001:result.append({"offset":d,"hits":h})
    return {"n":len(offsets),"ok":not result,"collisions":result}
def xyrot(x,y,deg):
    t=math.radians(deg);return (x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t)+v.TOP_CENTER_Y)
def rotpart(w,deg):return w.rotate((0,v.TOP_CENTER_Y,0),(0,v.TOP_CENTER_Y,1),deg)
def localbox(x,y,z,sx,sy,sz,deg):
    return rotpart(a.B(x,y+v.TOP_CENTER_Y,z,sx,sy,sz),deg)

def checkpoint(r,name):
    (OUT/(name+".json")).write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")

def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    paths={"coque":"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step",
        "support_ecran":"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step",
        "caisson":"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step",
        "socle":"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step"}
    parts={k:a.load(a.HERE/p) for k,p in paths.items()}
    sh,ret,ca,ba=(parts[k] for k in paths)
    hp=a.hp_model(); prs=[a.pr_model(s) for s in (-1,1)]
    esp=a.B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8
    xv=a.zc(50.25,1.1,0,v.TOP_CENTER_Y,zpcb)
    y=v.FRONT_Y;z=v.SCREEN_Z
    pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
    def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
    glass=cyl(27.5,1,.65)
    pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(a.B(0,y+3.25,z-22,29.5,3.2,20)))
    screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
    obs=dict(parts,HP=hp,PR_gauche=prs[0][0],PR_droit=prs[1][0],ESP=esp,XVF=xv,ecran=screen)
    r={"revision":"A37","liberation_impression":False,"pieces":{k:{"sha256":hashlib.sha256((a.HERE/p).read_bytes()).hexdigest(),"valid":valid(parts[k]),"bbox":bbox(parts[k])} for k,p in paths.items()}}
    # Locate both sides of the actual minimum; a Z-only gap may not vary in XY.
    r["jeu_coque_caisson"]={"nominal":nearest(sh,ca),"tests":[]}
    variations=[]
    for d in (.1,.25,.5):
        for axis in (0,1,2):
            for sign in (-1,1):
                v0=[0.,0.,0.];v0[axis]=sign*d;variations.append(("translation",v0,moved(ca,v0)))
    for axis in ((1,0,0),(0,1,0),(0,0,1)):
        for deg in (-.25,.25,-.5,.5):
            center=(0,0,51.4);end=tuple(x+y for x,y in zip(center,axis))
            variations.append(("rotation",[list(axis),deg],ca.rotate(center,end,deg)))
    for typ,params,q in variations:
        iv=hit(sh,q);row={"type":typ,"parameters":params,"intersection_mm3":round(iv,6)}
        if iv>=.001:
            row["regions"]=[{"bbox":bbox(cq.Workplane("XY").newObject([s])),"volume":s.Volume()}
              for s in sh.val().intersect(q.val()).Solids() if s.Volume()>1e-6]
        r["jeu_coque_caisson"]["tests"].append(row)
        print("A37 perturbation",typ,params,round(iv,6),flush=True)
    checkpoint(r,"01_JEU_ET_PERTURBATIONS")
    # Clearance during insertion: nominal tests only, not a continuous sweep.
    r["jeu_trajet_caisson"]=[]
    for dz in [0,.25,.5,1,2,3,5,8,12,16,20,30,40,50,60,70,80,90,100]:
        q=moved(ca,(0,0,-dz))
        iv=hit(sh,q)
        r["jeu_trajet_caisson"].append({"descente_mm":dz,"intersection_mm3":round(iv,6)})
    checkpoint(r,"02_TRAJET_CAISSON")
    print("A37 clearance",r["jeu_coque_caisson"]["nominal"],flush=True)
    # XVF edge geometry: measured protrusion 4 mm USB/jack, 2 mm buttons.
    # USB centred on local -Y, jack offset +/-17 mm ambiguity (view side).
    # Widths/depths of edge components, button angles and mating plug are
    # exploratory, not manufacturer CAD. No automatic shell cut.
    r["XVF"]={"assumptions":{"board":[100.5,1.1],"underside_depth_estimated":15,
       "usb_jack_protrusion":4,"button_protrusion":2,"jack_offset":17,
       "usb_width_proxy":10,"jack_width_proxy":12,"edge_depth_proxy":6,
       "buttons_angles_unknown":True,"plug_33x8x20_sides_hypothetical":True},
       "cases":[]}
    xobs={k:q for k,q in obs.items() if k!="XVF"}
    # A26 shell fixes holes in rotation 90 degrees; 270 is comparative only.
    for angle in (90,270):
        for js in (-1,1):
            # Put jack on circular edge at its measured lateral offset.
            jackx=17*js; edge=math.sqrt(50.25**2-jackx**2)
            usb=localbox(0,-50.25-1,zpcb-2,10,6,6,angle)
            jack=localbox(jackx,-edge-1,zpcb-3,12,6,8,angle)
            edgeparts={"USB_C":usb,"jack":jack}
            # Button locations unknown: test a sparse angular sensitivity,
            # not all positions as if they were actual buttons.
            button_sensitivity=[]
            for theta in range(0,360,45):
                t=math.radians(theta)
                b=localbox(51.25*math.cos(t),51.25*math.sin(t),zpcb-1,4,4,4,angle)
                button_sensitivity.append({"angle_local":theta,"hits":collision(b,xobs)})
            for ps in (-1,1):
                plug=localbox(ps*18,0,zpcb-10,33,8,20,angle)
                items=dict(edgeparts,prise=plug,PCB=xv)
                row={"angle":angle,"jack_sign":js,"plug_sign":ps,
                     "holes_xy":[xyrot(x,y,angle) for x,y in ((-21.355,24.5),(21.355,24.5),(0,-34))],
                     "micro_xy":[xyrot(x,y,angle) for x,y in itertools.product((-33,33),repeat=2)],
                     "static":{n:check(w,xobs) for n,w in items.items()},
                     "button_sensitivity":button_sensitivity,
                     "insertion_shell":{n:route(w,{"coque":sh},[(0,0,-d) for d in (0,.25,.5,1,2,3,5,8,12,16,20,30,40,50,60,70,80,90,100,108)]) for n,w in items.items()}}
                r["XVF"]["cases"].append(row)
                checkpoint(r,"03_XVF")
    print("A37 XVF cases",len(r["XVF"]["cases"]),flush=True)
    # BME exact connected bounding box, scan near inherited left vents
    # x=-64,y=2,z=26/32/38. Keep inside outer profile and away from PRs.
    # Candidate scan is axis-aligned and restricted to that zone.
    bobs=dict(obs)
    candidates=[]; tested=0
    for dims in sorted(set(itertools.permutations((13.5,10.5,19.)))):
        for bx,by,bz in itertools.product((-51.,-47.,-43.),(-4.,2.,8.),(26.,32.,38.,44.)):
            if not v.PROFILE.buffer(-.8).contains(a.a1.box(bx-dims[0]/2,by-dims[1]/2,bx+dims[0]/2,by+dims[1]/2)):continue
            w=a.B(bx,by,bz,*dims);tested+=1
            if not clean(w,bobs):continue
            # Verify path of BME from bottom with caisson temporarily absent.
            br=route(w,{k:q for k,q in bobs.items() if k not in ("caisson","socle","HP","PR_gauche","PR_droit")},[(0,0,-d) for d in (0,2,5,10,15,20,25,30,40,50)])
            # proximity to vent zone is only a ranking, not proof of airflow
            m=check(w,{"coque":sh,"caisson":ca,"HP":hp,"ESP":esp})
            score=abs(bx+54)+abs(by-2)+min(abs(bz-j) for j in (26,32,38))
            candidates.append({"center":[bx,by,bz],"dims":list(dims),"score_vent_proximity":score,"clearances":m,"route":br})
    candidates.sort(key=lambda c:(not c["route"]["ok"],c["score_vent_proximity"]))
    r["BME"]={"vent_centers":[[-64,2,z] for z in (26,32,38)],"connected_dims":[13.5,10.5,19],
             "tested":tested,"candidates":candidates,"holder_not_designed":True,"airflow_not_proven":True}
    checkpoint(r,"04_BME")
    print("A37 BME",tested,len(candidates),flush=True)
    # Full size PR sensitivity and movement inside the chamber. Existing
    # high-envelope includes conservative 5mm rear travel but not screw heads.
    r["PR_conservateur"]=[check(a.pr_model(s,True)[0],{"caisson":ca,"coque":sh,"HP":hp,
          "ESP":esp,"ecran":screen,"socle":ba,"support":ret}) for s in (-1,1)]
    # Visualization: four original printed parts + proxies. Keep separate
    # exploded offsets so the components are visible (not printable).
    bme=a.B(*candidates[0]["center"],*candidates[0]["dims"]) if candidates else a.B(44,35,-5,13.5,10.5,6)
    acrylic=a.zc(53,1.5,0,v.TOP_CENTER_Y,v.BODY_TOP+v.TOP_H-1.5)
    models=[("coque",sh,(0,0,155)),("support_ecran",ret,(0,-95,0)),("caisson",ca,(0,0,0)),
       ("socle",ba,(0,0,-55)),("HP_proxy",hp,(0,0,-120)),("PR_gauche_proxy",prs[0][0],(-78,0,0)),
       ("PR_droit_proxy",prs[1][0],(78,0,0)),("ESP_proxy",esp,(0,85,0)),
       ("XVF_PCB",xv,(0,0,115)),("ecran_proxy",screen,(0,-145,0)),("BME_proxy",bme,(-90,45,0)),
       ("plexi_proxy",acrylic,(0,0,195))]
    visual=cq.Compound.makeCompound([moved(w,d).val() for _,w,d in models])
    cq.exporters.export(visual,str(OUT/"A37_VUE_ECLATEE_COMPOSANTS_GABARITS.stl"),tolerance=.15,angularTolerance=.15)
    r["visualisation"]=[{"name":n,"shift":d} for n,w,d in models]
    r["limites"]=["diagnostic no geometry changed","XVF edge widths, button positions, plugs and wire exits not exact","BME holder, air path and connector service not validated","screen side flex, tools and screws, HP terminals, joint compression and FDM not validated","visualisation uses proxies not vendor CAD"]
    (OUT/"AUDIT_A37.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
    (OUT/"README.md").write_text("# A37 — contre-audit\n\n[Vue éclatée avec gabarits](A37_VUE_ECLATEE_COMPOSANTS_GABARITS.stl) · [Rapport](AUDIT_A37.json).\n\nQuatre pièces mécaniques A32/A34, composants représentés par gabarits et plexiglas indicatif. BME latéral uniquement si candidat détecté, sinon hypothèse A35 sous socle. Aucun changement de géométrie, vis/câbles non représentés, aucune libération impression.\n",encoding="utf-8")
if __name__=="__main__":main()
