# KIMIA V7 — A24 audit global de l'A22 +2 mm

**Résultat : NON VALIDÉ pour impression ni assemblage complet.**
Audit des vrais modèles CAO A22 avec gabarits disponibles et relevés physiques,
pas révision des trois pièces. La CI qui calcule sans erreur n'est pas
une démonstration que tous les composants peuvent se monter.

## Interfaces mesurées entre proxies (mm, mm³)

- Jeu HP/caisson : **0.150 mm**, objectif d'étude ≥0,50 mm : **ÉCHEC**.
- Jeu ESP nu/coque : **0.850 mm**, objectif ≥0,80 mm : **PASSE pour carte nue seulement**.
- Jeu ESP nu/caisson : **0.650 mm**, câblage/support exclus.
- Interférence HP/socle : **1121.391 mm³** de gabarit (bride / panier axial à départager).
- Interférence PR gauche/droit avec caisson : **166.504 / 166.504 mm³** (brides : fonctionnel/non fonctionnel indéterminé).
- Découpe HP Ø63.8 ; section panier maximale mesurée Ø69, **position axiale inconnue**.
- 4 trous HP générés sur PCD 79, relevé 55×55 = PCD 77.782 ; décalage 0.609 mm par trou.

## État complet de chaque élément

| Élément | Statut | Note bloquante |
|---|---|---|
| Coque A22 +2 mm | **GEOMETRIE_PASSE** | Volume général OK, tenue locale et fixations non homologuées. |
| Caisson acoustique / parois | **INSUFFISANT_A_VALIDER** | 3,2 mm local / 3,5 mm ailleurs (nominal) ; 0,15 mm du HP ; pas de cartographie min 3D. |
| Dayton CE70PR-4 + grille inferieure | **ECHEC_A_CORRIGER** | Perçages PCD79 ≠ relevé 55×55 ; jeu et section axiale à revoir. |
| ND65-PR gauche ET droit | **ECHEC_A_CORRIGER** | 166,504 mm³ de chevauchement de bride par passif ; 0/8 vis PR. |
| ESP32-S3 nu vertical | **GABARIT_SEUL_PASSE** | Gabarit passe ; 0,85 mm coque ; câbles, supports et démontage absents. |
| XVF3800 PCB et sortie nappe | **A_VERIFIER_ORIENTATION** | Disque mesuré 100,5 ; prise 33×8×20 ; implantation et fixations non validées. |
| Ecran rond Waveshare 1.85 | **GABARIT_SEUL_PASSE** | Ø55 et profondeur 8,2 ; trois M2 de CAO pas à la bonne implantation. |
| BME280 ventilé | **NON_IMPLANTE** | Seulement balayage de gabarits ; pas de support/ventilation extérieure. |
| Fixations coque/socle + rainure | **ECHEC_A_CORRIGER** | 4/6 vis ; rainure manquante. |
| Fixations caisson + etancheite | **ECHEC_A_CORRIGER** | 0/4 vis ; joint et traversée de fil non étanches. |
| Alimentation arriere (choix reporte) | **NON_MODELISE_REPORT** | Volume conflictuel hypothétique, connecteur à choisir plus tard. |
| Assemblage / insertion / FDM | **NON_VERIFIE** | Assemblage avec vis et fils non simulé ; contrôle d'épaisseur mini non effectué. |

## Hypothèses géométriques de prise XVF3800

| Hypothèse orientation | Caisson mm³ | ESP mm³ |
|---|---:|---:|
| centre_AV_test_A22 | 0.000 | 0.000 |
| lateral_X_moins_8x33 | 990.000 | 0.000 |
| lateral_X_plus_8x33 | 990.000 | 0.000 |
| lateral_X_moins_33x8 | 772.000 | 0.000 |
| lateral_X_plus_33x8 | 772.000 | 0.000 |

**Important :** ces cinq positions de la prise XVF sont des scénarios,
pas cinq prises distinctes ni la position réelle prouvée. Elle descend 20 mm,
le signe de rotation des trois trous reste inconnu.

## Parois

- A22 : **3,2 mm localement près HP**, **3,5 mm sur profil standard**,
  **3,0 mm radial nominal sur poches PR**, **4 mm plafond central**.
- Cette suite de paramètres de CAO **ne prouve pas** que toutes les
  zones après unions/découpes soient ≥3 mm, notamment cônes/coins des
  logements PR, alvéoles, passages de vis et épaulements.
- Les conduits micro, oreilles et joints encore absents peuvent affaiblir
  des parois. Ne pas déclarer une épaisseur suffisante avant contrôle 3D
  de distance aux surfaces et prototypes/coupons FDM.

## Vérification BME de place théorique

- 24 positions échantillonnées ; **0** boîtes sans intersection.
- Aucune n'est réputée ventilée vers l'extérieur ou apte à porter une vis
  sur la seule foi de cette absence d'intersection.

## Verdict

**REFUS DE LIBÉRER L'IMPRESSION :** fixations, zones de contact, câblage,
parois localement affaiblies et tolérances de montage sont en attente.
Conserver A22 en étude et ne pas modifier la coque/socle/caisson.
Priorité : HP/PR + joints/vis, puis empreinte XVF, électronique
connectée et assemblage dans un A25 distinct.

Alimentation arrière : **choix différé**, réserve de volume maintenue.
