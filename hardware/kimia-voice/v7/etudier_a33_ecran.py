"""A33: screen seat axial diagnosis, preserve external face and screw supports."""
import json
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import read,FILES,measure,hit,valid,bbox,volume
from pathlib import Path
v6=a.v6
OUT=Path(__file__).parent/"etude_a33_ecran"
OUT.mkdir(exist_ok=True)
def main():
 a.a22.rebuild_profile(2.)
 a.a19.LOCAL_WALL=3.2
 a.a19.BOARD_CLEAR=.65
 sh=read(FILES["coque"]); ret=read(FILES["support_ecran"])
 ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
 ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
 y=v6.FRONT_Y; z=v6.SCREEN_Z
 r={"revision":"A33","liberation_impression":False,"front_y":y,"screen_z":z,"tests":[]}
 def cyl(rad,depth,offset):return a.yc(rad,depth,0,y+offset,z)
 def details(q):
  return [{"volume":round(s.Volume(),6),"bbox":[round(getattr(s.BoundingBox(),k),4) for k in ("xmin","ymin","zmin","xmax","ymax","zmax")]} for s in q.Solids()]
 # Nominal glass .7, seating .65 from plan, vs A32 .4+1.0.
 # Use measured total depth 8.2, rear body profile not measured: test
 # two alternatives and retain the more conservative body as sensitivity.
 for inset,thick in ((.65,.7),(.4,1.0),(.65,1.0)):
  glass=cyl(27.5,thick,inset)
  rear=inset+thick
  pcb=cyl(25.5,3.2,rear).union(cyl(27.5,3.2,rear).intersect(a.B(0,y+rear+1.6,z-22,29.5,3.2,20)))
  back=cyl(25.5,8.2-thick-3.2,rear+3.2)
  screen=glass.union(pcb).union(back)
  for clear in (.2,.35):
   # cut only rearward from nominal glass back, plus lower sector swept
   # through the seat; retain all remaining annular glass support.
   main=cyl(25.5+clear,9,0)
   low=cyl(27.5+clear,9,0).intersect(a.B(0,y+4.5,z-22,29.5+2*clear,9,20+2*clear))
   trial=sh.cut(main.union(low))
   row={"inset":inset,"glass_thickness":thick,"clear":clear,
    "glass_residual":details(trial.val().intersect(glass.val())),
    "pcb_residual":details(trial.val().intersect(pcb.val())),
    "back_residual":details(trial.val().intersect(back.val())),
    "route":a.path(screen,{"coque":trial},[(0,-i/4,0) for i in range(81)]),
    "retainer":measure(trial,ret),"screen_retainer":measure(screen,ret),
    "caisson":measure(trial,ca),"socle":measure(trial,ba),
    "valid":valid(trial),"bbox_same":bbox(trial)==bbox(sh)}
   # Check retained seat with thin annular witness behind glass. Contact
   # at actual rear plane is intentional, witness volume is not collision.
   witness=cyl(27.5,.1,rear).cut(cyl(25.5,.1,rear))
   row["seat_fraction"]=round(hit(witness,trial)/volume(witness.val()),5)
   row["candidate"]=inset==.65 and thick==.7 and row["valid"] and row["bbox_same"] and row["route"]["ok"] and row["seat_fraction"]>=.5 and all(row[k]["intersection_mm3"]<.001 for k in ("retainer","caisson","socle"))
   if row["candidate"] and not r.get("export"):
    p=OUT/"A33_COQUE_ECRAN_ESSAI.step"
    cq.exporters.export(trial,str(p))
    q=a.load(p)
    cq.exporters.export(q,str(p.with_suffix(".stl")))
    r["export"]=p.name
   r["tests"].append(row)
   print("A33",json.dumps({k:v for k,v in row.items() if k!="route"}),row["route"]["max"],flush=True)
 r["limites"]=["gabarit PCB et arc inferieur approches, profondeur 8.2 mesuree mais profil axial inconnu","calage axial entretoises, nappe et connecteur non valides","portee mesuree par temoin de .1 mm, pas validation mecanique du verre","aucune liberation impression"]
 (OUT/"AUDIT_A33.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
