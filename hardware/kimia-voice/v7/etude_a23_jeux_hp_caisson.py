"""KIMIA V7 A23 — scan indépendant des jeux HP/caisson depuis A22 +2 mm.
Ne modifie ni A3 ni A22. Essai numérique seulement ; pas prêt à imprimer.
Vérifie si petits déplacements latéraux ESP et épaisseur locale 2.8–3.2 mm
augmentent la marge HP tout en gardant la coque +2 mm inchangée.
"""
import json
from pathlib import Path
import cadquery as cq
import etude_a22_allonger_arriere_esp as a22

a19 = a22.a19
a1 = a22.a1
a3 = a22.a3
v6 = a22.v6
OUT = Path(__file__).parent / "etude_a23_jeux_hp_caisson"
OUT.mkdir(exist_ok=True)

def test_case(cx, cy, wall, shell, hp, prs, screen, xvf):
    a19.LOCAL_WALL = wall
    a19.BOARD_CLEAR = .65
    chamber, air, board = a19.chamber(cx, cy, 65.)
    overlaps = {
        "ESP_coque": a22.hit(board, shell),
        "ESP_caisson": a22.hit(board, chamber),
        "ESP_HP": a22.hit(board, hp),
        "ESP_PR_gauche": a22.hit(board, prs[0]),
        "ESP_PR_droit": a22.hit(board, prs[1]),
        "ESP_ecran": a22.hit(board, screen),
        "ESP_XVF": a22.hit(board, xvf),
        "caisson_coque": a22.hit(chamber, shell),
        "caisson_HP": a22.hit(chamber, hp),
        "caisson_ecran": a22.hit(chamber, screen),
        "caisson_XVF": a22.hit(chamber, xvf),
        "air_paroi": a22.hit(air, chamber),
    }
    pr_hits = [a22.hit(chamber, p) for p in prs]
    hp_gap = a22.distance(chamber, hp)
    shell_gap = a22.distance(board, shell)
    air_net = (a22.vol(air) - a22.vol(air.intersect(hp.union(prs[0]).union(prs[1])))) / 1000.
    geometry_ok = (chamber.val().isValid() and len(chamber.solids().vals()) == 1
                   and all(v < .05 for v in overlaps.values())
                   and all(v <= 166.55 for v in pr_hits))
    feasible = geometry_ok and wall >= 3.0 and shell_gap >= .8 and hp_gap >= .5
    row = {
        "ESP_centre_XYZ_mm": [cx, cy, 65.0],
        "paroi_locale_mm": wall,
        "jeu_ESP_coque_mm": shell_gap,
        "jeu_HP_caisson_mm": hp_gap,
        "volume_net_theorique_ml": round(air_net, 3),
        "collisions_nouvelles_mm3": overlaps,
        "PR_contacts_herites_mm3": pr_hits,
        "caisson_solide_valide": chamber.val().isValid(),
        "nombre_solides_caisson": len(chamber.solids().vals()),
        "tests_gabarits_ok": geometry_ok,
        "critere_etude_HP_0p5_ESP_0p8_paroi_3p0": feasible,
        "limite": "ESP nu, HP/PR simplifiés; fils, fixation, joint et prise absents"
    }
    return row, chamber

def run():
    a3.a2.original_shell = a3.design_shell
    a22.rebuild_profile(2.)
    sh = a3.a2.smooth_shell()
    hp, prs, _, screen, xvf, _ = a1.envelopes()
    cases = [(0.,54.5,3.2)]
    cases += [(0.,54.5,w) for w in (3.1,3.0,2.9,2.8)]
    cases += [(x,54.5,3.2) for x in (-6.,-3.,3.,6.)]
    cases += [(x,54.5,3.0) for x in (-6.,-3.,3.,6.)]
    results=[]
    best=None
    for cx,cy,w in cases:
        try:
            row,ch=test_case(cx,cy,w,sh,hp,prs,screen,xvf)
            results.append(row)
            print("A23_TRIAL",json.dumps(row,ensure_ascii=False),flush=True)
            rank=(row["critere_etude_HP_0p5_ESP_0p8_paroi_3p0"],
                  row["tests_gabarits_ok"],
                  min(row["jeu_ESP_coque_mm"],.8),
                  min(row["jeu_HP_caisson_mm"],.5),
                  w,
                  row["volume_net_theorique_ml"])
            if best is None or rank>best[0]:best=(rank,row,ch)
        except Exception as exc:
            err={"ESP_centre_XYZ_mm":[cx,cy,65.],
                 "paroi_locale_mm":w,"echec_CAO":str(exc)}
            results.append(err)
            print("A23_ERROR",json.dumps(err,ensure_ascii=False),flush=True)
    passing=[r for r in results if r.get("critere_etude_HP_0p5_ESP_0p8_paroi_3p0")]
    report={
        "study":"A23 conservation carrosserie A22 +2mm et HP fixe; scanner degagements paroi/ESP",
        "reference_A22":"132.135 x 135.857 x 117 mm",
        "etude_non_imprimable":True,
        "criteres_exploratoires":{"ESP_coque_min_mm":.8,"HP_caisson_min_mm":.5,"paroi_locale_min_mm":3.0},
        "candidates":results,
        "nombre_de_variantes":len(cases),
        "candidates_favorables":len(passing),
        "meilleure_option_SELON_CRITERES_LIMITES":best[1] if best else None,
        "decision":"ESSAI_DE_GABARITS_SEULEMENT; VALIDATION_PHYSIQUE_ABSENTE",
        "attention":"La garde prise arrière est différée, incompatibilités PR préexistantes, vrai HP et câblage pas intégrés"
    }
    (OUT/"AUDIT_A23.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    if best:
        cq.exporters.export(best[2],str(OUT/"A23_CAISSON_MEILLEUR_ESSAI_NON_IMPRIMABLE.step"))
    print("A23_BILAN",json.dumps({"favorables":len(passing),"meilleur":best[1] if best else None},ensure_ascii=False),flush=True)

if __name__=="__main__":run()
