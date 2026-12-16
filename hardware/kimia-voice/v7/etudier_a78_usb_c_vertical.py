"""A78: targeted vertical USB-C PCB in rear side pocket; preserve A75/A47."""
from pathlib import Path
import json
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,valid,volume
OUT=a.HERE/"audit_a78_usb_c_vertical";OUT.mkdir(exist_ok=True)
def box(x0,x1,y0,y1,z0,z1):
    return a.B((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0)
def capsule(x,z,w,h,y0,y1):
    q=box(x-w/2,x+w/2,y0,y1,z-(h-w)/2,z+(h-w)/2)
    for dz in (-(h-w)/2,(h-w)/2):
        q=q.union(a.yc(w/2,y1-y0,x,y0,z+dz))
    return q
def vol(q):return volume(q.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    hp=a.hp_model();pr=[a.pr_model(s,True)[0] for s in (-1,1)]
    esp=a.B(0,54.5,65,28,13,64)
    obs={"caisson":ca,"socle":ba,"HP":hp,"PR1":pr[0],"PR2":pr[1],"ESP":esp}
    r={"revision":"A78","selection":None,"trials":[],"limits":["21.6x12.8x1.6 PCB from photo; vendor text contradictory; port geometry estimated","Vertical port, screw holes not modeled; PCB installed from inside before closure","Exact physical plug insertion and remaining wall thickness near pocket require verification; no print release","A75/A47 preserved"]}
    def save(): (OUT/"AUDIT_A78.json").write_text(json.dumps(r,indent=2)+"\n")
    save()
    # Targeted mirrored alternatives only if first fails.
    for sign in (1,-1):
        row={"sign":sign,"port_center_mm":[sign*17.95,31.0]};r["trials"].append(row)
        try:
            def mir(q):return q if sign==1 else q.mirror("YZ")
            pad=mir(box(21.15,23.6,57.6,62.8,19.0,43.0))
            board=mir(box(19.55,21.15,50.5,63.3,20.2,41.8))
            pocket=mir(box(19.3,21.15,50.3,63.55,19.8,42.2))
            port=mir(capsule(17.95,31,3.2,9.0,55.8,64.3))
            slot=mir(capsule(17.95,31,3.9,9.6,55.3,70.0))
            cable=mir(box(16.4,19.5,50.7,55.0,24,38))
            parts={"support":pad,"PCB":board,"port":port,"cable":cable}
            row["static"]={k:{n:round(hit(q,o),6) for n,o in obs.items()} for k,q in parts.items()}
            row["attachment_mm3"]=round(hit(pad,sh),6);save()
            if row["attachment_mm3"]<5 or any(v>.001 for d in row["static"].values() for v in d.values()):continue
            # Swept bounding boxes guarantee every straight closure pose (including between samples).
            moving={"caisson":ca,"HP":hp,"PR1":pr[0],"PR2":pr[1]}
            row["sweep"]={}
            for k,q in parts.items():
                b=q.val().BoundingBox()
                sweep=box(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax+108)
                row["sweep"][k]={n:round(hit(sweep,o),6) for n,o in moving.items()}
            save()
            if any(v>.001 for d in row["sweep"].values() for v in d.values()):continue
            candidate=sh.union(pad).cut(pocket).cut(slot).clean()
            row["valid"]=valid(candidate);row["solids"]=len(candidate.val().Solids())
            row["removed_mm3"]=round(hit(sh,slot),6)
            row["shell_hits"]={k:round(hit(q,candidate),6) for k,q in parts.items() if k!="support"}
            row["bounds_unchanged"]=all(abs(getattr(candidate.val().BoundingBox(),k)-getattr(sh.val().BoundingBox(),k))<.001 for k in ("xmin","xmax","ymin","ymax","zmin","zmax"))
            save()
            if not row["valid"] or row["solids"]!=1 or row["removed_mm3"]<5 or not row["bounds_unchanged"] or any(v>.001 for v in row["shell_hits"].values()):continue
            # PCB+port insertion starts further inward and moves into the pocket.
            row["insertion"]=a.path(a.union([board,port]),{"coque":candidate},[(0,-d,0) for d in (0,.25,.5,1,2,4,6,8,10)])
            save()
            if not row["insertion"]["ok"]:continue
            p=OUT/"A78_COQUE_USB_C_VERTICAL_ESSAI.step"
            cq.exporters.export(candidate,str(p));a.load(p)
            cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
            cq.exporters.export(cq.Compound.makeCompound([candidate.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A78_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
            r["selection"]=row;save();break
        except Exception as e:row["error"]=repr(e)
        finally:save()
    print("A78",json.dumps(r,ensure_ascii=False),flush=True)
if __name__=="__main__":main()
