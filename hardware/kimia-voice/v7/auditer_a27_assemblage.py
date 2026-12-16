"""A27: audit indépendant sur STEP A26, sans écraser les pièces ni changer A22.
Un succès CI signifie seulement que les calculs sont terminés.
"""
from pathlib import Path
import math, json, itertools, hashlib
import cadquery as cq
from shapely.geometry import Point
from shapely.ops import unary_union
import etude_a22_allonger_arriere_esp as a22

a1,a19,v6=a22.a1,a22.a19,a22.v6
BASE=Path(__file__).parent/"preview_a26_consolidation_FIXATIONS"
OUT=Path(__file__).parent/"audit_a27_assemblage"
OUT.mkdir(exist_ok=True)
FILES={
 "coque":"complements/05_A26_COQUE_SUPPORT_ESP_SUSPENDU_ESSAI",
 "socle":"complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE",
 "caisson":"00_A26_CAISSON_4VIS_8PR",
 "support_ecran":"02_A26_SUPPORT_ECRAN_ENTRAXES_REELS_ETUDE",
}
def valid(w): return w.val().isValid() and len(w.solids().vals())==1
def read(stem):
    w=cq.importers.importStep(str(BASE/(stem+".step")))
    if not valid(w): raise ValueError("STEP invalide: "+stem)
    return w
def volume(s): return sum(abs(x.Volume()) for x in s.Solids())
def hit(a,b): return volume(a.val().intersect(b.val()))
def measure(a,b):
    v=hit(a,b)
    return dict(intersection_mm3=round(v,5),jeu_mm=round(a.val().distance(b.val()),4) if v<.001 else 0.,
                seuil_etude_sans_collision=v<.001)
def B(*args): return a1.B(*args)
def zc(*args): return v6.cylinder(*args)
def xc(*args): return a1.xcyl(*args)
def bbox(w):
    b=w.val().BoundingBox()
    return [round(x,4) for x in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]
def safe(fn):
    try:return fn()
    except Exception as e:return {"erreur":repr(e),"controle_non_valide":True}
def output(name,obj):
    if not valid(obj): return False
    p=OUT/(name+".step")
    cq.exporters.export(obj,str(p))
    q=cq.importers.importStep(str(p))
    if not valid(q): return False
    cq.exporters.export(q,str(OUT/(name+".stl")))
    return True

def main():
    a22.rebuild_profile(2.)
    a19.LOCAL_WALL=3.2
    a19.BOARD_CLEAR=.65
    parts={name:read(stem) for name,stem in FILES.items()}
    sh,ba,ca,ret=(parts[k] for k in ("coque","socle","caisson","support_ecran"))
    hp,prs,_,old_screen,old_xvf,fronts=a1.envelopes()
    board=B(0,54.5,65.,28.,13.,64.)
    bme=B(44.,35.,-5.,13.5,10.5,6.)
    xvf_z=v6.BODY_TOP+4.8
    xvf=zc(50.25,1.1,0.,v6.TOP_CENTER_Y,xvf_z)
    screen=v6.axis_y_cylinder(27.5,8.2,0.,v6.FRONT_Y+.65,v6.SCREEN_Z)
    pieces=dict(parts,HP_proxy=hp,PR_gauche=prs[0],PR_droit=prs[1],ESP_nu=board,
                 BME_6mm_hypothese=bme,XVF_PCB=xvf,ecran_proxy=screen)
    r={"revision":"A27 contre-audit A26 exporté","source":"STEP A26, non modifiés",
       "limites":["gabarits non équivalents à des modèles fabricant","BME 6 mm hypothétique",
                  "écran profondeur 8.2 mm, position axiale à confirmer","pas de validation physique",
                  "connecteur alimentation reporté"],"pieces":{}}
    for name,stem in FILES.items():
        w=parts[name];p=BASE/(stem+".step")
        r["pieces"][name]={"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
                           "valide_import":valid(w),"bbox_xyz_min_max":bbox(w)}
    r["paires"]={}
    for (n,a),(m,b) in itertools.combinations(pieces.items(),2):
        r["paires"][n+"/"+m]=safe(lambda:measure(a,b))
    # Les interfaces de fixation intentionnelles ne sont pas assimilées à
    # des collisions interdites. Toutes sont consignées, sans filtre.
    r["XVF_prise_90"]={}
    for side in (-1,1):
        py=side*18.+v6.TOP_CENTER_Y
        plug=B(0.,py,xvf_z-10.,33.,8.,20.).rotate((0,py,0),(0,py,1),90)
        r["XVF_prise_90"][str(side)]={k:safe(lambda w=w:measure(plug,w))
              for k,w in pieces.items() if k not in ("XVF_PCB",)}
    # Vérifier les clips/socle ajoutés contre les autres pièces et composants,
    # plutôt que seulement les objets vérifiés dans le premier script.
    added_sh=sh.cut(read("00_A26_COQUE_6VIS_XVF_MICROS_RAINURE"))
    added_ba=ba.cut(read("00_A26_SOCLE_6VIS_HP_CORRIGE"))
    r["ajouts"]={}
    for n,obj in (("clips_ESP",added_sh),("support_BME",added_ba)):
        r["ajouts"][n]={k:safe(lambda w=w:measure(obj,w)) for k,w in pieces.items()
                       if k != ("coque" if n=="clips_ESP" else "socle")}
    # Sensibilité HP au profil inconnu: Ø69 maxi, aimant Ø59, profondeur
    # 42.5 mm depuis la face avant (-2 dans ce repère), bride 1 mm.
    # Trois positions de transition arbitraires + enveloppe max prudente.
    r["HP_sensibilite_profil"]=[]
    for transition in (6.,15.,25.,41.5):
        h1=zc(34.5,transition,0.,a1.HP_Y,-1.)
        tail=41.5-transition
        proxy=h1 if tail<=0 else h1.union(zc(29.5,tail,0.,a1.HP_Y,-1.+transition))
        r["HP_sensibilite_profil"].append({"transition_mm":transition,
          "hypothese_non_mesuree":True,"caisson":safe(lambda:measure(proxy,ca)),
          "socle":safe(lambda:measure(proxy,ba))})
    # Contrôle des huit avant-trous PR: matière réellement présente sur
    # des disques au-delà du fond du perçage, sur le STEP réimporté.
    r["PR_fonds_pilotes"]=[]
    for sign in (-1,1):
        face=sign*a1.PR_X
        for y in (a1.PR_Y-23,a1.PR_Y+23):
            for z in (a1.PR_Z-23,a1.PR_Z+23):
                slabs=[]
                for depth in (0.25,0.75,1.25,1.75):
                    start=face-3.8-depth-.2 if sign==1 else face+3.8+depth
                    disk=xc(1.3,.2,start,y,z)
                    coverage=hit(disk,ca)/volume(disk.val())
                    slabs.append({"profondeur_apres_fond_mm":depth,"fraction_matiere":round(coverage,5)})
                r["PR_fonds_pilotes"].append({"cote":sign,"yz":[y,z],"tranches":slabs,
                     "fond_local_couvert":all(s["fraction_matiere"]>.999 for s in slabs)})
    # Recherche d'un joint plat fermé sur les deux portées existantes.
    # Contourne les vis en intégrant leurs bossages au contour extérieur
    # ou en passant à l'intérieur. Aucun trou/gorge dans le plastique.
    F=a19.F_LOW
    screws=[(41.738,29.225),(-41.738,29.225),(-47.079,-32.965),(47.079,-32.965)]
    guards=unary_union([Point(x,y).buffer(2.0,32) for x,y in screws])
    bosses=unary_union([Point(x,y).buffer(4.2,32) for x,y in screws])
    r["joint_plat"]={"candidats":[],"selection":None,"etancheite_reelle":False}
    seat=float(v6.BASE_H)
    # echantillons fins dans les solides réels de part et d'autre du plan.
    # On exige 99.9% de portée sur chacune, et zéro chevauchement vis.
    for width in (1.4,1.2,1.0,.8):
        if r["joint_plat"]["selection"]:break
        for mode,outline in (("bossages_exterieurs",F.union(bosses)),
                             ("contournement_interieur",F.difference(guards.buffer(width+.3))),
                             ("contour_original",F)):
            if r["joint_plat"]["selection"]:break
            for offset in (.15,.35,.55,.8,1.1,1.4,1.7,2.0):
                outer=outline.buffer(-offset)
                inner=outline.buffer(-offset-width)
                if outer.geom_type!="Polygon" or inner.geom_type!="Polygon":continue
                ring=outer.difference(inner)
                if ring.geom_type!="Polygon" or len(ring.interiors)!=1 or not ring.is_valid:continue
                screw_area=ring.intersection(guards).area
                if screw_area>1e-5:continue
                try:
                    def ring_at(z,h):
                        return a1.solid(outer,z,h).cut(a1.solid(inner,z-.01,h+.02))
                    under=ring_at(seat-.12,.10)
                    over=ring_at(seat+.02,.10)
                    cov_base=hit(under,ba)/volume(under.val())
                    cov_ca=hit(over,ca)/volume(over.val())
                    row={"mode":mode,"largeur_mm":width,"retrait_mm":offset,
                        "aire_mm2":round(ring.area,4),"conflit_vis_mm2":round(screw_area,6),
                        "couverture_socle":round(cov_base,6),"couverture_caisson":round(cov_ca,6)}
                    r["joint_plat"]["candidats"].append(row)
                    if min(cov_base,cov_ca)>=.999:
                        guide=ring_at(seat,.5)
                        row["export_gabarit_non_imprimable"]=output("A27_JOINT_PLAT_TRACAGE_ESSAI",guide)
                        if row["export_gabarit_non_imprimable"]:
                            r["joint_plat"]["selection"]=row
                            break
                except Exception as e:r["joint_plat"]["candidats"].append({"mode":mode,"erreur":repr(e)})
    # Un seul fichier de visualisation des pièces simultanées, non fusionnées.
    cq.exporters.export(cq.Compound.makeCompound([w.val() for w in parts.values()]),
                        str(OUT/"A27_ASSEMBLAGE_4_PIECES_VISUALISATION.step"))
    r["validite_apres_calcul"]={k:valid(w) for k,w in parts.items()}
    r["liberation_impression"]=False
    r["reste_a_verifier"]=["mesures profil HP et montage réel","câbles et démontage",
        "fixations ESP antichute et BME hauteur réelle","microphones et joints acoustiques",
        "tolérances FDM, épaisseur locale, serrage, étanchéité et débattement PR"]
    (OUT/"AUDIT_A27.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
    print("A27 audit terminé; impression non libérée",flush=True)
if __name__=="__main__":main()
