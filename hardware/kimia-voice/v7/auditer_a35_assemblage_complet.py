"""A35: audit of actual combined A32/A34 STEP parts. No edits to prior geometry.
Independent static matrix, staged insertion/removal, joint and clearances.
"""
import json,math,itertools
from pathlib import Path
import cadquery as cq
import etudier_a32_montage_cible as a
from auditer_a27_assemblage import measure,hit,valid,bbox,volume
v6=a.v6
OUT=Path(__file__).parent/"audit_a35_assemblage_complet"
OUT.mkdir(exist_ok=True)
def main():
 a.a22.rebuild_profile(2.)
 a.a19.LOCAL_WALL=3.2
 a.a19.BOARD_CLEAR=.65
 parts={n:a.load(a.HERE/p) for n,p in {
 "coque":"etude_a34_fixation_ecran/A34_COQUE_ECRAN_1MM_ESSAI.step",
 "support_ecran":"etude_a34_fixation_ecran/A34_SUPPORT_ECRAN_3M2_ESSAI.step",
 "caisson":"etude_a32_montage_cible/A32_CAISSON_OUVERTURES_PR_ESSAI.step",
 "socle":"etude_a32_montage_cible/A32_SOCLE_OUVERTURE_HP_ESSAI.step"}.items()}
 sh,ret,ca,ba=(parts[n] for n in ("coque","support_ecran","caisson","socle"))
 hp=a.hp_model()
 pr=[a.pr_model(s) for s in (-1,1)]
 esp=a.B(0,54.5,65,28,13,64)
 bme=a.B(44,35,-5,13.5,10.5,6)
 zpcb=v6.BODY_TOP+4.8
 xv=a.zc(50.25,1.1,0,v6.TOP_CENTER_Y,zpcb)
 plugs=[a.B(0,v6.TOP_CENTER_Y+s*18,zpcb-10,33,8,20).rotate((0,v6.TOP_CENTER_Y+s*18,0),(0,v6.TOP_CENTER_Y+s*18,1),90) for s in (-1,1)]
 y=v6.FRONT_Y; z=v6.SCREEN_Z
 def cyl(rad,dep,offset,x=0,zz=z):return a.yc(rad,dep,x,y+offset,zz)
 pts=[(0,z-14.85+math.sqrt(38.5**2-14.75**2)),(-14.75,z-14.85),(14.75,z-14.85)]
 glass=cyl(27.5,1,.65)
 pcb=cyl(25.5,3.2,1.65).union(cyl(27.5,3.2,1.65).intersect(a.B(0,y+3.25,z-22,29.5,3.2,20)))
 screen=a.union([glass,pcb]+[cyl(2.5,4,4.85,x,zz) for x,zz in pts])
 objs=dict(parts,HP=hp,PR_gauche=pr[0][0],PR_droit=pr[1][0],ESP=esp,BME_6mm=bme,XVF=xv,ecran=screen)
 r={"revision":"A35","liberation_impression":False,"pieces":{n:{"bbox":bbox(w),"valid":valid(w)} for n,w in parts.items()},"paires":{},"trajets":{}}
 for (n,w),(m,q) in itertools.combinations(objs.items(),2):
  r["paires"][n+"/"+m]=measure(w,q)
 r["prises_XVF"]=[{n:measure(p,w) for n,w in objs.items() if n!="XVF"} for p in plugs]
 def route(n,w,obs,offsets):
  q=a.path(w,obs,offsets)
  r["trajets"][n]=q
  print("A35",n,q["ok"],q["max"],flush=True)
 def down(end=108,step=2):
  return [(0,0,-d) for d in sorted(set([0,.25,.5,1]+list(range(2,end+1,step))+[end]))]
 route("XVF_nu",xv,{"coque":sh},down())
 route("ESP",esp,{"coque":sh,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]},[(0,-d,0) for d in range(13)]+[(0,-12,p[2]) for p in down(104)])
 route("support_ecran",ret,{"coque":sh,"XVF":xv,"ESP":esp},[(0,d/4,0) for d in range(5)]+[(0,1,p[2]) for p in down(92)])
 route("ecran",screen,{"coque":sh,"support":ret,"ESP":esp,"XVF":xv},[(0,-i/4,0) for i in range(81)])
 obs={"coque":sh,"support":ret,"ecran":screen,"ESP":esp,"XVF":xv,"prise1":plugs[0],"prise2":plugs[1]}
 # Composite caisson fitted with PRs, each rigid part checked along identical path.
 for n,w in (("caisson",ca),("PR_gauche",pr[0][0]),("PR_droit",pr[1][0])):
  route(n+"_equipe",w,obs,down())
 # HP mounted to base before base insertion. BME 6mm only a hypothesis.
 for n,w in (("socle",ba),("HP",hp),("BME_6mm",bme)):
  route(n+"_socle_equipe",w,dict(obs,caisson=ca,PR_gauche=pr[0][0],PR_droit=pr[1][0]),down(52))
 # Validate joint and operating PR front envelope.
 joint=a.load(a.HERE/"audit_a27_assemblage/A27_JOINT_PLAT_TRACAGE_ESSAI.step")
 under=joint.translate((0,0,-.5))
 r["joint"]={"portee_socle":round(hit(under,ba)/volume(under.val()),6),"portee_caisson":round(hit(joint,ca)/volume(joint.val()),6)}
 r["excursion_PR"]=[{n:measure(f,w) for n,w in parts.items() if n!="caisson"} for p,f in pr]
 r["intersections_statiques"]={n:q for n,q in r["paires"].items() if q["intersection_mm3"]>.001}
 r["jeux_faibles"]={n:q for n,q in r["paires"].items() if q["intersection_mm3"]<.001 and q["jeu_mm"]<.3}
 r["limites"]=["gabarits partiels et pas de modele exact des prises de bord XVF; disque nu uniquement",
 "BME 6mm requiert fils directs ou connecteur coude, pas 19mm existant",
 "cables, vis, effort de serrage, maintien en vibration, tolerances FDM et etancheite physique non verifies",
 "trajectoires echantillonnees reversibles geometriquement, non preuve continue",
 "contact intentionnel sur appuis doit etre distingue des jeux faibles"]
 compound=cq.Compound.makeCompound([w.val() for w in parts.values()])
 cq.exporters.export(compound,str(OUT/"A35_ASSEMBLAGE_4_PIECES_VISUALISATION.step"))
 cq.exporters.export(compound,str(OUT/"A35_ASSEMBLAGE_4_PIECES_VISUALISATION.stl"))
 (OUT/"AUDIT_A35.json").write_text(json.dumps(r,indent=2)+"\n")
 print("A35 STATIC",json.dumps(r["intersections_statiques"]),flush=True)
 print("A35 JOINT",r["joint"],flush=True)
if __name__=="__main__":main()
