# KIMIA V7 Audio Premium A1 — prototype CAO
**Ne pas imprimer pour montage définitif tant que les collisions, les cotes réelles et la recette physique ne sont pas validées.**
## Architecture approuvée
- V6 monobloc main conservée, aucun changement firmware.
- Silhouette galet homothétique XY +6 %; hauteur corps +4 mm, pieds 10 mm. Encombrement théorique 132,135 × 133,857 × 117 mm.
- CE70PR-4 actif vers la table, centre (0,13), bride nominale 70 × 70, ouverture expérimentale 63,8 mm, PCD79 à confirmer.
- Deux ND65-PR opposés, faces x=±49,291 mm, y=-20 mm, z=64 mm. Découpe Ø52. Enveloppe arrière avec course limitée à 48 mm; réserve frontale ±5 mm sous grilles.
- Chambre à deux épaules hautes et plateau central ESP orienté dans Y; 3 pieds (2 avant, 1 arrière); nouvelles fixations basses arrière symétriques.
- Ouïes acoustiques latérales intégrées à la coque monobloc; pas de pièce rapportée pour les grilles dans cette étude.
- BME déplacé: emplacement et support à définir avec dimensions réelles et isolation thermique; non modélisé dans A1.
- Dessus actuel XVF préservé; suppression du plexiglas reste une étape séparée avec mesure de la position des micros.
## Génération / audit
`python hardware/kimia-voice/v7/generer_kimia_v7_audio_a1.py` (CadQuery + Shapely).
Exports STEP/STL d'étude dans audio_a1, assemblage incluant enveloppes des composants, vue éclatée, AUDIT_A1.json. Le workflow V7 génère les exports et échoue explicitement s'il détecte une collision. Aucune fusion automatique.
Le profil 2D donne ~600 ml bruts avant transducteurs (calcul géométrique préliminaire); le générateur estime le volume net en retirant des enveloppes conservatrices. Ne pas accorder définitivement les masses à 95 Hz avant volume réel et mesure d'impédance.
## Points ouverts
- Mesurer la profondeur ND65-PR avec masse, écrou et excursion: contradiction 25 mm plan/48 mm catalogue; vérifier la réserve de 48 mm.
- Vérifier entraxes, dégagement de suspension, planéité et joints; ne pas percer sur la seule base des hypothèses.
- Dimensionner le berceau réel ESP32, connectique, BME, fixation des passifs et accès de vissage. Le modèle A1 représente le volume ESP par une boîte, pas un berceau final.
- Vérifier rigidité des grilles, stabilité des 3 pieds, montage par dessous, étanchéité et absence de vibrations parasites.
- Commencer à 5 W XVF avec filtrage protecteur. Mesurer accord, SPL, distorsion, réponse et AEC avant ajout d'amplification.

## Références à commander
Voir [liste d'achat audio V7](LISTE_ACHATS_AUDIO_V7.md) : 1 × CE70PR-4 et 2 × ND65-PR. Budget indicatif 35,91 € hors port.
