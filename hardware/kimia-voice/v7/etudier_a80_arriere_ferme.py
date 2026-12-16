"""A80: restore the obsolete central rear opening using the original curved wall."""
import json, math
import cadquery as cq
import etudier_a32_montage_cible as a
from etudier_a79_ventilation import stl_check
from etudier_a78_usb_c_vertical import capsule,box
from auditer_a27_assemblage import hit,valid,volume
OUT=a.HERE/"audit_a80_arriere_ferme";OUT.mkdir(exist_ok=True)
def V(q):return volume(q.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    sh=a.load(a.HERE/"audit_a79_ventilation/A79_COQUE_USB_C_VENTILEE_ESSAI.step")
    ref=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    esp=a.B(0,54.5,65,28,13,64)
    hp=a.hp_model();pr=[a.pr_model(s,True)[0] for s in (-1,1)]
    # V6 monobloc rear cut box is x +/-10, z 34..44. Restore the ORIGINAL
    # shell annulus from the same A22 rebuilt profile, no rectangular plug.
    hole=a.B(0,65,39,20,22,10)
    patch=a.v6.shell(33.5,11).intersect(a.B(0,65,39,21,24,11))
    witness=patch.cut(hole)
    missing=patch.cut(sh)
    r=dict(revision="A80",selected=False,source="A79/A75/A47",
      old_opening_mm=[20,10],wall_nominal_mm=a.v6.WALL,
      limits=["Closing the old opening removes that possible low air inlet; lateral grilles remain; actual circulation and temperatures unmeasured.","USB-C dimensions estimated, previous physical assembly/print reservations retained."])
    def save(): (OUT/"AUDIT_A80.json").write_text(json.dumps(r,indent=2)+"\n")
    r["profile_witness_missing_mm3"]=round(V(witness)-hit(witness,sh),6)
    r["reference_witness_missing_mm3"]=round(V(witness)-hit(witness,ref),6)
    r["material_outside_old_hole_mm3"]=round(V(missing.cut(hole)),6)
    r["restored_mm3"]=round(V(missing),6)
    r["static"]={k:round(hit(missing,o),6) for k,o in dict(caisson=ca,socle=ba,ESP=esp,HP=hp,PR1=pr[0],PR2=pr[1]).items()}
    # Inverse motion of caisson relative to patch: conservative solid sweep.
    b=missing.val().BoundingBox()
    sweep=box(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax+108)
    r["sweep"]={k:round(hit(sweep,o),6) for k,o in dict(caisson=ca,HP=hp,PR1=pr[0],PR2=pr[1]).items()}
    # XVF: analytical upper bound of all A76 model parts' radial distance
    # to the rotation centre, then worst Y translation of recorded route.
    cy=a.v6.TOP_CENTER_Y;zpcb=a.v6.BODY_TOP+4.8
    xvbound=math.hypot(50.25,1.1)
    mods=[(10,8,54.25,3.41),(9.5,13,54.25,5.1),(5,4,52.25,3.7),(18.5,23,50.25,4.56)]
    radial=max([xvbound]+[math.sqrt((w/2)**2+o**2+h**2) for w,l,o,h in mods]+[math.sqrt(10**2+(18+16.5)**2+14**2)])
    route=json.loads((a.HERE/"audit_a76_xvf_incline/AUDIT_A76.json").read_text())
    maxdy=max(p[2] for h in route["hypotheses"].values() for p in h["selected"])
    r["XVF_patch_bound_gap_mm"]=round(b.ymin-(cy+maxdy+radial),6)
    candidate=sh.union(patch).clean()
    r["valid"]=valid(candidate);r["solids"]=len(candidate.val().Solids())
    r["bounds_unchanged"]=all(abs(getattr(candidate.val().BoundingBox(),k)-getattr(sh.val().BoundingBox(),k))<.001 for k in ("xmin","xmax","ymin","ymax","zmin","zmax"))
    r["restored_reference_missing_mm3"]=round(V(patch)-hit(patch,candidate),6)
    r["added_volume_error_mm3"]=round(abs(V(candidate)-V(sh)-V(missing)),6)
    # Confirm the existing 3 vents and USB-C slot are unaltered.
    openings=[capsule(x,86,3,18,61.5,72) for x in (-7,0,7)]+[capsule(17.95,31,3.9,9.6,55.3,70)]
    r["opening_added_material_mm3"]=[round(hit(missing,o),6) for o in openings]
    save()
    if not (r["valid"] and r["solids"]==1 and r["bounds_unchanged"] and r["restored_mm3"]>500 and all(abs(r[k])<.01 for k in ("profile_witness_missing_mm3","reference_witness_missing_mm3","material_outside_old_hole_mm3","restored_reference_missing_mm3","added_volume_error_mm3")) and all(v<.001 for d in (r["static"],r["sweep"]) for v in d.values()) and r["XVF_patch_bound_gap_mm"]>0 and max(r["opening_added_material_mm3"])<.001):
        print(json.dumps(r),flush=True);return
    p=OUT/"A80_COQUE_USB_C_VENTILEE_ARRIERE_FERME.step"
    cq.exporters.export(candidate,str(p));a.load(p)
    cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
    r["mesh"]=stl_check(p.with_suffix(".stl"))
    if any(r["mesh"][k] for k in ("degenerate_vertices","bad_edges","orientation_errors")):
        p.unlink();p.with_suffix(".stl").unlink();save();return
    cq.exporters.export(cq.Compound.makeCompound([candidate.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A80_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
    r["selected"]=True;save();print(json.dumps(r),flush=True)
if __name__=="__main__":main()
