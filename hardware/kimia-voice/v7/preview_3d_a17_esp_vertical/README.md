# KIMIA V7 A17 — ESP32 réellement vertical, croquis de Guillaume

**Architecture étudiée :** ESP32-S3 nu **28 mm (X) × 13 mm (Y) × 64 mm (Z)**, vertical à l'arrière du caisson, **à l'extérieur de la chambre d'air**. Une petite adaptation locale de la paroi arrière laisse passer la carte. Le toit est étendu en haut, avec un palier abaissé dans la projection supposée du connecteur XVF (pas de trou traversant créé pour ce connecteur). **Coque extérieure V7 A3 inchangée.**

## Ce que montre réellement le contrôle CAO

- ESP32 centré à **(X0, Y53, Z65)** : aucune intersection du **gabarit PCB seul** avec la coque, le caisson proposé, le HP, les PR, l'écran ni la carte XVF.
- Volume acoustique **nominal calculé : 401,31 ml** au lieu de **376,14 ml** sur la référence A1/A3, soit **+25,17 ml environ**, **sans aucune garantie d'étanchéité ou de volume final réel**.
- **PROBLÈME BLOQUANT :** la paroi de protection/d'étanchéité aménagée derrière le HP **entre de 1 048,342 mm³ (~1,05 cm³) dans son gabarit conservateur**. La carte ne heurte pas le HP, mais sa **paroi** oui. Ne pas imprimer.
- Le modèle initial possède déjà des chevauchements de **166,504 mm³ par PR** et **990 mm³ pour le gabarit supposé de la fiche XVF**. Ces interfaces ne sont pas validées et **n'ont pas été ajoutées par la variante**.
- Contrôle de cohérence air/matière A17 : **0 mm³ d'air compté à l'intérieur de la matière**, contrairement à l'essai A16.

## Étude complémentaire d'encombrement (projection XY, non CAO complète)

Avec la silhouette extérieure A3 et son retrait de paroi de 4 mm, le HP conservateur arrière de rayon 31 mm, une carte de 28 mm de large, 2 mm de jeu et une paroi arrière de 3,5 mm, **aucune des positions et rotations balayées** n'évitait le HP tout en restant dans l'enveloppe (angle -80° à +80° échantillonné). La carte de **13 mm d'épaisseur mesurés** est donc la contrainte. Un gabarit hypothétique de **9 mm d'épaisseur** laisse quelques possibilités dans un balayage plus fin, mais supposer 9 mm serait **contraire à la mesure physique** tant qu'on n'a pas choisi une connectique différente ; ne pas retenir comme pièce actuelle.

## Statut et points à résoudre

**ETUDE MÉCANIQUE, NON IMPRIMABLE / NON VALIDÉE POUR PRODUCTION.**

Il faut reprendre la jonction paroi arrière/HP avec une enveloppe axiale réelle du CE70PR (diamètre de panier 69 mm, aimant 59 mm, profondeur 42,5 mm relevés) et un jeu acoustiquement étanche, confirmer l'emplacement réel et le passage de la nappe XVF, prévoir le support mécanique du PCB, sa connectique, le passage des câbles, les fixations et l'ordre de montage. **Ne pas confondre un STL généré avec un design validé.**

Le fichier `AUDIT_A17.json` fournit toutes les collisions, leurs volumes et les six candidats vérifiés.
