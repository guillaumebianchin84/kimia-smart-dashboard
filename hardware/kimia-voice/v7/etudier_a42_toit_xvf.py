"""A42: produce actual candidate STEP geometry, independently of A32/A34.
A38 showed 0.4875mm global gap with .75mm roof reduction, not a failure
of assembly. Preserve the existing outer profile and three XVF supports.
XVF component shapes are A39 approximations, not a vendor STEP model.
"""
import json, math, itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a42_toit_xvf"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(*x):return a.zc(*x)
def save(r): (OUT/"AUDIT_A42.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
def export(w,name):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    a.load(p)
    cq.exporters.export(w,str(p.with_suffix(".stl")),tolerance=.13,angularTolerance=.15)
    return True
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clear(h):return max(h.values(),default=0)<.001
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
    sh=a.load(a.HERE/"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step")
    ret=a.load(a.HERE/"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step")
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model(); prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);zpcb=v.BODY_TOP+4.8;cy=v.TOP_CENTER_Y
    xv=Z(50.25,1.1,0,cy,zpcb)
    plugs=[B(0,cy+s*18,zpcb-10,33,8,20).rotate((0,cy+s*18,0),(0,cy+s*18,1),90) for s in (-1,1)]
    obs=dict(coque=sh,support=ret,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,prise1=plugs[0],prise2=plugs[1])
    r={"revision":"A42","liberation_impression":False,"roof":{},"XVF":{"trials":[],"selection":None}}
    split=93.7;d=.75
    lo=ca.intersect(B(0,0,(split-10)/2,300,300,split+10))
    hi=ca.intersect(B(0,0,(120+split)/2,300,300,120-split))
    trial=lo.union(hi.translate((0,0,-d)))
    roof={"delta":d,"valid":valid(trial),"interfaces":{n:measure(trial,w) for n,w in obs.items()},
        "joint":round(hit(joint,trial)/volume(joint.val()),6)}
    # Exact check that no material below the overlap band was changed.
    lower_mask=B(0,0,40,300,300,100).translate((0,0,2.9))
    # lower mask max Z92.9 < translated split 92.95.
    old_lower=ca.intersect(lower_mask);new_lower=trial.intersect(lower_mask)
    roof["lower_changed_mm3"]=round(volume(old_lower.val())+volume(new_lower.val())-2*hit(old_lower,new_lower),6)
    # Check nominal 4mm cap at sample points where a full cap and cavity
    # were present in the original; no inference for unsampled surfaces.
    tests=[]
    for x,y in itertools.product(range(-48,49,6),range(-54,55,6)):
        if abs(x)<22:continue
        cap=Z(.5,4,x,y,93.8);air=Z(.5,1,x,y,92.6)
        vc=volume(cap.val())
        if hit(cap,ca)<vc-.0001 or hit(air,ca)>.0001:continue
        newcap=cap.translate((0,0,-d))
        newair=air.translate((0,0,-d))
        tests.append({"xy":[x,y],"cap_fraction":round(hit(newcap,trial)/vc,6),
                      "air_below_mm3":round(hit(newair,trial),6)})
    roof["cap_samples"]=tests
    roof["cap_sample_min_fraction"]=min((q["cap_fraction"] for q in tests),default=0)
    roof["path"]=a.path(trial,{"coque":sh,"support":ret},[(0,0,-i) for i in [0,.5,1,2,3,5,8,12,16,24,40,60,80,100]])
    roof["tilts"]=[]
    for axis in ((1,0,0),(0,1,0)):
        for deg in (-.5,.5):
            c=(0,0,51.4);e=tuple(x+y for x,y in zip(c,axis))
            roof["tilts"].append(round(hit(sh,trial.rotate(c,e,deg)),6))
    roof["candidate"]=roof["valid"] and roof["interfaces"]["coque"]["jeu_mm"]>=.48 and all(m["intersection_mm3"]<.001 for m in roof["interfaces"].values()) and roof["joint"]>.999 and abs(roof["lower_changed_mm3"])<.001 and len(tests)>0 and roof["cap_sample_min_fraction"]>.999 and max(q["air_below_mm3"] for q in tests)<.001 and roof["path"]["ok"] and max(roof["tilts"])<.001
    if roof["candidate"]:roof["export"]=export(trial,"A42_CAISSON_TOIT_075_ESSAI")
    r["roof"]=roof;save(r);print("A42 roof", {k:q for k,q in roof.items() if k not in ("cap_samples","path")},flush=True)
    chamber=trial if roof.get("export") else ca
    # A39 approximate components, retain 90° orientation of actual supports.
    # Swept pocket has .35mm clearance; no cut in outer 2.5mm skin,
    # roof above PCB or around original three pilot posts.
    # Existing shell cutouts are preserved. Reject residual conflicts.
    angle=90
    def radbox(theta,width,length,outer,height,extra=0.,sweep=0.):
        w=B(0,-(outer-length/2),zpcb-height/2-sweep/2,width+2*extra,length+2*extra,height+2*extra+sweep)
        return w.rotate((0,0,0),(0,0,1),theta+angle).translate((0,cy,0))
    def components(mirror,extra=0.,sweep=0.):
        return {"USB":radbox(0,10,8,54.25,3.41,extra,sweep),
        "jack":radbox(mirror*math.degrees(math.asin(17/50.25)),9.5,13,54.25,5.1,extra,sweep),
        "bouton1":radbox(90,5,4,52.25,3.7,extra,sweep),
        "bouton2":radbox(-90,5,4,52.25,3.7,extra,sweep),
        "XIAO":radbox(180,18.5,23,50.25,4.56,extra,sweep)}
    protected=[]
    for x,y in ((-21.355,24.5),(21.355,24.5),(0,-34)):
        protected.append(Z(3.35,8,-y,cy+x,zpcb-.5))
    # Conservative inside profile of exterior, and top restriction.
    inner=v.PROFILE.buffer(-2.5)
    assert inner.geom_type=="Polygon"
    mask=a.a1.solid(inner,93.,zpcb+.35-93.)
    for g in protected:mask=mask.cut(g)
    xobs=dict(caisson=chamber,support=ret,socle=ba,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp)
    # Try individual mirrored estimates and a union if both plausible.
    for mirrors in ((-1,),(1,),(-1,1)):
        modules={str(m)+"_"+n:w for m in mirrors for n,w in components(m).items()}
        envelopes={str(m)+"_"+n:w for m in mirrors for n,w in components(m,.35,12.).items()}
        tool=a.union(list(envelopes.values())).intersect(mask)
        candidate=sh.cut(tool)
        row={"mirrors":mirrors,"valid":valid(candidate),"bbox_preserved":bbox(candidate)==bbox(sh),
          "removed_mm3":round(volume(sh.val())-volume(candidate.val()),6)}
        if row["valid"]:
            row["components_static"]={n:hits(w,dict(coque=candidate,**xobs)) for n,w in modules.items()}
            row["mounts_removed_mm3"]=[round(hit(sh,g)-hit(candidate,g),6) for g in protected]
            row["PCB_and_plugs"]=hits(candidate,dict(PCB=xv,prise1=plugs[0],prise2=plugs[1]))
            row["part_intersections"]=hits(candidate,xobs)
            row["routes"]={n:a.path(w,{"coque":candidate},[(0,0,-i) for i in (0,.25,.5,1,2,3,4,6,8,10,12,16,20,30,40,60,80,100,108)]) for n,w in modules.items()}
            row["PCB_route"]=a.path(xv,{"coque":candidate},[(0,0,-i) for i in (0,.5,1,2,4,8,12,16,24,40,60,80,100,108)])
            row["candidate"]=row["bbox_preserved"] and all(clear(h) for h in row["components_static"].values()) and max(row["mounts_removed_mm3"],default=0)<.001 and clear(row["PCB_and_plugs"]) and clear(row["part_intersections"]) and row["PCB_route"]["ok"] and all(q["ok"] for q in row["routes"].values())
            if row["candidate"]:
                name="A42_COQUE_XVF_"+("_".join(str(m).replace("-","m") for m in mirrors))+"_ESSAI"
                row["export"]=export(candidate,name)
        r["XVF"]["trials"].append(row);save(r)
        print("A42 XVF",mirrors,row.get("candidate"),row.get("components_static"),flush=True)
    passing=[q for q in r["XVF"]["trials"] if q.get("export")]
    if passing:r["XVF"]["selection"]=max(passing,key=lambda q:len(q["mirrors"]))
    r["limits"]=["roof sample checks not exhaustive or physical leak test","XVF components approximate; mating cable and true positions not measured","no outer dimensions or microphone holes intentionally changed","BME unresolved separately A41","A2 integrated top has no plexiglass; remove erroneous proxy from next visualization"]
    save(r)
if __name__=="__main__":main()
