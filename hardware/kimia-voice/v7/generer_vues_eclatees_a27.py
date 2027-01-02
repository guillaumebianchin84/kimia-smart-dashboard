"""A27 : aperçu éclaté à partir des 3 STL existants, sans modification CAO.

Génère un STL de visualisation (pièces décalées en Z) et deux PNG
calculés directement depuis les triangles des trois fichiers STL.
AUCUNE pièce 3D n'est éditée ou déclarée imprimable.
"""
from pathlib import Path
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
SRC = HERE / "preview_a26_consolidation_FIXATIONS"
OUT = HERE / "preview_a27_vue_eclatee"
OUT.mkdir(exist_ok=True)
PARTS = [
    ("complements/05_A26_COQUE_SUPPORT_ESP_SUSPENDU_ESSAI.stl", "1. Coque extérieure", 120.0, "#e6e9ed"),
    ("00_A26_CAISSON_4VIS_8PR.stl", "2. Caisson acoustique", 0.0, "#2678b5"),
    ("complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.stl", "3. Socle inférieur", -35.0, "#737b83"),
]

def get_parts():
    parts = []
    for filename, label, dz, color in PARTS:
        m = trimesh.load_mesh(str(SRC / filename), process=False)
        if not isinstance(m, trimesh.Trimesh):
            raise TypeError("STL non interprétable: " + filename)
        original_bounds = m.bounds.copy()
        m.apply_translation([0,0,dz])
        parts.append((label, m, color))
        print(f"PIECE {label}: faces={len(m.faces)} original_bounds={np.round(original_bounds,2).tolist()} decalage_Z={dz}",flush=True)
    return parts

def view(parts, angle, name):
    fig = plt.figure(figsize=(10.5, 11.5), facecolor="#f9fafc")
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    ax.set_facecolor("#f9fafc")
    light = np.array([-.45,-.5,.75], dtype=float)
    light /= np.linalg.norm(light)
    from matplotlib.colors import to_rgb
    for label, mesh, color in parts:
        # Conserver absolument tous les triangles en image : un simple
        # sous-échantillonnage supprimerait des faces et ferait apparaître
        # des ouvertures fictives dans la coque.
        triangles = mesh.triangles
        normals = mesh.face_normals
        brightness = 0.52 + 0.48 * np.maximum(0, normals @ light)
        rgb = np.array(to_rgb(color))
        shades = np.clip(brightness[:,None] * rgb[None,:],0,1)
        poly = Poly3DCollection(triangles, facecolors=shades,
                                edgecolors="none",
                                linewidths=0, zsort="average")
        ax.add_collection3d(poly)
    ax.set(xlim=(-91,91), ylim=(-94,94), zlim=(-55,255))
    ax.set_box_aspect((182,188,310), zoom=.9)
    ax.view_init(elev=-22 if "dessous" in name else 27,azim=angle)
    ax.set_axis_off()
    fig.suptitle("KIMIA Voice V7 — A27 — base A26 +2 mm", fontsize=21, fontweight="bold",y=.965,color="#233345")
    fig.text(.5,.925,"VUE ÉCLATÉE • géométrie des STL GitHub",ha="center",fontsize=13,color="#56677a")
    fig.text(.5,.072,"1   COQUE EXTÉRIEURE       •       2   CAISSON ACOUSTIQUE       •       3   SOCLE",ha="center", fontsize=10.4,color="#253b52")
    fig.text(.5,.043,"Éclatement de présentation uniquement — pas une instruction d'assemblage ni un STL à imprimer.",ha="center",fontsize=9,color="#7b8691")
    fig.subplots_adjust(left=.01,right=.99,top=.9,bottom=.1)
    fig.savefig(OUT/name,dpi=130,facecolor=fig.get_facecolor(),bbox_inches="tight")
    plt.close(fig)
    print("IMAGE",name, flush=True)

def main():
    parts = get_parts()
    scene=trimesh.util.concatenate([m for _,m,_ in parts])
    scene.export(str(OUT/"00_A27_VUE_ECLATEE_3_PIECES.stl"), file_type="stl")
    view(parts,-65,"A27_vue_eclatee_avant.png")
    view(parts,115,"A27_vue_eclatee_arriere.png")
    view(parts,-65,"A27_vue_eclatee_dessous.png")
    (OUT/"README.md").write_text(
        "# KIMIA A27 — 3 pièces séparées, vue éclatée\n\n"
        "Génération depuis les STL A26, avec supports ESP et BME complémentaires.\n\n"
        "- `00_A27_VUE_ECLATEE_3_PIECES.stl` : aperçu 3D interactif GitHub, **non destiné à l'impression**.\n"
        "- `A27_vue_eclatee_avant.png` : rendu avant en perspective.\n"
        "- `A27_vue_eclatee_arriere.png` : rendu arrière en perspective.\n\n"
        "Les trois pièces d'origine restent intactes, seule leur position verticale "
        "dans la vue est modifiée : coque +120 mm, caisson inchangé, socle -35 mm.\n"
        "L'apparence est une visualisation de triangles STL, pas un rendu photoréaliste.\n"
        "La validation mécanique demeure celle du journal.\n",encoding="utf-8"
    )
    print("FIN Vue éclatée A27 prête, originales intactes",flush=True)

if __name__=="__main__":
    main()
