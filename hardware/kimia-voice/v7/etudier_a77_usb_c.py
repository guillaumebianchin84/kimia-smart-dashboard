"""A77: rear USB-C, solid drill-later shelf, A49/A75/A47 preserved."""
import json, math
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import hit,valid,volume
OUT=a.HERE/"audit_a77_usb_c";OUT.mkdir(exist_ok=True)
B=a.B
def V(q):return volume(q.val())
def main():
    a.a22.rebuild_profile(2.);a.a19.LOCAL_WALL=3.2;a.a19.BOARD_CLEAR=.65
    sh=a.load(a.HERE/"audit_a49_ecran_y/A49_COQUE_ECRAN_Y_ESSAI.step")
    ca=a.load(a.HERE/"audit_a75_correction_finale/A75_CA0_NUMERIQUE_NON_LIBERE_CAISSON.step")
    ba=a.load(a.HERE/"audit_a47_bme_socle_integre/A47_SOCLE_BME_MONOBLOC_ESSAI.step")
    esp=B(0,54.5,65,28,13,64)
    hp=a.hp_model();prs=[a.pr_model(s,True)[0] for s in (-1,1)]
    obs=dict(caisson=ca,socle=ba,ESP=esp,HP=hp,PR1=prs[0],PR2=prs[1])
    r=dict(revision="A77",selection=None,trials=[],limits=["PCB 21.6x12.8 from listing photo; conflicting listing text; actual connector height and setback unknown","No pilot holes; 3A rating unverified; physical fit and slicer required","A75 and A47 unchanged"])
    def save(): (OUT/"AUDIT_A77.json").write_text(json.dumps(r,indent=2)+"\n")
    save()
    # rear surface determined from actual STEP, not assumed flat.
    # prefer low central rear, then off-center if necessary.
    for x,z in [(0,z) for z in (24,22,26,20,28,30,18,16)]:
        row=dict(x=x,z=z);r["trials"].append(row)
        try:
            ray=sh.intersect(B(x,55,z,.5,40,.5))
            row["ray_mm3"]=V(ray)
            if V(ray)<.01:continue
            y=ray.val().BoundingBox().ymax
            # connector opening 9.4 x 3.8, rounded ends, axis Y.
            # PCB horizontal; top of PCB 1.65 below opening center.
            pcbtop=z-1.65; floor=pcbtop-1.6
            # shelf ends inside outer skin; no exterior protrusion.
            # use full width pad, 5 mm thick, 14 mm depth.
            pad=B(x,y-7.5,floor-2.5,24,14,5)
            # board and wire envelope, conservative 5mm behind board
            board=B(x,y-9.5,floor+.8,22.2,13.4,1.6)
            wire=B(x,y-19,floor+2.5,12,5,5)
            port=B(x,y-3.5,z,9.0,8,3.4)
            # exact slot with semicircular ends, cut through rear skin
            slot=B(x,y-3,z,5.6,14,3.8)
            for dx in (-2.8,2.8):slot=slot.union(a.yc(1.9,14,x+dx,y-10,z))
            row["pad_overlap"]=hit(pad,sh)
            if row["pad_overlap"]<10:continue
            # do not protrude outside existing shell envelope: clip to
            # local exterior profile using actual outer silhouette.
            if pad.val().BoundingBox().ymax>sh.val().BoundingBox().ymax:continue
            # check outer skin at pad corners (curved shell).
            corners=[]
            for dx in (-11.9,11.9):
                for zz in (floor-.1,floor-4.9):
                    t=sh.intersect(B(x+dx,55,zz,.3,40,.3))
                    corners.append(t.val().BoundingBox().ymax if V(t)>.001 else -999)
            row["corners"]=corners
            # Trim the pad against the real rear surface, preserving the outer skin.
            if min(corners)<y-5:continue
            pad=pad.intersect(B(x,min(corners)-7.5,floor-2.5,24,15,5))
            envelope=a.union([pad,board,wire,port])
            row["static"]={k:round(hit(envelope,q),5) for k,q in obs.items()}
            if max(row["static"].values())>.001:continue
            # no interference with moving chamber/drivers as assembly
            # enters from below; swept envelope conservative.
            moving=a.union([ca,hp,*prs])
            swept=B(x,y-10,z+55,24,24,125)
            row["sweep"]=round(hit(swept,moving),5)
            if row["sweep"]>.001:
                route=a.path(envelope,{"caisson":ca,"HP":hp,"PR1":prs[0],"PR2":prs[1]},[(0,0,d) for d in range(0,111,2)])
                row["path"]=route
                if not route["ok"]:continue
            candidate=sh.union(pad).cut(slot).clean()
            if not valid(candidate) or len(candidate.val().Solids())!=1:continue
            row["board_shell"]=round(hit(board,candidate),5)
            row["port_shell"]=round(hit(port,candidate),5)
            row["wire_shell"]=round(hit(wire,candidate),5)
            if max(row[k] for k in ("board_shell","port_shell","wire_shell"))>.001:continue
            row["removed_mm3"]=round(hit(sh,slot),4)
            if row["removed_mm3"]<5:continue
            row["outer_y"]=y;row["pcb_floor_z"]=floor
            row["closure"]=a.path(ca,{"coque":candidate},[(0,0,-d) for d in (0,.25,.5,1,2,4,6,8,12,16,20,24,28,32,40,52,60,80,100,108)])
            if not row["closure"]["ok"]:continue
            p=OUT/"A77_COQUE_USB_C_ESSAI.step"
            cq.exporters.export(candidate,str(p));a.load(p)
            cq.exporters.export(candidate,str(p.with_suffix(".stl")),tolerance=.1,angularTolerance=.15)
            cq.exporters.export(cq.Compound.makeCompound([candidate.translate((0,0,130)).val(),ca.val(),ba.translate((0,0,-45)).val()]),str(OUT/"A77_ECLATE.stl"),tolerance=.1,angularTolerance=.15)
            r["selection"]=row;save();break
        except Exception as e:row["error"]=repr(e)
        finally:save()
    print("A77",r["selection"],flush=True)
if __name__=="__main__":main()
