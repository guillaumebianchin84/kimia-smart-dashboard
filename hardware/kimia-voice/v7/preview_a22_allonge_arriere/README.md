# KIMIA V7 — A22 : carrosserie allongée uniquement à l’arrière

**ÉTUDE DE FAISABILITÉ GÉOMÉTRIQUE — NE PAS IMPRIMER COMME PIÈCE DÉFINITIVE.**

La référence A3 n'a pas été modifiée : l'étude A22 allonge progressivement les flancs et le fond de **+1 ou +2 mm** vers l'arrière. La **largeur extérieure 132,135 mm**, la **hauteur totale de 117 mm avec pieds**, la façade et l'écran, ainsi que l'orientation et l'emplacement HP / PR restent identiques. Le socle suit le nouveau contour. Le toit central du caisson reste **fermé à Z = 80 mm**, sans trou pour le connecteur XVF.

## Comparatif des paramètres testés

| Extension | Centre ESP (X, Y, Z), mm | Paroi locale | Jeu ESP/coque | Jeu caisson/HP | Volume d'air net estimé | Sélection |
|---|---|---:|---:|---:|---:|---|
| +1 mm | (0; 54,5; 65) | 3,2 mm | 0,113 mm | 0,15 mm | 378,73 ml | Non (jeu coque trop faible) |
| **+2 mm** | **(0; 54,5; 65)** | **3,2 mm** | **0,850 mm** | **0,15 mm** | **381,75 ml** | **Meilleure présélection géométrique** |
| +2 mm | (0; 54,78; 65) | 3,5 mm | 0,809 mm | 0,13 mm | 382,05 ml | Non (jeu HP trop faible) |
| +2 mm | (0; 54,80; 65) | 3,5 mm | 0,790 mm | 0,15 mm | 382,08 ml | Non (jeu ESP/coque sous seuil 0,8 mm) |

Les seuils d'étude sont **0,8 mm minimum sur carte nue/coque** et **0,15 mm sur HP/caisson** ; ces critères de faisabilité ne suffisent **pas** à valider un montage réel ou tolérances FDM.

Pour la variante présélectionnée, **0 intersection** dans les gabarits de l'ESP nu, de la coque, du caisson, du HP et du disque XVF. Le caisson est un unique solide CAD valide. Des intersections de gabarit d'environ **166,504 mm³ par PR** sont présentes depuis l'A3 d'origine, non corrigées.

## Taille et volume

- A3 : 132,135 × 133,857 × 117 mm, pieds compris.
- A22 avec extension +2 mm : **132,135 × 135,857 × 117 mm**.
- A3 : **376,14 ml** nets théoriques.
- A22 retenue pour étude : **381,75 ml** nets théoriques (gain **+5,61 ml**).
- La hausse de volume vient du dégagement des vis arrière en partie haute et de l'ajustement à la nouvelle enveloppe ; il reste à optimiser le volume au-dessus et à l'avant de l'écran.

## Blocage technique AVANT impression : prise arrière

Le volume de la **future prise d'alimentation arrière**, actuellement schématisé par une ouverture de 20 × 22 × 10 mm en (X0,Y65,Z39), **recouvre le gabarit de l'ESP sur 1400 mm³** à la variante retenue. L'ouverture est vide dans le modèle CAO ; **ce n'est donc pas une collision démontrée avec le vrai connecteur**, qui n'est pas encore modélisé. Il faut établir le montage de la prise, ses fils et son rayon de courbure, voire décaler son emplacement, avant de rendre l'ESP démontable.

D'autres éléments manquent : fixation ESP et câbles, trois vis / quatre micros XVF, vraie orientation du connecteur XVF, platine et perçages HP, huit fixations PR, supports écran/BME et joints, six vis coque et quatre vis caisson, insertion et étanchéité. **Jeu de 0,15 mm entre gabarits HP et caisson insuffisant pour être considéré automatiquement imprimable.**

## Prévisualisations

- `00_A22_ASSEMBLAGE.stl` — assemblage des gabarits de référence.
- `01_A22_COQUE_A3_ALLONGEE.stl` / `.step` — coque A3 allongée 2 mm derrière.
- `02_A22_CAISSON_ESP_VERTICAL.stl` / `.step` — caisson et paroi 3,2 mm locale.
- `03_A22_SOCLE_ALLONGE.stl` / `.step` — socle assorti à la nouvelle coque.
- `04_A22_ESP32_VERTICAL.stl` — carte nue 64 mm debout.
- `AUDIT_A22.json` — comparaison numérique de toutes les variantes.
