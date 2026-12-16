"""A28 : passages des 6 vis, emboitement et correction locale socle.
Aucune modification de la silhouette ni des STL A26/A27.
"""
from pathlib import Path
import math,json
import cadquery as cq
from shapely.geometry import Point
from shapely.ops import unary_union
import etude_a22_allonger_arriere_esp as a22
from auditer_a27_assemblage import read,valid,hit,measure,bbox,volume,FILES,BASE

a1,a19,v6=a22.a1,a22.a19,a22.v6
OUT=Path(__file__).parent/"audit_a28_montage"
OUT.mkdir(exist_ok=True)
def zc(r,h,x,y,z):return v6.cylinder(r,h,x,y,z)
def export(name,w):
    if not valid(w):return False
    p=OUT/(name+".step")
    cq.exporters.export(w,str(p))
    q=cq.importers.importStep(str(p))
    if not valid(q):return False
    cq.exporters.export(q,str(OUT/(name+".stl")))
    return True
def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    sh,ba,ca,ret=[read(FILES[n]) for n in ("coque","socle","caisson","support_ecran")]
    hp,prs,_,_,_,_=a1.envelopes()
    r={"version":"A28","origine":"A26 compléments / A27","alimentation":"reportée",
       "six_vis":[],"montage_vertical":[],"socle_correction":{},
       "liberation_impression":False}
    # Vis posées depuis le dessous : tête et passage dans le socle,
    # engagement dans insert M3 (4 anciennes) ou pilote plastique (2 nouvelles).
    # Gabarits de têtes et outil restent des hypothèses dimensionnelles.
    for i,(x,y) in enumerate(tuple(a1.SCREWS)+((-55.,-10.),(55.,-10.))):
        old=i<4
        shaft=zc(1.5,5.,x,y,0.)
        head=zc(2.9,1.9,x,y,0.)
        driver=zc(2.5,20.,x,y,-20.)
        # enveloppe bossage + jeu; tester exclusivement contre caisson
        boss=zc(4.8 if old else 4.2,12.,x,y,5.)
        guard=zc(5.1 if old else 4.5,12.,x,y,5.)
        engaged=zc(1.5,4.0 if old else 7.0,x,y,5.)
        hole=zc(2.20 if old else 1.20,4.6 if old else 8.2,x,y,5.)
        row={"xy":[x,y],"fixation":"insert M3" if old else "pilote plastique",
             "axe_socle":measure(shaft,ba),"tete_hypothese_socle":measure(head,ba),
             "outil_depuis_dessous":measure(driver,ba),
             "bossage_caisson":measure(boss,ca),"bossage_marge_0p3_caisson":measure(guard,ca),
             "vis_caisson":measure(engaged,ca),
             "alesage_coque":measure(hole,sh),
             "longueur_vis_reelle_non_confirmee":True}
        r["six_vis"].append(row)
        print("VIS",i,row,flush=True)
    # Déplacement du caisson vers le bas hors coque. Mesures discrètes ;
    # vérifier surtout franchissement des 12 mm de bossages inférieurs.
    # Le support d'écran est en place. Le XVF et les câbles restent à traiter.
    for down in (0,.25,.5,1,2,3,4,5,6,8,10,12,14,16,18,20,24,28,32,40,50,60,70,80,90,100):
        moving=ca.translate((0,0,-down))
        row={"descente_mm":down,"coque":measure(moving,sh),
             "support_ecran":measure(moving,ret)}
        r["montage_vertical"].append(row)
        print("INSERTION",down,row,flush=True)
    # Corriger UNIQUEMENT la lèvre du socle au droit des 4 bossages
    # caisson; ne pas rogner la paroi acoustique. La portée Z=5 reste intacte.
    screws=((41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965))
    r["socle_correction"]["avant"]=measure(ba,ca)
    r["socle_correction"]["essais"]=[]
    joint_file=Path(__file__).parent/"audit_a27_assemblage"/"A27_JOINT_PLAT_TRACAGE_ESSAI.step"
    gasket=cq.importers.importStep(str(joint_file)) if joint_file.exists() else None
    for clearance in (.3,.5):
        trial=ba
        for x,y in screws:
            trial=trial.cut(zc(4.2+clearance,2.1,x,y,5.))
        # garde la surface XY, le dessous, la fixation BME et le HP
        row={"jeu_radial_mm":clearance,"valide":valid(trial),
             "bbox_conservee":bbox(trial)==bbox(ba),
             "caisson":measure(trial,ca),"coque":measure(trial,sh),
             "HP_proxy":measure(trial,hp),
             "volume_retire_mm3":round(volume(ba.val())-volume(trial.val()),4)}
        # vérifier le dessous du joint à partir du gabarit A27 ramené
        # dans la portée solide entre Z=4.5 et 5.
        if gasket is not None:
            under=gasket.translate((0,0,-.5))
            row["couverture_portee_joint"]=round(hit(under,trial)/volume(under.val()),6)
        row["candidat"]=row["valide"] and row["bbox_conservee"] and row["caisson"]["intersection_mm3"]<.001 and row["coque"]["intersection_mm3"]<.001 and row.get("couverture_portee_joint",0)>=.999
        if row["candidat"]:
            row["export"]=export("A28_SOCLE_LEVRE_DEGAGEE_ESSAI",trial)
        r["socle_correction"]["essais"].append(row)
        if row.get("export"):break
    r["limites"]=["trajectoire verticale discrète sans HP ni PR montés, sans câbles",
      "têtes vis outil et profondeur engagement à confirmer matériel",
      "le jeu statique ne prouve ni assemblage ni tolérances FDM",
      "HP/PR profil réel, joints, écran, clips et BME restent non validés"]
    (OUT/"AUDIT_A28.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
    print("A28 terminé, pas de libération impression",flush=True)
if __name__=="__main__":main()
