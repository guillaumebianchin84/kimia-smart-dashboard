"""A47 independent study: integral ventilated BME pocket, top loading.
No separate lower cover. Preserve A43 and test the original 19mm
connector envelope first, then the conditional 6mm low profile.
"""
import json,itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,measure,valid,bbox,volume
OUT=Path(__file__).parent/"audit_a47_bme_socle_integre"
OUT.mkdir(exist_ok=True)
v=a.v6
def B(*x):return a.B(*x)
def Z(*x):return a.zc(*x)
def V(w):return volume(w.val())
def hits(w,obs):return {n:round(hit(w,q),6) for n,q in obs.items()}
def clean(d):return max(d.values(),default=0)<.001
def save(r): (OUT/"AUDIT_A47.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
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
    ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model();prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=B(0,54.5,65,28,13,64);xv=Z(50.25,1.1,0,v.TOP_CENTER_Y,v.BODY_TOP+4.8)
    p=a.HERE/"preview_a26_consolidation_FIXATIONS"
    old=a.load(p/"00_A26_SOCLE_6VIS_HP_CORRIGE.step")
    cage=a.load(p/"complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step")
    base=ba.cut(cage.cut(old));assert valid(base)
    obs=dict(coque=sh,caisson=ca,support=ret,HP=hp,PR1=prs[0],PR2=prs[1],ESP=esp,XVF=xv,joint=joint)
    axes=list(a.a1.SCREWS)+[(-55.,-10.),(55.,-10.)]+[(x,a.a1.HP_Y+y) for x in (-27.5,27.5) for y in (-27.5,27.5)]+[(41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965)]
    guards={"outil"+str(i):Z(3.5,18,x,y,-10) for i,(x,y) in enumerate(axes)}
    r={"revision":"A47","source":"A43 reference intacte","liberation_impression":False,"trials":[],"selection":None}
    # Start at the already validated A43 center. The module enters
    # vertically from the internal face of the bare base, before the shell.
    for height in (19.,6.):
      for bx,by,ang in itertools.product((0.,-8.,8.),(-50.,-48.,-52.),(0,90)):
        def L(w):return w.rotate((0,0,0),(0,0,1),ang).translate((bx,by,0))
        sx,sy=24.,18.
        dx,dy=(sx,sy) if ang==0 else (sy,sx)
        rect=a.a1.box(bx-dx/2,by-dy/2,bx+dx/2,by+dy/2)
        row={"center":[bx,by],"rotation":ang,"module_height":height,"size":[sx,sy]}
        r["trials"].append(row)
        if not v.PROFILE.buffer(-5).contains(rect):row["reject"]="profile";continue
        row["setback_mm"]=round(rect.distance(v.PROFILE.boundary),4)
        # One-piece cup, opaque bottom and sidewalls. Its upper face
        # overlaps the original base by .6mm before cavity machining.
        outer=L(B(0,0,-3.7,sx,sy,8.6))
        add=outer.cut(base)
        row["cup_hits"]=hits(add,dict(obs,**guards))
        if not clean(row["cup_hits"]):row["reject"]="cup";continue
        # Top opening is entirely outside acoustic chamber, joint and HP.
        # 1.3mm side wall, integral floor thickness 1.2mm.
        pocket=L(B(0,0,1.6,sx-2.6,sy-2.6,16.8))
        row["opening_hits"]=hits(pocket,dict(obs,**guards))
        if not clean(row["opening_hits"]):row["reject"]="opening";continue
        candidate=base.union(outer).cut(pocket)
        # Rails restrict lateral shift; top remains open. PCB top hole
        # retained for a screw, exact PCB side and screw length pending.
        rail_parts=[]
        for side in (-1,1):
            rail_parts.append(L(B(side*7.55,0,-.8,1.1,11.8,12.)))
        # Rail profile above must not exceed top face Z5.2.
        for side in (-1,1):
            rail_parts.append(L(B(0,side*6.05,-5.7,10.,.9,2.2)))
        px,py=-4.25,-2.75
        # Integral bottom pads and screw seat, contact at z=-5.5.
        for xx,yy in ((px,py),(4.25,-2.75),(4.25,2.75)):
            rail_parts.append(L(Z(2.,1.3,xx,yy,-6.8)))
        for p in rail_parts:candidate=candidate.union(p)
        candidate=candidate.cut(L(Z(1.05,2.2,px,py,-7.65)))
        # Offset bottom vents: no direct vertical line through the PCB
        # footprint, no visible opening on the exterior sides.
        vents=[L(B(0,side*6.65,-7.4,9.,1.1,1.4)) for side in (-1,1)]
        for p in vents:candidate=candidate.cut(p)
        module=L(B(0,0,-5.5+height/2,13.5,10.5,height))
        module=module.cut(L(Z(1.5,height+.2,px,py,-5.6)))
        row.update({"valid":valid(candidate),"bbox_preserved":bbox(candidate)==bbox(ba),
          "floor_clearance_mm":2.,"vent_area_mm2":19.8,"base_hits":hits(candidate,obs),
          "module_hits":hits(module,dict(obs,base=candidate)),
          "joint_coverage":round(hit(joint.translate((0,0,-.5)),candidate)/V(joint),6)})
        if not(row["valid"] and row["bbox_preserved"] and clean(row["base_hits"]) and clean(row["module_hits"]) and row["joint_coverage"]>.999):
            row["reject"]="static";save(r);continue
        # Check insertion/retraction with chamber already attached, as
        # well as bare base; shell intentionally off for service.
        row["top_insertion"]=a.path(module,{"socle":candidate,"HP":hp,"caisson":ca,"PR1":prs[0],"PR2":prs[1]},[(0,0,d) for d in (0,.25,.5,1,2,3,5,8,12,16,20,25,30,40)])
        row["tool_axis"]=hits(L(Z(2.2,26,px,py,-5.5+height)),{"socle":candidate,"caisson":ca,"HP":hp})
        if not row["top_insertion"]["ok"] or not clean(row["tool_axis"]):
            row["reject"]="top_access";save(r);continue
        row["base_equipped_path"]=a.path(candidate.union(module),dict(coque=sh,support=ret,caisson=ca,PR1=prs[0],PR2=prs[1]),[(0,0,-d) for d in (0,.25,.5,1,2,4,8,12,16,24,40,52)])
        if not row["base_equipped_path"]["ok"]:row["reject"]="assembly";save(r);continue
        row["export"]=export(candidate,"A47_SOCLE_BME_MONOBLOC_ESSAI")
        if row["export"]:
            r["selection"]=row
            cq.exporters.export(cq.Compound.makeCompound([candidate.val(),module.val()]),str(OUT/"A47_BME_SOCLE_MONTE.stl"),tolerance=.15,angularTolerance=.15)
            cq.exporters.export(cq.Compound.makeCompound([candidate.val(),module.translate((0,0,25)).val()]),str(OUT/"A47_BME_INSERTION_DESSUS.stl"),tolerance=.15,angularTolerance=.15)
            save(r);break
      if r["selection"]:break
    r["limits"]=["original 19mm envelope or conditional 6mm proxy, connector direction and cable bend unverified","top insertion with outer shell removed; retention screw actual length/PCB orientation to check","bottom vents offset from PCB projection; thermal and optical validation pending","check combined A46/A45 if adopted, FDM orientation and bridging not certified","A43 reference preserved"]
    save(r);print("A47",r["selection"],flush=True)
if __name__=="__main__":main()
