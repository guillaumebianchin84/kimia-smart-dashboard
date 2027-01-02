# KIMIA V7 — contrôle de passage / fixations A3, R1

**Base contrôlée : A3 d’origine.** A1/A2/A3 non modifiés. Ce contrôle
**n’homologue aucune pièce pour impression**. Il sépare les gabarits
CAO des vrais relevés physiques et des supports encore inexistants.

## Bilan chiffré (mm sauf volume)

- Volume net ancien gabarit : 376.14 ml (brut 620.58 ml) — PAS volume final.
- HP : entraxes mesurés **55 × 55**, trous Ø4 ; A3 modèle **PCD 79.0** ; erreur **0.609 mm par trou**.
- HP : ouverture socle A3 **Ø63.8**, panier physique max **Ø69** : correspondance de section axiale à revoir.
- PR : 4 trous Ø4 par PR, entraxes Y/Z **46 × 46** ; aucun perçage de fixation prévu dans A3.
- XVF : triangle des trous **62 / 62 / 42**, Ø2, **coordonnées XY non relevées** ; anciennes empreintes de clips ≠ trois vis.
- LCD : support 3 M2 existe mais **29,7 / 38.80** contre mesures **29,5 / 38,5** ; appuis verre et nappes à revoir.
- ESP : carte mesurée **64 × 28 × 13**, ancien support de la CAO non adapté à la vraie carte.
- BME280 : carte **13,5 × 10,5**, connecteur inclus **19** ; support A3 final absent.
- Coque/socle : 4 vis présentes, **6 demandées** ; caisson/socle : 0 fixation indépendante, **4 demandées**.
- Passage câble du caisson **Ø4** encore non étanchéifié en CAO.

## Interfaces et recouvrements des gabarits originaux
- coque_caisson : 0.000 mm³
- coque_socle : 0.000 mm³
- coque_support_ecran : 0.000 mm³
- support_ecran_caisson : 0.000 mm³
- ecran_proxy_caisson : 0.000 mm³
- HP_caisson : 0.000 mm³
- HP_socle : 1121.391 mm³ (contact prévu ou conflit à expertiser)
- HP_grille : 0.000 mm³
- PR_gauche_caisson : 166.504 mm³ (contact prévu ou conflit à expertiser)
- PR_droit_caisson : 166.504 mm³ (contact prévu ou conflit à expertiser)
- PR_gauche_coque : 0.000 mm³
- PR_droit_coque : 0.000 mm³
- XVF_PCB_coque : 0.000 mm³
- XVF_PCB_caisson : 0.000 mm³
- grille_socle : 0.000 mm³

## Test du connecteur XVF — orientation inconnue
La photographie est vue de dessous : les variantes sont des 
hypothèses de position, **pas** une validation du montage.
- centre X-18, taille XY 8x33 (signe et rotation a confirmer) : caisson **990.00 mm³**
- centre X-18, taille XY 33x8 (signe et rotation a confirmer) : caisson **772.00 mm³**
- centre X+18, taille XY 8x33 (signe et rotation a confirmer) : caisson **990.00 mm³**
- centre X+18, taille XY 33x8 (signe et rotation a confirmer) : caisson **772.00 mm³**

## Carte ESP verticale 64 mm : test dans A3 NON MODIFIÉ
Le test ne modifie pas le caisson et ignore fixations, nappes,
connecteurs et insertion.
- Centre [-20.0, 45.0, 65.0] : interférences {'coque': 640.311, 'caisson': 7584.343, 'HP': 374.503}
- Centre [-20.0, 50.0, 65.0] : interférences {'coque': 2453.606, 'caisson': 6946.827}
- Centre [-20.0, 53.0, 65.0] : interférences {'coque': 3901.487, 'caisson': 4656.453}
- Centre [0.0, 45.0, 65.0] : interférences {'caisson': 3759.844, 'HP': 1358.707}
- Centre [0.0, 50.0, 65.0] : interférences {'caisson': 5266.117, 'HP': 40.731}
- Centre [0.0, 53.0, 65.0] : interférences {'caisson': 7426.685}
- Centre [20.0, 45.0, 65.0] : interférences {'coque': 640.311, 'caisson': 7584.339, 'HP': 374.503}
- Centre [20.0, 50.0, 65.0] : interférences {'coque': 2453.606, 'caisson': 6946.826}
- Centre [20.0, 53.0, 65.0] : interférences {'coque': 3901.487, 'caisson': 4656.455}

## Éléments bloquants avant tout nouveau caisson

1. Positionner le XVF à partir de ses **3 trous réels** en fixant l’orientation du PCB et de la nappe ; intégrer les composants mesurés.
2. Corriger l’implantation HP Ø55×55 mesurée et vérifier la section axiale réelle du panier Ø69 à travers l’ouverture.
3. Ajouter **8 points de fixation PR** et leurs appuis/joints, vérifier accès vis et masse arrière réelle.
4. Reprendre le support Waveshare 3×M2 à partir des cotes physiques et du verre.
5. Refaire ESP/BME et prise arrière avec enveloppes **branchées**.
6. Finaliser les **6 vis** coque/socle, les **4 vis caisson/socle**, rainure et le passage étanche du câble.
7. Simuler insertion/démontage complet après correction, puis seulement optimiser la forme et volume du caisson.

**Ne pas déplacer le HP ni créer de découpe pour XVF sur la seule base de ce rapport.**
