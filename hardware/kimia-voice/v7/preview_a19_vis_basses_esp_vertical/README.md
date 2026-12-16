# KIMIA V7 — A19 : intégration ESP32 vertical derrière le caisson

**STATUT : ÉTUDE DE FAISABILITÉ GÉOMÉTRIQUE. NE PAS IMPRIMER EN PIÈCE DÉFINITIVE.**

L'extérieur de l'A3, le HP et les deux radiateurs passifs **ne bougent pas**. Les deux passages de vis arrière (X±18, Y54) ne sont réservés qu'en bas (jusqu'à **Z=19,5 mm**) ; au-dessus on redonne au caisson les volumes retirés inutilement. ESP32 réel nu **28 (X) × 13 (Y) × 64 (Z)**, debout, **en dehors de l'air acoustique**.

## Ce qui a réussi numériquement

Trois centres de carte testés, tous **sans aucune intersection des gabarits** :
- **X0, Y53, Z65 mm :** carte, coque, HP, PR, écran, disque XVF, caisson : 0 mm³ d'intersection ; volume net de référence de la variante **374,51 ml**.
- **X0, Y53,25, Z65 mm :** idem, **374,89 ml**.
- **X0, Y53,5, Z65 mm :** idem, **375,28 ml**.

Les volumes comptés ne recoupent pas les parois. Le caisson A19 est **un seul solide CAD valide**. Les PR ont toujours leurs chevauchements de brides/gabarits hérités de l'A3 (166,5 mm³ chacun), **pas validés physiquement**.

Pour que la paroi ne chevauche pas le gabarit HP sans déplacer celui-ci, l'étude A19 conserve **3,5 mm sur le caisson**, mais descend **très localement à 2,1 mm**, de Z≈32,65 à Z=44,6 mm au droit de la carte. Cette paroi mince et le raccord d'épaisseur doivent faire l'objet d'un contrôle d'étanchéité, de rigidité et d'impression.

Une orientation **possible mais non encore recalée par les trois trous du XVF** place le connecteur de nappe 33×8×20 mm à **X0, Y≈17,2 mm**. Dans cette seule hypothèse, il est au-dessus du toit central à Z=80 mm et donne **0 mm³ d'intersection**. **Aucune encoche traversante pour le connecteur XVF.**

## Réserve importante sur les JEUX, même si les collisions sont nulles

Le jeu entre la carte de 13 mm d'épaisseur et la coque A3, évalué indépendamment sur le STEP A3, est approximativement :
- Y=53 : **0,60 mm** (côté HP/paroi localement extrêmement serré).
- Y=53,25 : **0,36 mm**.
- Y=53,5 : **0,12 mm**.

**Ces jeux sont insuffisants pour valider un montage FDM et son démontage.** L'essai retenu automatiquement par le logiciel (Y53,5, parce que volume maximal) n'est **PAS** la meilleure solution mécanique définitive. Une correction supplémentaire des marges est indispensable. Un faible décalage du HP vers l'avant pourrait les améliorer, mais doit être étudié avec l'enveloppe des deux PR et la base/grille ; ne pas déplacer le HP sans contrôle.

## Volume

Ancien A3/A1 : **376,14 ml** nets théoriques. A19 : **374,51 à 375,28 ml** selon la position ESP, soit une très légère perte de 0,86 à 1,63 ml. C'est l'optimisation des **passages de vis** qui compense presque totalement le retrait ESP ; les futurs gains de volume à l'avant et au-dessus de l'écran restent à étudier en gardant les contraintes de montage.

## Autres blocages avant impression

Le **vrai corps de prise d'alimentation arrière** (ouverture existante en Y65, Z39) et ses fiches branchées ne sont pas définis et peuvent gêner la carte ESP centrale. Aucun support ESP ni visserie définitifs n'est intégré. L'emplacement exact des 3 trous XVF, ses microphones et la vraie nappe connectée restent à recaler. Les trous HP, huit vis PR, trois M2 écran, quatre vis du caisson, six vis coque et la traversée de câble étanche doivent être corrigés/terminés. Vérifier aussi les mouvements des membranes, l'ordre de montage et les vis d'accès.

**Documents :** `AUDIT_A19.json`, `00_A19_ASSEMBLAGE.stl`, `01_A19_CAISSON.stl`, `01_A19_CAISSON.step`, `02_A19_ESP_VRAI_64Z.stl`, `03_A3_COQUE_REF.stl`.
