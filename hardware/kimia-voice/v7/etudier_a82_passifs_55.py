"""A82: enlarge only both 1 mm PR entrance collars to Ø55; preserve A75 shape."""
import json, math
import cadquery as cq
import etudier_a32_montage_cible as a
from etudier_a79_ventilation import stl_check
from auditer_a27_assemblage import hit,valid,volume,bbox
OUT=a.HERE/"audit_a82_passifs_55";OUT.mkdir(exist_ok=True)
def V(q):return volume(q.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    sh=a.load(a.HERE/"audit_a80_arriere_ferme/A80_COQUE_USB_C_VENTILEE_ARRIERE_FERME.step")
    ba=a.load(a.HERE/"audit_a81_socle_ventile/A81_SOCLE_BME_VENTILE_ESSAI.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    hp=a.hp_model();pr=[a.pr_model(s,True)[0] for s in (-1,1)]
    f=a.a1.PR_X;y=a.a1.PR_Y;z=a.a1.PR_Z
    r=dict(revision="A82",selected=False,source="A75/A80/A81",
           opening_diameter_mm=55,body_diameter_mm=54,radial_entrance_clearance_mm=.5,
           limits=["Measured Ø54 modeled conservatively as cylindrical basket; true profile, cables, excursion and FDM tolerances still physical checks","Virtual caps/joints do not certify physical airtightness","A80 and A81 unchanged; XVF/USB real fit reservations retained."])
    def save(): (OUT/"AUDIT_A82.json").write_text(json.dumps(r,indent=2)+"\n")
    save()
    # Existing 1 mm collar at signed face, confirmed by original mesh.
    # Extend cutter 0.2 mm either side; no deeper enlargement.
    cutters=[a.xc(27.5,1.4,f-1.2 if s>0 else -f-.2,y,z) for s in (-1,1)]
    candidate=ca
    for t in cutters:candidate=candidate.cut(t)
    candidate=candidate.clean()
    r["removed_mm3"]=[round(hit(ca,t),6) for t in cutters]
    r["expected_each_mm3"]=round(math.pi*(27.5**2-26.5**2),6)
    r["volume_error_mm3"]=round(abs(V(ca)-V(candidate)-sum(r["removed_mm3"])),6)
    r["valid"]=valid(candidate);r["solids"]=len(candidate.val().Solids());r["bounds_unchanged"]=bbox(candidate)==bbox(ca)
    r["pilot_ligament_mm"]=round(math.hypot(23,23)-27.5-1.3,6)
    r["pilot_backing"]=[];r["pilot_guard_hits"]=[]
    for s in (-1,1):
        face=s*f
        for dy in (-23.,23.):
            for dz in (-23.,23.):
                back=a.xc(1.3,2.,face-5.8 if s>0 else face+3.8,y+dy,z+dz)
                r["pilot_backing"].append(round(hit(candidate,back)/V(back),6))
                guard=a.xc(4.25,8.,face-7 if s>0 else face-1,y+dy,z+dz)
                r["pilot_guard_hits"].append(round(sum(hit(t,guard) for t in cutters),6))
    # A continuous 1.45 mm radial seal witness ring, not an arbitrary flat
    # volume test: confirm it remains fully present at the mating face.
    r["PR_seat_coverage"]=[]
    for s in (-1,1):
        start=f-.3 if s>0 else -f+.1
        ring=a.xc(29.,.2,start,y,z).cut(a.xc(27.55,.4,start-.1,y,z))
        r["PR_seat_coverage"].append(dict(before=round(hit(ca,ring)/V(ring),6),after=round(hit(candidate,ring)/V(ring),6)))
    r["bottom_joint_coverage"]=round(hit(candidate,joint)/V(joint),6)
    r["static"]={k:round(hit(candidate,o),6) for k,o in dict(coque=sh,socle=ba,HP=hp,PR1=pr[0],PR2=pr[1],ESP=a.B(0,54.5,65,28,13,64)).items()}
    # Exact continuous swept envelope of all three axial PR stages and
    # flange as it enters from outside along signed X.
    r["continuous_sweep"]=[]
    for s in (-1,1):
        def sweep(rad,inner):
            return a.xc(rad,inner+65,f-inner if s>0 else -f-65,y,z)
        flange=a.B(s*(f+32.5),y,z,65,64,64)
        basket=sweep(27,20);tail=sweep(11,43)
        g=sweep(27.2,20) # 0.2 mm radial sensitivity through complete route
        row=dict(side=s,basket_before=round(hit(ca,basket),6),basket_after=round(hit(candidate,basket),6),
                 tail_after=round(hit(candidate,tail),6),flange_after=round(hit(candidate,flange),6),
                 basket_54p4_after=round(hit(candidate,g),6),
                 minimum_gap_54_mm=round(candidate.val().distance(basket.val()),6))
        r["continuous_sweep"].append(row)
    save()
    if not (r["valid"] and r["solids"]==1 and r["bounds_unchanged"] and all(abs(v-r["expected_each_mm3"])<.05 for v in r["removed_mm3"]) and r["volume_error_mm3"]<.01 and r["pilot_ligament_mm"]>=2 and min(r["pilot_backing"])>.999 and max(r["pilot_guard_hits"])<.001 and min(x["after"] for x in r["PR_seat_coverage"])>.999 and r["bottom_joint_coverage"]>.999 and max(r["static"].values())<.001 and all(max(x[k] for k in ("basket_after","tail_after","flange_after","basket_54p4_after"))<.001 for x in r["continuous_sweep"])):
        print(json.dumps(r),flush=True);return
    # Repeat exact A75 seed region test with current A81 base, measured PR
    # proxies, idealized gaskets and cable seal. No additional search.
    domain=a.B(0,0,52,180,180,120)
    wire=a.v6.axis_y_cylinder(2.5,24.,0,33.,a.a19.Z_TOP-12)
    interface=joint.union(joint.translate((0,0,-.15))).union(joint.translate((0,0,.15)))
    fullpr=[a.B(s*f,y,z,1.2,64.,64.) for s in (-1,1)]
    assembled=[ba,interface,hp,*pr,wire,*fullpr]
    def region_test(w,parts):
        d=domain.cut(w)
        for t in parts:d=d.cut(t)
        ss=sorted(d.val().Solids(),key=lambda z:z.Volume(),reverse=True)
        for i,solid in enumerate(ss):
            if solid.isInside(cq.Vector(0,0,50),1e-6):
                q=cq.Workplane("XY").newObject([solid])
                return dict(isolated=i>0,region_index=i,vol_ml=round(V(q)/1000,6),bbox=bbox(q))
        return dict(isolated=False,error="seed missing")
    p=OUT/"A82_CAISSON_PASSIFS_55_ESSAI.step"
    cq.exporters.export(candidate,str(p));re=a.load(p)
    r["seal_reimport"]=region_test(re,assembled)
    save()
    if not r["seal_reimport"]["isolated"]:
        p.unlink();print(json.dumps(r),flush=True);return
    cq.exporters.export(re,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
    r["mesh"]=stl_check(p.with_suffix(".stl"))
    if any(r["mesh"][k] for k in ("degenerate_vertices","bad_edges","orientation_errors")):
        p.unlink();p.with_suffix(".stl").unlink();save();return
    cq.exporters.export(cq.Compound.makeCompound([sh.translate((0,0,130)).val(),re.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A82_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
    r["selected"]=True;save();print(json.dumps(r),flush=True)
if __name__=="__main__":main()
