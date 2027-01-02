"""A79: three rear convection outlets; A78 shell, A75 chamber, A47 base preserved."""
import json, math, struct
from collections import Counter
import cadquery as cq
import etudier_a32_montage_cible as a
from etudier_a78_usb_c_vertical import capsule
from auditer_a27_assemblage import hit,valid,volume
OUT=a.HERE/"audit_a79_ventilation";OUT.mkdir(exist_ok=True)
def vol(q):return volume(q.val())
def stl_check(path):
    data=path.read_bytes()
    n=struct.unpack_from("<I",data,80)[0]
    assert len(data)==84+50*n
    edge=Counter();direction=Counter();deg=0
    for i in range(n):
        t=struct.unpack_from("<9f",data,84+50*i+12)
        v=[tuple(t[j:j+3]) for j in (0,3,6)]
        if len(set(v))!=3:deg+=1
        for u,w in zip(v,v[1:]+v[:1]):
            k=tuple(sorted((u,w)));edge[k]+=1;direction[k]+=1 if u<w else -1
    return dict(triangles=n,degenerate_vertices=deg,bad_edges=sum(n!=2 for n in edge.values()),orientation_errors=sum(n!=0 for n in direction.values()))
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    sh=a.load(a.HERE/"audit_a78_usb_c_vertical/A78_COQUE_USB_C_VERTICAL_ESSAI.step")
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    esp=a.B(0,54.5,65,28,13,64)
    slots=[capsule(x,86,3,18,61.5,72) for x in (-7,0,7)]
    r=dict(revision="A79",selected=False,source="A78/A75/A47",
        slots=dict(centres_x_mm=[-7,0,7],centre_z_mm=86,width_mm=3,height_mm=18,radius_mm=1.5,ligament_x_mm=4,total_nominal_area_mm2=round(3*(3*15+math.pi*1.5**2),3)),
        limits=["Cooling effect not measured; lower ESP access must remain sufficiently clear","No changes to chamber/base or A78 USB pocket","No physical print release"])
    def save(): (OUT/"AUDIT_A79.json").write_text(json.dumps(r,indent=2)+"\n")
    save()
    # Only remove material in rear face, at least 0.5 mm behind ESP envelope.
    r["removed_each_mm3"]=[round(hit(sh,s),6) for s in slots]
    r["cutter_hits"]=[{k:round(hit(s,o),6) for k,o in dict(caisson=ca,socle=ba,ESP=esp).items()} for s in slots]
    candidate=sh
    for s in slots:candidate=candidate.cut(s)
    candidate=candidate.clean()
    r["valid"]=valid(candidate);r["solids"]=len(candidate.val().Solids())
    r["bounds_unchanged"]=all(abs(getattr(candidate.val().BoundingBox(),k)-getattr(sh.val().BoundingBox(),k))<.001 for k in ("xmin","xmax","ymin","ymax","zmin","zmax"))
    r["remaining_in_slots_mm3"]=[round(hit(candidate,s),6) for s in slots]
    # Cut-only modification: no new material and no added collision risk.
    r["removed_total_mm3"]=round(vol(sh)-vol(candidate),6)
    r["removed_accounting_error_mm3"]=round(abs(r["removed_total_mm3"]-sum(r["removed_each_mm3"])),6)
    save()
    if not (r["valid"] and r["solids"]==1 and r["bounds_unchanged"] and all(150<v<300 for v in r["removed_each_mm3"]) and max(r["remaining_in_slots_mm3"])<.001 and r["removed_accounting_error_mm3"]<.01 and all(v<.001 for d in r["cutter_hits"] for v in d.values())):
        print(json.dumps(r),flush=True);return
    p=OUT/"A79_COQUE_USB_C_VENTILEE_ESSAI.step"
    cq.exporters.export(candidate,str(p));a.load(p)
    cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
    r["mesh"]=stl_check(p.with_suffix(".stl"))
    if any(r["mesh"][k] for k in ("degenerate_vertices","bad_edges","orientation_errors")):
        p.unlink();p.with_suffix(".stl").unlink();save();return
    cq.exporters.export(cq.Compound.makeCompound([candidate.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A79_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
    r["selected"]=True;save();print(json.dumps(r),flush=True)
if __name__=="__main__":main()
