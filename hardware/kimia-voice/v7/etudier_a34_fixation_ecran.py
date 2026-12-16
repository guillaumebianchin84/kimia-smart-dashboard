"""A34: real measured 1mm glass, retain .65mm front inset; correct axial
seat and 3 M2 standoffs independently, without altering exterior envelope.
No previous exports modified. Physical clamping is not proven.
"""
import json,math
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import read,FILES,measure,hit,valid,bbox,volume
v6=a.v6
OUT=Path(__file__).parent/"etude_a34_fixation_ecran"
OUT.mkdir(exist_ok=True)
def main():
 a.a22.rebuild_profile(2.)
 a.a19.LOCAL_WALL=3.2
 a.a19.BOARD_CLEAR=.65
 sh=a.load(a.HERE/"etude_a33_ecran/A33_COQUE_ECRAN_ESSAI.step")
 ret=read(FILES["support_ecran"])
 ca=a.load(a.HERE/"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step")
 ba=a.load(a.HERE/"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step")
 y=v6.FRONT_Y;z=v6.SCREEN_Z
 inset=.65;thick=1.;rear=inset+thick;tip=inset+8.2
 pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
 old_tip=16.2-v6.SCREEN_SPACER_LENGTH
 def cyl(rad,depth,offset,x=0,zz=z):return a.yc(rad,depth,x,y+offset,zz)
 glass=cyl(27.5,thick,inset)
 # measured 4mm brass standoffs, total 8.2 from glass. Their OD and PCB
 # component envelope remain approximations. No fictitious solid back disk.
 pcbdepth=8.2-thick-4.
 pcb=cyl(25.5,pcbdepth,rear).union(cyl(27.5,pcbdepth,rear).intersect(a.B(0,y+rear+pcbdepth/2,z-22,29.5,pcbdepth,20)))
 studs=[cyl(2.5,4.,tip-4.,x,zz) for x,zz in pts]
 screen=a.union([glass,pcb]+studs)
 esp=a.B(0,54.5,65,28,13,64)
 xv=a.zc(50.25,1.1,0,v6.TOP_CENTER_Y,v6.BODY_TOP+4.8)
 r={"revision":"A34","source":"main PLAN_MONTAGE_V6 releve 13/12: verre 1 mm, profondeur 8.2, entretoises 4","liberation_impression":False,"ancien_conserve":True,"tests":[],"fixations_xy":[[x,zz] for x,zz in pts],"old_tip_relative_mm":old_tip,"new_tip_relative_mm":tip}
 # use .02mm relief behind glass to avoid numerical coincidence, check
 # seat at exact plane and preserve initial .65 inset and opening diameter.
 for axial in (0.,.05,.10):
  trial=sh.cut(cyl(27.7,rear+axial-1.30,1.30))
  witness=cyl(27.5,.1,rear+axial).cut(cyl(25.5,.1,rear+axial))
  seat=round(hit(witness,trial)/volume(witness.val()),5)
  route=a.path(screen,{"coque":trial},[(0,-i/4,0) for i in range(81)])
  row={"axial_clear_mm":axial,"seat_fraction":seat,"route":route,"valid":valid(trial),"bbox_same":bbox(trial)==bbox(sh),"caisson":measure(trial,ca),"socle":measure(trial,ba)}
  # extension of support ends forward by .9mm, with .15/.30 axial
  # shim alternatives for measured variation. Preserve screw axes and holes.
  row["supports"]=[]
  for shim in (0.,.15,.30):
   newend=tip+axial+shim
   candidate=ret
   for x,zz in pts:
    ext=cyl(3.7,old_tip-newend+.25,newend,x,zz).cut(cyl(1.2,old_tip-newend+.45,newend-.1,x,zz))
    candidate=candidate.union(ext)
   final={"screen":measure(candidate,screen),"coque":measure(candidate,trial),"caisson":measure(candidate,ca),"socle":measure(candidate,ba),"ESP":measure(candidate,esp),"XVF":measure(candidate,xv)}
   sr=a.path(candidate,{"coque":trial,"XVF":xv,"ESP":esp},[(0,1,-d) for d in (0,1,2,3,5,8,10,15,20,25,30,40,50,60,70,80,90)]+[(0,d/4,0) for d in (4,3,2,1,0)])
   er=a.path(screen,{"coque":trial,"support":candidate},[(0,-i/4,0) for i in range(81)])
   supportrow={"shim_mm":shim,"extension_mm":round(old_tip-newend,4),"valid":valid(candidate),"final":final,"support_route":sr,"screen_route_with_support":er}
   supportrow["candidate"]=valid(candidate) and row["valid"] and row["bbox_same"] and row["seat_fraction"]>=.5 and row["route"]["ok"] and sr["ok"] and er["ok"] and max(v["intersection_mm3"] for v in final.values())<.001 and final["screen"]["jeu_mm"]<=.16 and row["caisson"]["intersection_mm3"]<.001 and row["socle"]["intersection_mm3"]<.001
   if supportrow["candidate"] and not r.get("exports"):
    for name,q in (("A34_COQUE_ECRAN_1MM_ESSAI",trial),("A34_SUPPORT_ECRAN_3M2_ESSAI",candidate)):
     p=OUT/(name+".step")
     cq.exporters.export(q,str(p))
     q2=a.load(p)
     cq.exporters.export(q2,str(p.with_suffix(".stl")))
    r["exports"]=["A34_COQUE_ECRAN_1MM_ESSAI","A34_SUPPORT_ECRAN_3M2_ESSAI"]
   row["supports"].append(supportrow)
   print("A34",axial,shim,seat,route["max"],sr["max"],er["max"],final,flush=True)
  r["tests"].append(row)
  # first write partial report after each complete group
  (OUT/"AUDIT_A34.json").write_text(json.dumps(r,indent=2)+"\n")
  if r.get("exports"):break
 r["limites"]=["diametre entretoises laiton 5 mm approxime, composants et nappe non modelises","assise et serrage verre a tester physiquement; jeu axial nominal n'est pas une force de serrage","vis longueur engagement et acces outil non valides","pas de liberation impression"]
 (OUT/"AUDIT_A34.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
