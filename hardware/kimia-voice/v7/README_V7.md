# KIMIA Voice V7 — étude mécanique acoustique monobloc
Branche de travail indépendante, V6 historique intacte sur main. Ne pas imprimer la coque finale avant mesures du XVF et validation CAO.
## Choix V7
- Conserver la silhouette galet, le monobloc continu, le montage par-dessous, l'écran rond en façade et le XVF Ø100.
- Empreinte extérieure agrandie de 12 % : environ 139,7 × 141,4 mm ; hauteur 118 mm avec pieds 15 mm (corps identique en hauteur).
- Caisson fermé indépendant Ø104 × 72 mm ; paroi 3,5 mm, toit 4 mm ; intérieur Ø97 × 68 mm, volume brut 502,5 ml environ (+43 % par rapport à V6).
- Socle : gabarit HP V6 Ø61 / PCD74 conservé pour comparaison acoustique à HP identique. Un HP de 80 mm est une option à mesurer (bride, perçages, profondeur, impédance et puissance), pas une cote validée.
- Fixations basses déplacées en dehors du caisson, BME280 déplacé vers le flanc. Support ESP hérité, à adapter aux connecteurs réels.
- Plus de plexiglas : dessus imprimé monobloc, anneau translucide aminci à 0,8 mm, centre renforcé 1,8 mm. Rayon anneau 33–49 mm provisoire. Vidéo prototype : LED bleues visibles à travers le plastique.
- Prévoir quatre ports acoustiques alignés sur les vrais microphones, vérifier dégagement sous toit et trois fixations physiques XVF avant impression. Aucune coordonnée micro supposée.
- Coupon de quatre épaisseurs 0,6/0,8/1,0/1,2 mm pour choisir selon filament, visibilité et résistance.
## Fichiers
`generer_kimia_v7.py` produit les STL et STEP d'étude, dont la vue éclatée, puis exécute les contrôles de collision et d'insertion. Les exports sont marqués PREVIEW, ils ne valent pas validation.
```
pip install "cadquery>=2.4,<3" "shapely>=2,<3"
python hardware/kimia-voice/v7/generer_kimia_v7.py
```
Pour ajouter les quatre trous micros mesurés : `--mic-holes mesures_micros.json`, fichier JSON contenant 4 triples [x,y,diamètre] en mm dans le repère CAO. Le centre du XVF est (0,-5,8). Vérifier acoustique, étanchéité, insertion et refroidissement avant série.
