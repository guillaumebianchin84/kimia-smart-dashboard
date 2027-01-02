"""A31 - faisabilite ESP32 horizontal sous XVF, lecture seule sur STEP A29.
Aucune modification de coque, caisson, socle, fixation ni fichier precedent.
Recherche XY via projection exacte a la tolerance de tessellation de chaque
solide tronque a la bande Z ; contre-verification CAO des meilleurs candidats.
"""
from pathlib import Path
import math,json
import cadquery as cq
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
import etude_a22_allonger_arriere_esp as a22
from auditer_a27_assemblage import read,measure,valid,hit,FILES
a1,a19,v6=a22.a1,a22.a19,a22.v6
HERE=Path(__file__).parent
OUT=HERE/"etude_a31_esp_horizontal"
OUT.mkdir(exist_ok=True)
def load(p):
    q=cq.importers.importStep(str(p))
    assert valid(q),p
    return q
def project(w,z0,z1):
    # projection of clipped solid incl top/bottom faces, not just vertices
    s=w.intersect(a1.B(0.,0.,(z0+z1)/2,300.,300.,z1-z0)).val()
    polys=[]
    for solid in s.Solids():
        vs,ts=solid.tessellate(.12,.15)
        for t in ts:
            p=Polygon([(vs[i].x,vs[i].y) for i in t])
            if p.is_valid and p.area>1e-8:polys.append(p)
    return unary_union(polys) if polys else Polygon()
def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    # Compare shell both with and without old ESP clips; neither is edited.
    sh=read("00_A26_COQUE_6VIS_XVF_MICROS_RAINURE")
    sh_old=read(FILES["coque"])
    ca=load(HERE/"audit_a29_montage/A29_CAISSON_DEGAGEMENT_MONTAGE_ESSAI.step")
    ret=read(FILES["support_ecran"])
    hp,prs,_,_,_,_=a1.envelopes()
    zpcb=v6.BODY_TOP+4.8
    plugs=[]
    for side in (-1,1):
        py=side*18.+v6.TOP_CENTER_Y
        plugs.append(a1.B(0.,py,zpcb-10.,33.,8.,20.).rotate((0,py,0),(0,py,1),90))
    report={"revision":"A31 faisabilite uniquement","ancien_conserve":True,
      "PCB_XVF_Z_mm":zpcb,"ESP_mesure_mm":[64,28,13],
      "connecteur_XVF_hypotheses_mm":[33,8,20],
      "hypotheses":["positions alternatives, non mesurees; les 2 simultanees = prudence",
        "gabarit reserve ESP 70x34x15 = 3mm peripherie et 1mm haut/bas, pas de cable reel",
        "fixations a concevoir, acces et antenne a verifier",
        "projection approx tessellation .12mm, controle exact sur finalistes"],
      "scans":[]}
    # nominal upper board gap 2.8 to 5.8mm, envelope one mm thicker both sides.
    for z in (zpcb-12.3,zpcb-10.3,zpcb-9.3):
        z0,z1=z-7.5,z+7.5
        fixed={"coque_sans_anciens_clips":sh,"caisson":ca,"support_ecran":ret,
               "PR_gauche":prs[0],"PR_droit":prs[1],"HP":hp}
        pp={n:project(w,z0,z1) for n,w in fixed.items()}
        oldproj=project(sh_old,z0,z1)
        pplug=[project(w,z0,z1).buffer(5.) for w in plugs]
        pother=unary_union([p for n,p in pp.items() if n!="caisson"]).buffer(.5)
        pca=pp["caisson"].buffer(.5)
        free_domain=v6.PROFILE.buffer(-.5)
        for mode,indices in (("deux_hypotheses",[0,1]),("prise_moins",[0]),("prise_plus",[1])):
            forbidden=unary_union([pother]+[pplug[i] for i in indices])
            ranked=[]
            for ang in range(0,180,15):
                f0=rotate(box(-35,-17,35,17),ang,origin=(0,0))
                for x in range(-40,41,3):
                    for y in range(-46,47,3):
                        f=translate(f0,x,y)
                        if not free_domain.covers(f):continue
                        if f.intersects(forbidden):continue
                        overlap=f.intersection(pca).area
                        ranked.append((overlap,-f.distance(forbidden),x,y,ang))
            ranked.sort()
            row={"Z_centre_mm":round(z,3),"mode":mode,
                 "nombre_positions_hors_caisson":len(ranked),
                 "nombre_sans_collision_caisson_projection":sum(q[0]<1e-6 for q in ranked),
                 "meilleurs":[]}
            # Best positions in existing cavity or minimum projected roof
            # conflict. A positive roof overlap is not a proposed cut.
            for ov,ngap,x,y,ang in ranked[:5]:
                def geom(dx,dy,dz):
                    return a1.B(0.,0.,z,dx,dy,dz).rotate((0,0,0),(0,0,1),ang).translate((x,y,0))
                board=geom(64,28,13)
                reserve=geom(70,34,15)
                obstacles=dict(fixed,coque_avec_anciens_clips=sh_old)
                obstacles.update({f"prise_{i}":plugs[i] for i in indices})
                ms={n:measure(reserve,w) for n,w in obstacles.items()}
                cand={"centre_xyz_mm":[x,y,round(z,3)],"angle_deg":ang,
                      "intersection_toit_projection_mm2":round(ov,3),
                      "reserve_vs_obstacles":ms,"PCB_vs_caisson":measure(board,ca),
                      "jeu_PCB_XVF_mm":round(zpcb-(z+6.5),3),
                      "ancien_clips_overlap_proj_mm2":round(translate(rotate(box(-35,-17,35,17),ang,origin=(0,0)),x,y).intersection(oldproj).area,3)}
                cand["reserve_passe_sans_changer_caisson"]=all(v["intersection_mm3"]<.001 and v["jeu_mm"]>=.49 for n,v in ms.items() if n!="coque_avec_anciens_clips") and all(ms[f"prise_{i}"]["jeu_mm"]>=4.9 for i in indices)
                row["meilleurs"].append(cand)
            report["scans"].append(row)
            print("A31",z,mode,len(ranked),row["nombre_sans_collision_caisson_projection"],json.dumps(row["meilleurs"][:1]),flush=True)
    (OUT/"FAISABILITE_A31.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("A31 TERMINE : aucun STEP modifie",flush=True)
if __name__=="__main__":main()
