"""A81: three hidden bottom intake slots behind the acoustic chamber."""
import json, math
import cadquery as cq
import etudier_a32_montage_cible as a
from etudier_a79_ventilation import stl_check
from auditer_a27_assemblage import hit,valid,volume
OUT=a.HERE/"audit_a81_socle_ventile";OUT.mkdir(exist_ok=True)
def V(q):return volume(q.val())
def slot(x,y,l,w,ang,z0,z1):
    q=a.B(x,y,(z0+z1)/2,l-w,w,z1-z0)
    for dx in (-(l-w)/2,(l-w)/2):
        q=q.union(a.zc(w/2,z1-z0,x+dx,y,z0))
    return q.rotate((x,y,0),(x,y,1),ang)
def area(l,w):return (l-w)*w+math.pi*(w/2)**2
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    sh=a.load(a.HERE/"audit_a80_arriere_ferme/A80_COQUE_USB_C_VENTILEE_ARRIERE_FERME.step")
    joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
    seat=joint.translate((0,0,-.5))
    hp=a.hp_model()
    r=dict(revision="A81",selected=None,source="A47/A75/A80",trials=[],
      limits=["Small intake slots are deliberate: preserve rear foot, locating lip and joint.","Actual airflow and whether 1.2-1.5 mm slots remain clear after FDM slicing must be tested.","No physical print release; earlier assembly and USB module reservations unchanged."])
    def save(): (OUT/"AUDIT_A81.json").write_text(json.dumps(r,indent=2)+"\n")
    save()
    # Targeted positions pre-screened on actual mesh. Only one smaller fallback.
    for side_l,side_w,side_y in [(5,1.3,62.5),(4.5,1.2,62.48)]:
        defs=[(0,63,7.5,1.5,0),(-7.8,side_y,side_l,side_w,7),(7.8,side_y,side_l,side_w,-7)]
        row=dict(slots=[dict(x=x,y=y,length=l,width=w,angle=ang) for x,y,l,w,ang in defs],
                 area_mm2=round(sum(area(l,w) for x,y,l,w,ang in defs),6),checks=[])
        r["trials"].append(row);save()
        tools=[]
        for x,y,l,w,ang in defs:
            # 0.05 mm extra radial margin: guard volume must not hit foot/lip,
            # chamber, joint, shell or HP. Check air path up to Z30.
            g=slot(x,y,l+.1,w+.1,ang,-10.5,30)
            below=slot(x,y,l+.1,w+.1,ang,-10.5,-.001)
            above=slot(x,y,l+.1,w+.1,ang,5.001,30)
            t=slot(x,y,l,w,ang,-.2,5.2)
            v=hit(ba,t);expected=5*area(l,w)
            c=dict(guard_hits_mm3={k:round(hit(g,o),6) for k,o in dict(caisson=ca,coque=sh,joint=joint,portee_joint=seat,HP=hp).items()},
                   foot_hit_mm3=round(hit(below,ba),6),lip_hit_mm3=round(hit(above,ba),6),
                   removed_mm3=round(v,6),floor_volume_error_mm3=round(abs(v-expected),6),
                   gap_from_chamber_rear_y_mm=round(g.val().BoundingBox().ymin-ca.val().BoundingBox().ymax,6))
            row["checks"].append(c);tools.append(t)
        save()
        if any(max(c["guard_hits_mm3"].values())>.001 or c["foot_hit_mm3"]>.001 or c["lip_hit_mm3"]>.001 or c["floor_volume_error_mm3"]>.01 or c["gap_from_chamber_rear_y_mm"]<.05 for c in row["checks"]):continue
        candidate=ba
        for t in tools:candidate=candidate.cut(t)
        candidate=candidate.clean()
        row["valid"]=valid(candidate);row["solids"]=len(candidate.val().Solids())
        row["bounds_unchanged"]=all(abs(getattr(candidate.val().BoundingBox(),k)-getattr(ba.val().BoundingBox(),k))<.001 for k in ("xmin","xmax","ymin","ymax","zmin","zmax"))
        row["joint_coverage_before"]=round(hit(ba,seat)/V(seat),6)
        row["joint_coverage_after"]=round(hit(candidate,seat)/V(seat),6)
        row["remaining_in_slots_mm3"]=[round(hit(candidate,t),6) for t in tools]
        row["volume_error_mm3"]=round(abs(V(ba)-V(candidate)-sum(c["removed_mm3"] for c in row["checks"])),6)
        row["screw_guard_hits_mm3"]=[round(hit(t,a.zc(6.5,25,sx,sy,-11)),6) for t in tools for sx,sy in a.a1.SCREWS]
        save()
        if not (row["valid"] and row["solids"]==1 and row["bounds_unchanged"] and row["joint_coverage_after"]>.999 and abs(row["joint_coverage_after"]-row["joint_coverage_before"])<.000001 and max(row["remaining_in_slots_mm3"])<.001 and row["volume_error_mm3"]<.01 and max(row["screw_guard_hits_mm3"])<.001):continue
        p=OUT/"A81_SOCLE_BME_VENTILE_ESSAI.step"
        cq.exporters.export(candidate,str(p));a.load(p)
        cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
        row["mesh"]=stl_check(p.with_suffix(".stl"))
        if any(row["mesh"][k] for k in ("degenerate_vertices","bad_edges","orientation_errors")):
            p.unlink();p.with_suffix(".stl").unlink();save();continue
        cq.exporters.export(cq.Compound.makeCompound([sh.translate((0,0,130)).val(),ca.val(),candidate.translate((0,0,-45)).val()]),str(OUT/"A81_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
        r["selected"]=row;save();break
    print(json.dumps(r),flush=True)
if __name__=="__main__":main()
