# KIMIA Voice — journal d'avancement mécanique (V7 / A22+)

**DOCUMENT DE RÉFÉRENCE À OUVRIR EN PREMIER.** Écrit sur la branche `feature/kimia-voice-v7-acoustique` (PR #40). Ce fichier doit être **complété à chaque itération**, y compris lorsque le test échoue, avant de déclarer l'étape terminée. Ne jamais effacer les essais précédents.

**STATUT GLOBAL : ÉTUDE CAO EN COURS — AUCUNE IMPRESSION DÉFINITIVE AUTORISÉE.**

## Référence active (13 décembre 2026)

- **A22 allongement arrière +2 mm, présélection CAO** ; A3 original sauvegardé et inchangé, V6/firmware inchangés.
- Dimensions extérieures : **132,135 × 135,857 × 117 mm** (avec pieds). Façade, écran, hauteur, largeur et positions HP/PR inchangés.
- ESP32 nu, vertical, gabarit 28(X) × 13(Y) × 64(Z) mm, centre **X0/Y54,5/Z65 mm**. **Ne pas confondre carte nue avec carte connectée et câblée.**
- Caisson : paroi **3,2 mm très localement**, ailleurs **3,5 mm** ; toit central fermé à **Z80**, aucune encoche inventée sous le XVF.
- Jeux CAO : **ESP32 / coque 0,85 mm** ; **HP / caisson 0,15 mm : insuffisant pour valider l'impression**.
- Volume acoustique théorique net **381,75 ml**, contre 376,14 ml pour A3 (+5,61 ml). Estimation avec enveloppes simplifiées, pas volume physique garanti.
- **Prise d'alimentation : décision différée à la demande de Guillaume.** Conserver le signalement de conflit d'enveloppe (1400 mm³) sans inventer ni figer un connecteur.

## Historique des essais — ne pas supprimer

| Étape | Intervention | Résultat et décision |
| --- | --- | --- |
| A3 | Silhouette et architecture audio : CE70PR, 2 × ND65-PR, écran, coque et caisson. | **Référence esthétique seulement**, assemblage physique non validé. 4 vis coque modélisées au lieu de 6 ; 0 des 4 fixations indépendantes du caisson. |
| A18 | Vis arrière réservées seulement en bas, ESP32 vertical 64 mm ; caisson sans entaille XVF. | Étude intermédiaire, ne pas promouvoir en version finale. |
| A19 | Réduction ponctuelle de paroi à 2,1 mm pour passer ESP/HP. | Gabarits sans nouvelles collisions, mais jeux ESP/coque trop faibles (environ 0,12–0,60 mm) et paroi trop mince. **Non retenu.** |
| A20 | Avancer le HP de 0,5 mm en tenant compte des entraxes mesurés 55 × 55 mm. | Essai exploratoire, sans amélioration globale démontrée ni montage final étanche validé. **Non retenu.** |
| A21 | Incliner le HP (avant relevé de 1 à 3°) et avancer jusqu'à 2 mm. | **Aucune variante sans nouvelles interférences** dans les contrôles retenus ; base plane non compatible avec fixation inclinée sans refaire le siège. **Non retenu.** |
| A22 +1 mm | Étendre uniquement les flancs arrière d'1 mm. | Jeu ESP/coque 0,113 mm. **Rejeté : trop faible.** |
| **A22 +2 mm** | Étendre uniquement l'arrière de 2 mm ; ESP vertical Y54,5 ; paroi localement 3,2 mm. | **Meilleure présélection** : jeu ESP/coque 0,850 mm ; HP/caisson seulement 0,15 mm, volume théorique 381,75 ml. **À améliorer et tester**, pas imprimable. |
| A22 +2 mm, paroi 3,5 mm | Variante sans amincissement, Y54,78–54,80. | Jeu coque 0,809 à 0,790 mm, jeu HP/caisson 0,13 à 0,15 mm. **Non retenu.** |

## Ce qui marche (au sens strict des contrôles CAO)

- La déformation progressive des flancs et du fond arrière de +2 mm préserve les grandes dimensions non modifiées et la façade ; les STL/STEP A22 de **coque**, **socle** et **caisson** ont été exportés.
- La variante +2 mm / paroi 3,2 mm / ESP Y54,5 est **sans nouvelles intersections des gabarits** coque, caisson, ESP nu, HP, écran et XVF ; caisson CAO valide et d'un seul solide.
- On évite l'évidement du caisson sur toute sa hauteur pour les **2 vis arrière**, qui ne nécessitent un dégagement qu'en partie basse.
- **Ce ne sont pas des preuves d'imprimabilité, d'assemblabilité ni d'étanchéité.**

## Ce qui ne marche pas / blocages encore ouverts

1. **Jeu HP–caisson seulement 0,15 mm** : rechercher une retouche locale côté HP avec paroi continue étanche et marge FDM réelle, **sans déplacer le HP ni la façade au départ**.
2. **Radiateurs passifs** : chevauchements de gabarits de bride préexistants, environ 166,504 mm³ par PR ; reprendre appuis/joints, masses, débattement et 4 fixations par PR.
3. **HP CE70PR** : entraxes réels 55 × 55 mm / trous Ø4 ; l'ancien gabarit de perçage PCD79 du socle est incorrect (cible théorique PCD77,782) ; ouverture et profil axial du panier à contrôler.
4. **ESP32** : support définitif, dégagement des connecteurs/fils, chemin de démontage ; les 0,85 mm concernent la carte nue seulement.
5. **XVF3800** : orientation/coordonnées des 3 trous Ø2, des microphones et du connecteur à reconstituer avant supports ; ne percer aucune encoche hypothétique.
6. **Écran et BME280** : reprendre supports d'après les mesures réelles et garantir le passage des nappes et l'isolation thermique.
7. **Assemblage** : obtenir 6 vis coque/socle, 4 fixations caisson/socle, rainure de centrage, accès tournevis, joints et traversée de câble acoustiquement étanche.
8. **Alimentation arrière** : étude reportée. L'enveloppe d'ouverture théorique recouvre l'ESP ; prise réelle inconnue, ne pas interpréter comme collision physique prouvée.
9. **Étanchéité, insertion et marges FDM** : pas encore validées en assemblage réel.

## Règles des prochains essais

- Partir de la variante **A22 +2 mm**, préserver A3 et V6. Chaque variante nouvelle est dans un fichier / dossier distinct (`A23`, `A24`...) ; ne jamais écraser une référence sans preuve.
- **Écrire ici à chaque fois** : date, nom de la variante, objectif, changement exact, test lancé, résultats chiffrés, statut PASS/ÉCHEC/NON TESTÉ, limite et décision. Ajouter le lien vers le code, l'audit et la CI.
- Distinguer « généré », « audit CAO passé », « géométrie à revoir », « impression testée » et « montage physique validé ».
- Aucune mise en production ou fusion de PR40 avant validation physique explicite.

## Documents et liens

- [PR #40 V7 Audio Premium](https://github.com/guillaumebianchin84/kimia-smart-dashboard/pull/40)
- [A22 — résumé et STL/STEP](preview_a22_allonge_arriere/README.md)
- [Audit détaillé des mesures](FICHE_RELEVE_ET_VALIDATION_MECANIQUE_V7.md)
- [Script source A22](etude_a22_allonger_arriere_esp.py)
- [A21 — audit inclinaison HP](audit_a21_inclinaison_hp_publie/RAPPORT_A21_INCLINAISON_HP.md)

## Entrée en cours

**13 décembre 2026 — Préparation A23 :** reprendre à partir d'A22 +2 mm, chercher à augmenter le jeu réel HP/caisson **sans déplacer la silhouette, la façade ni le HP**, et sans perdre le dégagement de la carte. **Statut : analyse en cours, aucun essai A23 déclaré PASS à ce stade.**

## 13 décembre 2026 — A23 : essai paramétrique créé

- **Objet :** sans modifier les fichiers A22, conserver la coque +2 mm, le HP à sa place, la façade et l'écran ; tester l'épaisseur locale de paroi et un léger décalage latéral de l'ESP32 nu.
- **Script :** [`etude_a23_jeux_hp_caisson.py`](etude_a23_jeux_hp_caisson.py), ajouté sur la branche V7 ; [workflow CAD A23](../../../.github/workflows/kimia-v7-a23-jeux-hp.yml) (lien au workflow depuis la racine du dépôt si nécessaire).
- **Variantes définies :** paroi locale 3,2 / 3,1 / 3,0 / 2,9 / 2,8 mm au centre ; ESP X ±3 et ±6 mm pour paroi 3,2 et 3,0 mm, avec centre Y54,5 / Z65. **Rien ne valide ces variantes avant le retour d'exécution.**
- **Critères exploratoires :** absence de nouvelle collision de gabarits ; ESP/coque ≥0,8 mm ; HP/caisson ≥0,5 mm ; paroi locale ≥3,0 mm. Ces seuils ne suffisent pas à certifier les tolérances FDM.
- **Statut vérifié à cette étape : SCRIPT ET WORKFLOW CRÉÉS ; résultat CAO non encore récupéré.** Aucun STEP A23 déclaré imprimable ; conserver A22 comme seule référence présélectionnée.
- **Prise arrière toujours différée.**

## 13 décembre 2026 — A23 : résultats GitHub Actions CONFIRMÉS

- **CI : SUCCESS** ; GitHub Actions [exécution 49140268709](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49140268709). Les 13 variantes ont été calculées et le STEP de la meilleure variante au sens du classement du script est disponible comme **artefact d'essai**, pas comme pièce imprimable.
- **Résultat global : 0/13 variantes** ne satisfont simultanément nos trois contraintes exploratoires HP/caisson ≥0,50 mm ; ESP nu/coque ≥0,80 mm ; paroi locale ≥3,00 mm.
- **A22 témoin** (ESP X0/Y54,5/Z65 ; paroi 3,2) : jeu HP/caisson **0,15 mm**, jeu ESP/coque **0,85 mm**, volume net théorique **381,75 ml**.
- **Paroi 3,1 mm** (ESP centré) : jeu HP **0,25 mm**, ESP/coque **0,85 mm** ; **échec** du seuil HP.
- **Paroi 3,0 mm** (ESP centré) : jeu HP **0,35 mm**, ESP/coque **0,85 mm** ; **échec** du seuil HP.
- **Paroi 2,9 mm** (ESP centré) : jeu HP **0,45 mm**, ESP/coque **0,85 mm** ; **échec** du seuil HP et épaisseur.
- **Paroi 2,8 mm** (ESP centré) : jeu HP **0,55 mm**, ESP/coque **0,85 mm**, net théorique **381,943 ml** ; gabarits sans nouvelles collisions, **mais échec épaisseur mini 3,0 mm**. Meilleure variante *géométrique* du balayage, **NON RETENUE POUR IMPRESSION**.
- **Décalage ESP à ±3 mm** : jeu ESP/coque **0,294 mm**, **échec** même sans collisions volumétriques.
- **Décalage ESP à ±6 mm** : collision ESP/coque **38,649 mm³**, **échec**.
- **PR** : chacun conserve un chevauchement préexistant **166,504 mm³** de bride/gabarit avec le caisson, inchangé ; les interfaces physiques restent non validées.
- **Décision** : conserver **A22 +2 mm, paroi 3,2 mm** comme référence. Le compromis A23 à 2,8 mm montre la direction mais ne respecte pas le minimum de paroi fixé ; chercher un dégagement local sans amincir davantage ou modifier la silhouette, et contrôler le vrai HP. **Prise arrière reportée**, sans la déclarer validée.
- **Lien source** : [script A23](etude_a23_jeux_hp_caisson.py). Le fichier `AUDIT_A23.json` et le STEP d'essai sont dans l'artefact de la [CI A23](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49140268709). Le journal conserve les échecs pour éviter de répéter les mêmes essais.


## 13 décembre 2026 — Aperçu visuel A22, trois pièces démontées

- **Demande :** montrer la coque, le caisson acoustique et le socle séparés en 3D.
- **Livrables publiés :** [STL éclaté interactif + vues avant/arrière](preview_a22_vue_eclatee/README.md), générés depuis les **trois STL A22 existants** par [le script de rendu](generer_vues_eclatees_a22.py).
- **Transformations de visualisation uniquement :** coque +120 mm en Z, caisson à sa position d'origine, socle -35 mm en Z ; triangles inchangés dans le STL éclaté ; deux vues PNG à surfaces pleines.
- **Contrôle CI : RÉUSSI**, [GitHub Actions — rendu](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49140975391).
- **Validation :** RENDU 3D OK ; **aucune modification mécanique, aucune validation d'impression**. A22 +2 mm reste la référence ; A23 n'a fourni aucune solution respectant tous les seuils.


## 13 décembre 2026 — A24 audit global de TOUS les composants, lancement

- **Demande :** reprendre l'A22 +2 mm et confronter les mesures de tous les éléments, leurs connecteurs, fixations, passages de câbles, collisions et épaisseurs de parois.
- **Script isolé créé :** [audit_a24_integration_complete.py](audit_a24_integration_complete.py), [workflow A24](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/workflows/kimia-v7-a24-integration.yml). Référence A22/A3/V6 **inchangée**.
- **Contrôles prévus :** coque + caisson + socle, CE70PR, 2 × ND65-PR, ESP 64×28×13, XVF Ø100,5 avec hypothèses de fiche 33×8×20, Waveshare Ø55 profondeur 8,2, BME280 13,5×10,5×19, grilles/pieds, nombre de vis, joints, accès et parois nominales. Distinction expresse entre dimension réelle mesurée, modèle simplifié, hypothèse et composant non modélisé.
- **Blocages déjà documentés avant exécution :** HP/caisson 0,15 mm ; PCD du HP incohérent avec 55×55 ; PR 166,5 mm³ de superposition chacun ; 2 vis coque et 4 vis caisson manquantes ; pas de supports finaux ESP, BME, XVF ni joints. **Un programme qui finit sans erreur ne signifiera pas que l'assemblage physique passe.**
- **Résultats de la CI et rapport :** en attente à cette entrée du journal ; compléter à la fin, y compris si échec du script.
- **Prise arrière :** choix toujours différé.


## 13 décembre 2026 — A24 VALIDÉ COMME AUDIT, A25 EN COURS DE GÉNÉRATION

### A24 : résultats contrôlés
- Exécution du calcul A24 **réussie** : [GitHub Actions 49141550560](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49141550560), [rapport](audit_a24_integration_complete/RAPPORT_A24_INTEGRATION.md) et [JSON](audit_a24_integration_complete/AUDIT_INTEGRATION_A24.json).
- **VERDICT A24 : REFUS D'IMPRESSION**, malgré succès d'exécution. Jeux gabarits ESP/coque **0,850 mm**, ESP/caisson **0,650 mm**, HP/caisson **0,150 mm** ; HP/socle proxy **1121,391 mm³** ; PR/caisson **166,504 mm³ par PR** (portée de bride non qualifiée) ; trous HP en écart radial **0,609 mm** par rapport aux entraxes mesurés 55×55 ; 0 BME libre sur 24 boîtes grossièrement échantillonnées.
- XVF : prise branchée 33×8×20 ; hypothèse centrale devant à 0 mm³ d'interférence, quatre autres orientations donnent **772 à 990 mm³** de recouvrement caisson. Aucun scénario ne détermine l'orientation réelle du module.

### A25 : premières fixations CAO (non validées)
- **Fichier générateur :** [generer_a25_fixations_integrales.py](generer_a25_fixations_integrales.py), [CI A25](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/workflows/kimia-v7-a25-fixations.yml).
- Prototypes prévus : 2 vis latérales supplémentaires coque/socle (6 au total) ; 4 ancrages aveugles caisson/socle ; 4 perçages HP corrigés sur 55×55 ; 8 bossages pilotes pour 2 PR avec trous 46×46 ; 3 colonnettes XVF Ø2 M2 sur triangle 62/62/42 avec 12 angles d'orientation ; 3 supports écran M2 sur 29,5/38,5 ; berceau ESP séparé ; platine BME séparée ; rainure en bordure de socle. Le script essaie de générer les géométries et inscrit les conflits.
- **Statut à cette entrée : A25 lancé, résultat non encore contrôlé.** A22 reste référence. Toute pièce A25 qui ne peut être placée sans collision doit être enregistrée ÉCHEC/NON FIXÉ, pas déclarée prête.
- **Point XVF critique :** le PDF mécanique public Seeed 2D (https://files.seeedstudio.com/wiki/respeaker_xvf3800_usb/respeaker_xvf3800_2d_mechanical_drawing.pdf) semble montrer **quatre trous à entraxes 66×66**, contrairement aux **trois trous mesurés 62/62/42** sur le module de Guillaume. Le PDF ne doit pas écraser le relevé physique ; identifier la variante exacte du PCB avant de figer les trous XY, la rotation du connecteur et les 4 ports microphones.
- **Prise d'alimentation arrière : REPORTÉE**, aucune empreinte figée.


## 13 décembre 2026 — RECTIFICATIF critique XVF : plan 2D officiel interprété correctement

**Corrige l'hypothèse antérieure 4 trous/3 trous :** le dessin Seeed montre **4 microphones** aux centres en carré **66×66 mm** (±33,±33), et **3 petits trous de fixation** aux centres, dans le repère vue face avec USB-C en bas : **X=±21,355 / Y=+24,50 mm**, et **X=0 / Y=−34,00 mm**. Les distances centres des 3 trous sont 42,71 et environ 62,27 mm, cohérentes avec les 62/62/42 mesurés. Ne **pas** considérer les quatre grands ronds comme points de visserie.

- Référence fabricant : https://files.seeedstudio.com/wiki/respeaker_xvf3800_usb/respeaker_xvf3800_2d_mechanical_drawing.pdf (vue cotée). La variante exacte de PCB et son sens de montage dans KIMIA doivent être confirmés avant impression finale.
- **A25 mis à jour** : [générateur](generer_a25_fixations_integrales.py) utilise désormais les XY officiels des 3 vis M2 et des 4 micros, ajoute quatre passages acoustiques **Ø2 mm PROVISOIRES** sur la coque d'essai, avec rotation paramétrique. Le diamètre acoustique, les joints micro, leur isolation du HP et le dégagement câblage restent à tester.
- **XVF sortie nappe réelle 33×8×20 mm** : vérifier orientation fonctionnelle avec connecteur et nappe installés, puisque quatre hypothèses en A24 recouvrent le caisson de 772–990 mm³.
- **Statut : correctif de CAO soumis à CI**, résultats à ajouter. Aucun modèle prétendu prêt pour impression finale.


## 13 décembre 2026 — A25 : premiers résultats des fixations et reprise XVF constructeur

- **Essai A25 initial calculé** : [Actions 49142216767](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49142216767) ; **l'exécution CAO a réussi, mais le prototype n'est PAS imprimable**.
- **Coque/socle** : 4 vis existantes + **2 vis latérales X±55/Y−10**, sans recouvrement caisson au gabarit. Avant-trous Ø2,5 dans plastique provisoires ; aucune confirmation de tenue au couple. Rainure d'alignement modélisée en essai, contre-tenon à faire.
- **Caisson/socle** : quatre points d'ancrage proposés (X±41,738/Y29,225 et X±47,079/Y−32,965), sans recouvrement nominal coque, HP, PR ; trous pilotes aveugles, joints et compression à définir.
- **HP CE70PR** : quatre perçages corrigés aux entraxes mesurés **55 ×55 mm**, centres X±27,5 et Y−14,5/40,5 ; trou central Ø63,8 inchangé car Ø69 max du panier réel est à caractériser axialement. Jeu caisson/HP toujours seulement **0,15 mm : non validé**.
- **PR** : huit bossages prototypes sur carrés **46×46 mm**, aux Y−43/+3, Z41/87 de chaque côté ; pas de conflit supplémentaire avec coque dans l'essai. **Perçages aveugles raccourcis à 3,8 mm**, fond de bossage nominal 2 mm. Contrôler absence réelle de percement vers l'air, joints, masses et débattement.
- **XVF** : les 3 colonnettes M2 sont générées et toutes les rotations d'essai ne croisent pas le caisson dans la CAO. **Après examen du PDF officiel**, coordonnées des 3 trous X±21,355/Y+24,50 et X0/Y−34 ; 4 micro-ports aux X/Y±33. Ces coordonnées, avec orientation variable et perçage acoustique Ø2 provisoire, sont intégrées dans le [générateur A25](generer_a25_fixations_integrales.py). Le plan officiel et le relevé matériel sont cohérents ; **orientation USB/nappe finale et joints microphones non contrôlés**.
- **Écran** : support 3 M2 recalé sur mesures 29,5/38,5 ; dégagement axial réel et verre encore à tester.
- **ESP** : berceau vertical séparé *collisionne* avec caisson sur **2 407,664 mm³** ; **rejeté, pas fixé**.
- **BME280** : platine séparée conçue mais pas encore implantée/ventilée ; **NON fixé**.
- **Caisson** : une vérification d'intégrité OCC après plusieurs opérations d'audit avait échoué dans le premier essai malgré des contrôles individuels OK. Une copie géométrique est maintenant préservée avant tests supplémentaires : ne pas considérer la pièce validée avant vérification du STEP réimporté.
- **Publication des STL/STEP** : après un conflit de commits concurrents, le générateur et sa CI publient une variante **dans un dossier distinct** `preview_a25_fixations_XVF_plan_seeed`. Statut de cette nouvelle publication à compléter après le run.


## 13 décembre 2026 — A26 CONSOLIDATION sur A22 +2mm (nouveau générateur)

- **Décision utilisateur :** conserver A22 +2mm à l'arrière, silhouette / façade / grille / positions HP et PR inchangées. Corriger l'intégration et les fixations, ne pas introduire de nouveau connecteur d'alimentation.
- **Script :** [`generer_a26_consolidation.py`](generer_a26_consolidation.py). [CI A26](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/workflows/kimia-v7-a26-consolidation.yml). **Sorties séparées** `preview_a26_consolidation_FIXATIONS` ; A22, A25, V6 et les sources A3 inchangées.
- **Modifications prévues et exécutables :** 6 vis coque/socle (2 latérales X±55/Y−10), 4 pilotages caisson/socle, perçages HP relevés 55×55, 8 bossages PR 46×46 avec avant-trous borgnes, 3 colonnettes XVF suivant plan Seeed et 4 trous micros provisoires, support Waveshare aux entraxes mesurés, rainure périphérique + tenon complémentaire sans agrandissement.
- **Corrections vs A25 :** le mauvais `copy()` OCC, qui donnait un caisson STEP invalide malgré le solide original encore valide, est supprimé ; les **STEP sont réimportés** et contrôlés. Le berceau ESP de grande hauteur qui croisait le caisson sur 2 407,664 mm³ est abandonné : balayage de petits arrêts de carte hors coque/caisson. Recherche de boîtiers BME tournés à proximité du pourtour pour ne pas conclure depuis seulement 24 positions.
- **XVF prioritaire :** tester 12 rotations des trois vis et quatre microphones + deux signes possibles de l'emprise de nappe **33×8×20 mm** décalée de 18 mm du centre ; mesurer toutes les superpositions avec le caisson, la coque et l'ESP. La géométrie du dessin fabricant n'est pas une confirmation du sens de la nappe de la carte reçue.
- **État à la création : calcul A26 en cours.** La réussite de CI est une réussite de calcul, pas un certificat d'impression. Remplir ici les résultats (éventuels échecs) après l'exécution.
- **Bloquants non supprimés par des promesses :** HP/caisson 0,15 mm avant modification physique de son vrai panier, le profil axial Ø69 n'est pas coté ; passage câble et joint caisson/HP/PR, démontage électronique, fixation définitive ESP/BME, pression des joints, tests FDM et microphones.


## 13 décembre 2026 — A26 : résultat CAO et exports CONFIRMÉS

- **Workflow : SUCCESS**, [exécution #49145190120](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49145190120). [Dossier A26 avec STL, STEP et JSON](preview_a26_consolidation_FIXATIONS/README.md).
- **La forme extérieure A22 +2mm est conservée** : coque XY **132,135 ×135,857 mm** ; socle même profil ; hauteur totale incluant les pieds **117 mm**. A22/A25, A3, V6 restent disponibles.
- **Six vis de coque** : 4 anciennes + 2 latérales (X±55,Y−10), pas de collision détectée avec le caisson pour les bossages ajoutés. Vis pilote dans plastique ; tenue au couple encore à tester.
- **Quatre vis de fixation caisson** : coordonnées X±41,738 / Y29,225 et X±47,079 / Y−32,965, sans collision volume proxy coque/HP/PR. Joint continu et profondeur d'engagement réelle à valider.
- **Huit fixations PR** : bossages pilotes sur entraxes 46×46, rapport CAO sans nouvelle collision coque ; contact hérité gabarit bride-caisson **166,504 mm³ par PR** toujours présent et non qualifié, étanchéité/débattement non validés.
- **HP CE70PR** : perçages rectifiés à 55×55 ; jeu HP-caisson **0,15 mm : ÉCHEC** de marge d'étude, profil axial vrai du panier encore manquant. Aucun déplacement de HP.
- **XVF3800** : essais de 12 rotations en tenant compte des **3 trous M2 + 4 centres micro cotés Seeed**, et 33×8×20 mm de fiche avec centre +/-18 mm du disque. **Seules orientations 90° et 270° de ce scénario donnent 0 mm³ de recouvrement prise/caisson/coque/ESP, avec 2,8 mm de distance gabarit prise/caisson** ; 60°/120° et 240°/300° touchent encore à 8,832 mm³, autres orientations 720,639–772 mm³. **90° est candidat de CAO, pas orientation physique validée**. Conduits acoustiques Ø2 provisoires ; joints micro, accessibilité et connecteur USB/jack à valider.
- **Rainure + tenon** : largeur rainure **1,35 mm**, tenon environ 0,89 mm, jeu nominal **0,23 mm par côté**, engagement en Z **1,2 mm**, aucun recouvrement avec socle ni caisson, un seul solide valide en CAO. Essai de tolérance FDM encore requis.
- **Écran** : support 3 M2 aux entraxes mesurés 29,5 / 38,5 ; pièce CAO valide, cote de verre 8,2mm et nappes/portée discontinues non encore réglées physiquement.
- **ESP32** : la carte nue demeure sans intersection dans l'A22, jeux coque **0,85 mm** / caisson **0,65 mm**. Les **12 variantes** de 4 petits arrêts essayées montrent toutes une intersection caisson sur la partie basse (environ 10,8–24 mm³), même si les deux arrêts hauts sont dégagés. **Aucune fixation ESP intégrée validée : ÉCHEC**. Ancien grand berceau A25 retiré car collision 2407,664 mm³.
- **BME280** : essais d'orientations de gabarit connecté dans des zones périphériques ; **32 emplacements 3D effectivement testés, 0 sans collision**. Carte branchée 13,5×10,5×19 mm, support séparé non implanté. **ÉCHEC / emplacement non trouvé**, ventilation non validée.
- **Contrôle STEP : trois fichiers de corps 3D réimportés et déclarés VALIDES, un seul solide chacun** (coque, socle, caisson). **Attention incohérence à analyser** : le même script signale `caisson_OCC_valid=false` pour la variable CAO après les opérations de contrôle, bien que le fichier STEP du caisson réimporté soit un solide valide. Ne pas effacer l'échec ni déclarer l'assemblage testé pour autant : la validité du fichier STEP ne prouve pas l'absence de fuite ni les tolérances.
- **Conclusion : A26 = avancée sur fixations, XVF, rainure, perçages HP et exports STEP ; PAS DE LIBÉRATION POUR IMPRESSION DÉFINITIVE.** Priorités restantes : fixer ESP et BME sans gêner le caisson, contrôler réel profil HP, joints PR/caisson, nappes, démontabilité et essai FDM. **Connecteur alimentation arrière toujours reporté.**


## 13 décembre 2026 — A26 COMPLÉMENTS : ESP32, BME sous socle et joint (résultat vérifié)

- **CI : SUCCESS** — [run #49146213867](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49146213867). [Source des essais](verifier_complements_a26.py) et [rapport JSON](preview_a26_consolidation_FIXATIONS/complements/CONTROLE_COMPLEMENTS_A26.json). A22+2 et les 3 STEP A26 précédents restent disponibles et inchangés.
- **ESP32 : PROTOTYPE CAO PASS** : 2 clips suspendus sous le toit à X±17 mm (guides X±15,3/Y54,5/Z96), sans intersection avec ESP nu, coque préexistante, caisson ou écran. Jointure à la coque vérifiée (**310,878 mm³** de contact de supports avec coque) ; espace gabarit PCB **0,5 mm**, CAO un seul solide valide, [STEP coque avec supports ESP](preview_a26_consolidation_FIXATIONS/complements/05_A26_COQUE_SUPPORT_ESP_SUSPENDU_ESSAI.step) créé et réimporté valide. **ATTENTION** : ne démontre ni verrouillage antichute ni résistance aux vibrations / fixation du câble / branchement et accès USB ; la pièce reste **non homologuée à l'impression finale**.
- **BME280 : alternative sous socle PROTOTYPE CAO PASS** : le BME **avec son connecteur vertical actuel de 19 mm ne tient pas** ; le modèle teste une variante à 4 fils soudés ou connecteur coudé avec **6 mm de hauteur totale hypothétique**. Son boîtier et son support en rails passent **X44 / Y35 / Z−5 mm**, sans collision HP, coque, caisson, support ni socle ; respect de l'encombrement XY de l'A22, pieds toujours à Z−10 ; 70,087 mm³ de liaison support-socle. [STEP socle avec support BME sous la face basse](preview_a26_consolidation_FIXATIONS/complements/07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step) exporté et réimporté valide. **À contrôler** : connexion coudée/réelle, évacuation de l'air depuis le dessous, tenue mécanique, passage des fils et chaleur/table. Ne pas monter la version 19 mm dans ce support.
- **Joint caisson : ECHÉC assumé** : une gorge large de 1,4 mm et profonde de 0,55 mm croise les 4 gabarits de vis sur **6,908 mm³**. **Ne pas utiliser ce modèle de gorge**. L'essai de bande silicone plate large de 0,75 mm intercepte encore les zones de vis sur **0,286 mm³** : **NON RETENUE**. Conserver les portées planes A26 et redéfinir un chemin de joint continu, extérieur aux perçages, avant test d'étanchéité.
- **Statut global :** CAO des deux supports supplémentaires préparée ; **impression définitive toujours interdite** jusqu'aux tests physiques, fiche/câble XVF, vraie tête de HP et joint étanche. La prise d'alimentation arrière reste reportée.


## 13 décembre 2026 — A27 : contre-audit indépendant de l'assemblage A26

- Reprise après interruption de conversation sur les STEP A26 exportés, coque avec clips ESP et socle avec support BME simultanément, plus caisson et support écran. A22+2, A26 et toutes variantes historiques restent intacts. Pas de changement extérieur, HP ni connecteur alimentation.
- Nouveau script [auditer_a27_assemblage.py](auditer_a27_assemblage.py), commit d53fb15739afe0cb227a481ab1c0b1e8aae3d6f3 : matrice des intersections et distances de toutes les pièces et gabarits ; contrôle des ajouts ESP/BME contre l'ensemble ; prise XVF à 90° pour deux signes ; contrôle du fond des 8 pilotes PR sur STEP réel ; sensibilité HP aux diamètres réels et transition axiale inconnue ; recherche de tracé joint plat continu contournant vis et reposant sur les deux portées. Export assemblage non fusionné et éventuel gabarit de joint séparé.
- **Statut : script créé, calcul A27 non encore vérifié.** Les recouvrements intentionnels aux interfaces devront être interprétés et non déclarés automatiquement conformes. Les gabarits connecteurs/HP/BME restent hypothétiques, et aucun test physique ne peut être considéré acquis. L'A26 reste non libérée pour impression définitive.


## A27 — calcul terminé (lecture des résultats requise)

- [CI A27](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49147529923) ; [audit complet](audit_a27_assemblage/AUDIT_A27.json).
- Fonds pilotes PR avec couverture locale complète aux quatre tranches : 8/8 (ne prouve pas une étanchéité complète).
- Joint plat : {'mode': 'bossages_exterieurs', 'largeur_mm': 1.4, 'retrait_mm': 0.15, 'aire_mm2': 638.4295, 'conflit_vis_mm2': 0.0, 'couverture_socle': 1.0, 'couverture_caisson': 1.0, 'export_gabarit_non_imprimable': True}.
- Matrice des paires et contrôles après calcul disponibles dans le JSON. Les contacts d'interface intentionnels et les gabarits doivent être interprétés ; aucune libération impression, aucun STEP A26 écrasé.


## A27 — lecture du contre-audit et vues éclatées

- CI 49147529923 terminée SUCCESS. Les 4 STEP importés restent valides après les calculs. Clips ESP : jeu caisson 0,9 mm, PCB 0,5 mm, XVF PCB 10,8217 mm. Support BME hypothèse 6 mm : jeu carte 0,5 mm ; contact sans volume avec gabarit HP à qualifier. Les 8 fonds PR sont couverts aux quatre tranches sondées (pas une preuve complète d'étanchéité).
- Joint plat candidat : contour des bossages extérieurs, largeur 1,4 mm, retrait 0,15 mm, aire 638,4295 mm², couverture des deux portées 100 % dans le modèle, intersection vis 0 mm² ; gabarit exporté. À tester en compression/étanchéité physique. Aucun usinage de gorge ni changement A26.
- Restent à qualifier les recouvrements socle/caisson 36,64048 mm³, coque/écran proxy 462,32802 mm³, socle/HP proxy 1121,3915 mm³ et PR/caisson 166,50441 mm³ chacun ; ne pas assimiler sans contrôle à des contacts acceptables. Impression non libérée.
- Vues éclatées réelles des 3 STL A26 avec compléments, générateur [generer_vues_eclatees_a27.py](generer_vues_eclatees_a27.py), [CI 49147968563](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49147968563), publication prévue dans preview_a27_vue_eclatee/ (avant, arrière, dessous et STL de visualisation). Au moment de cette entrée, CI vues en attente ; aucun modèle A26 modifié.


## A27 — correction du rendu éclaté

- CI 49147968563 : ÉCHEC, chemin source A22 résiduel dans le générateur. Correction commit 50e79e8fce3fc0b220c99f38db9c53f128147f73 : source preview_a26_consolidation_FIXATIONS et sortie preview_a27_vue_eclatee. Aucun STL ni STEP de conception modifié. Nouveau rendu déclenché, résultat à vérifier.


## A27 — vues éclatées publiées et critères avant impression

- CI 49148203008 SUCCESS : les PNG avant/arrière/dessous et le STL de visualisation des 3 pièces A26 avec compléments sont publiés dans [preview_a27_vue_eclatee](preview_a27_vue_eclatee/README.md). Ce STL éclaté n'est pas à imprimer.
- Lecture détaillée de AUDIT_A27 : jeu HP proxy / chacun des PR proxy **0,0665 mm** ; HP proxy / caisson **0,15 mm** ; ESP nu / coque 0,5 mm et / caisson 0,65 mm ; prise XVF à 90° sans intersection pour les deux hypothèses de position, avec jeu caisson 2,8 mm et coque 3 mm. Les hypothèses HP Ø69 / aimant Ø59 entraînent des recouvrements variables avec le caisson et un recouvrement socle dans les 4 variantes ; le profil axial mesuré est nécessaire. Le BME bas profil reste hypothétique et son support touche le proxy HP sans intersection volumique. Les recouvrements écran/coque, socle/caisson et PR/caisson restent à qualifier. Les jeux très faibles ne sont pas acceptés comme marge d'impression ou de débattement.
- **VERDICT : NON LIBÉRÉ POUR IMPRESSION DÉFINITIVE**. Aucune validation slicer, trajet d'insertion, câble réel, serrage, excursion membranes ou étanchéité physique complète. Priorité : distinguer contacts d'appui des collisions, régler HP et PR avec géométrie réelle, vérifier montage/démontage et épaisseurs ; conserver A22+2.


## A28 — six vis coque/socle, démontabilité et correction lèvre

- Conserver A22+2/A26 et les vues A27. Bossages coque d'origine 12 mm ; dégagement des vis arrière du caisson jusqu'à Z=19,5 mm ; A27 coque/caisson sans intersection, mais jeu minimal 0,05 mm.
- Nouveau script [auditer_a28_montage.py](auditer_a28_montage.py), commit dc6db6361afb03a4a2c68b107915c7919328571a : contrôle indépendant des six axes, têtes/outil hypothétiques, bossages et marge 0,3 mm ; descente verticale discrète du caisson devant support écran ; essais de dégagement local de lèvre du socle aux quatre bossages caisson en conservant la portée du joint et la silhouette.
- **Calcul non encore vérifié**, aucune modification des fichiers A26. Toute correction candidate est exportée séparément. HP/PR réels, câble, écran, maintien BME/ESP, tolérances, étanchéité et impression restent à qualifier.


## A29 — correction ciblée de la démontabilité (étude)

- Guillaume a donné les dimensions ; responsabilité intégration et vérification CAO à notre charge. Conserver l'extérieur A22+2, composants et fixes A26, ne pas demander de nouvelles cotes déjà disponibles.
- Script [etudier_a29_montage.py](etudier_a29_montage.py), commit a5343139b8b4bf57574232d978ea65912d119a9c : contrôle de la descente du caisson, correction uniquement si collision, canaux arrière ou six axes avec marges 0,5/0,8 mm et renfort local côté air nominal 3,2 mm ; rejet si nouvelle collision avec gabarits ; correction de la lèvre du socle ; exports séparés. Contrôle du joint, des épaisseurs, du montage complet et du volume net nécessaire avant impression.
- Calcul A29 non encore vérifié, aucune géométrie A26 écrasée ; ne pas annoncer un résultat de montage avant réception du rapport.


## A28 — résultat confirmé dans les logs malgré échec de publication

- CI 49148817958 : calcul terminé, publication ÉCHEC sur conflit git rebase du journal (pas un échec du calcul). Logs job 151190703545 : les six bossages passent statiquement (avant 5,52 mm, arrière 2,50 mm, latéraux 1,509 mm ; garde radiale 0,3 mm sans collision). Axes, têtes et outil hypothétiques sans intersection socle. Longueur réelle et serrage non validés.
- Descente du caisson nu : 0 à 2 mm sans collision ; à 3 mm intersection coque 28,50803 mm³, puis jusqu'à 1124,2322 mm³ à 60 mm, 101,24659 mm³ à 90 mm ; à 100 mm sortie libre. Support écran sans collision à toutes les positions échantillonnées (minimum 0,9976 mm). **Montage vertical A26 rejeté.** La localisation exacte de tous les obstacles reste à identifier ; étude corrective A29 en cours.
- Le JSON A28 et les éventuels exports n'ont pas été publiés sur la branche ; ne pas prétendre avoir vérifié la correction du socle à partir de ce rapport manquant. Aucune géométrie modifiée par cette lecture.


## A29 — résultats récupérés, base de travail retenue

- CI 49149586930 : calcul et exports réussis, publication initiale échouée par conflit de rebase. Artefacts A28/A29 récupérés via CI 49150255538 ; JSON A29 consulté sur la branche. Candidat arrière marge nominale 0,5 mm : zéro intersection coque et support écran aux 63 positions échantillonnées du caisson nu ; aucun nouveau recouvrement avec les gabarits de composants. STEP valide et exporté. Perte de volume air proxy supplémentaire 5,8504 − 1,8548 = 3,9956 ml. Coque A26 inchangée.
- Socle : dégagement local radial 0,3 mm sur la lèvre, zéro intersection avec caisson A29 et coque, boîte englobante inchangée, export valide. Le test A28 sur socle seul confirme conservation de la portée de joint côté socle (100 %), à revérifier avec caisson A29.
- [Rapport A29](audit_a29_montage/AUDIT_A29.json). Retenir les deux pièces candidates A29 comme nouvelle base de montage, conserver toutes versions précédentes ; ne pas libérer impression.

## A30 — contrôle de la séquence réelle de montage

- Script [auditer_a30_ordre_montage.py](auditer_a30_ordre_montage.py), commit dc8fd2d1ebe3dfa883124b1c65ca42d617397366. Ordre : XVF (insertion par dessous), ESP, écran depuis façade et support, caisson A29 avec 2 PR montés, socle A29 puis HP/vis dessous. Contrôle trajectoires échantillonnées de chaque composant et du caisson en présence des autres, interface joint, ouverture HP et gabarits d'après relevés réels. Pas de nouvelle optimisation acoustique. Tests géométriques limités aux gabarits réellement disponibles ; le Ø maximal HP seul ne décrit pas son profil axial, et le disque XVF maximal avec prises n'est qu'un test conservateur.
- Workflow A30 commit 1b10d25be348ed1b93721489870b6e24fa7a846c ; publie rapport et mesures sans éditer le journal pour éviter les conflits antérieurs. Calcul non encore vérifié, aucune géométrie A26/A29 écrasée ; aucune déclaration d'imprimabilité.


## A31 — ESP32 parallèle au XVF, étude indépendante uniquement

- Demande Guillaume : étudier ESP à plat, PCB parallèles, sans abandonner A29 ni ses fixations. Dimensions extérieures maximales figées 132,14 × 135,86 × 117 mm. A29 et A30 intacts.
- A30 publié : caisson nu et socle A29 passent aux positions testées ; XVF PCB nu passe, enveloppe périphérique extrême non ; trajectoire ESP vertical 69,14389 mm³ d'intersection, PR équipés 79,77696 chacun contre coque, écran depuis façade 269,12001 (gabarit), support écran 0,72203. Joint A27 sur A29 couvert à 100 % des deux côtés. Aucun montage complet libéré.
- Script [etudier_a31_esp_horizontal.py](etudier_a31_esp_horizontal.py), commit d51b88cfd171b28ff298a6364126e52e53746784 : ESP mesuré 64×28×13, réserve 70×34×15 ; scan XY par pas 3 mm et orientations 15°, trois hauteurs, deux hypothèses de connecteur et marge 5 mm. Compare caisson A29 et coque A26 avec/sans clips verticaux existants (lecture seule), quantifie éventuel conflit de toit et contrôle CAO des finalistes. Aucun STEP modifié, aucun nouveau support fabriqué. Résultat à vérifier avant toute décision.


## A31 — résultat de faisabilité ESP horizontal

- CI 49151517273 SUCCESS ; [rapport](etude_a31_esp_horizontal/FAISABILITE_A31.json). Aux trois hauteurs Z=90,5 / 92,5 / 93,5 mm et pour les trois hypothèses de prise XVF, zéro implantation de l'enveloppe ESP 70×34×15 mm avec garde prise 5 mm et obstacles projetés, même en ignorant le caisson. Aucun finaliste CAO. Ce résultat exclut uniquement les configurations échantillonnées avec ces réserves et ces gabarits ; ne prouve pas l'impossibilité physique de l'ESP nu à plat.
- Ne pas modifier le toit ou supprimer les fixations verticales sur ce résultat. A29 reste la référence ; une étude plus fine devrait distinguer PCB nu, zones réelles des connecteurs, sorties des fils et marges localisées plutôt qu'une réserve uniforme.


## A32 — reprise conception ciblée (14/12)

- Guillaume autorise la poursuite de conception, extérieur maximal figé ; conserver A29, A31 non concluante. Ne pas déplacer automatiquement les six vis : les gabarits A30 étaient trop grossiers (PR platine 3 mm au lieu de 1 mm mesuré, HP corps Ø66 sur toute la profondeur). Sources : [CE70PR-4 Dayton](https://www.parts-express.com/pedocs/specs/285-175--dayton-audio-ce70pr-4-specification-sheet.pdf) (ouverture nominale 63,8 mm, aimant Ø60 ±1,2), [ND65-PR Dayton](https://www.parts-express.com/pedocs/specs/290-205--dayton-audio-nd65-pr%202-1-2-inch-aluminum-cone-passive-radiator-specifications.pdf) (ouverture 52 mm et excursion ±5 mm) + relevés physiques Guillaume. Profil axial approché, pas de STEP constructeur confirmé.
- Script [etudier_a32_montage_cible.py](etudier_a32_montage_cible.py), commit a582079dd24f7d013d790d7011cde63d3a428bc4 : tester ESP vertical avec insertion avancée puis translation arrière, PR réels approchés 1 mm + réserve masses, ouverture HP 64,6/65, ouverture PR 53/54/54,8, dégagement local écran sous verre et trajectoire du support, contrôle joint. Exports distincts seulement si tests locaux acceptés ; A29 jamais écrasée. Calcul non encore vérifié, aucune libération impression.


## A32 — lecture des résultats (14/12)

- CI 49230734966 SUCCESS ; [audit A32](etude_a32_montage_cible/AUDIT_A32.json). ESP vertical : insertion avancée de 12 mm puis translation arrière en position haute, zéro intersection aux positions échantillonnées contre coque, XVF et deux hypothèses de prises. Aucun déplacement de vis nécessaire pour ce trajet. PR gabarits révisés (platine 1 mm) : zéro intersection aux positions de descente échantillonnées contre obstacles A30 ; jeu statique coque 1,85 mm ; enveloppe excursion extérieure modélisée jeu 2 mm. HP gabarit axial approché : jeu PR 3,7308 mm chacun et caisson 0,55 mm. Ce sont des résultats sur gabarits, non des mesures physiques.
- Exports candidats A32 : socle ouverture HP Ø64,6 mm et caisson ouvertures PR Ø53 mm, tous deux valides, sans recouvrement statique modélisé, bbox conservées. Portées joint A27 100 % des deux côtés. Support écran : insertion décalée de 1 mm en Y puis translation finale sans intersection échantillonnée. Écran lui-même : deux essais de dégagement rejetés (12,184 / 11,17864 mm³ résiduels) ; aucune nouvelle coque exportée. A29 intacte.
- Reste à résoudre : écran (localiser précisément matière résiduelle), calage et nappe, insertion XVF avec connecteurs réels, jeux réels et contrôle combiné des exports A32, maintien ESP, BME, vis et accès, impression et étanchéité. Pas de libération impression.


## A33 — diagnostic axial écran

- A32 confirmé terminé, rapport relu : collision écran résiduelle uniquement en position finale, pas sur les 8 autres positions testées. Hypothèse A32 verre 1 mm à retrait 0,4 mm (face arrière 1,4) différente du plan V6 (0,7 mm à retrait 0,65, face arrière 1,35). Ne pas enlever davantage de matière avant de distinguer verre, PCB et corps arrière.
- Script etudier_a33_ecran.py commit 47ed4c09d8973591ee4b6652ee18728d43834e10 : trois hypothèses axiales, deux jeux radiaux, profondeur totale 8,2 mm, localisation des intersections par bbox, trajectoire par pas 0,25 mm, témoin de portée annulaire (seuil exploratoire 50 %), contrôle avec support et STEP candidats A32. Export séparé seulement si nominal passe ; collision écran/support rapportée mais non utilisée pour accepter la coque seule. Aucun modèle ancien modifié. Profil PCB, nappe et calage encore approximatifs ; aucune libération impression. Calcul à vérifier.


## A34 — écran 1 mm mesuré et calage des trois M2

- Source relue : main, hardware/kimia-voice/v6/PLAN_MONTAGE_V6.md, relevé du 13 décembre : verre Ø55 épaisseur **1 mm** (ce n'est plus une incertitude), hauteur totale 8,2 mm, entretoises laiton 4 mm, entraxes 29,5/38,5. A33 nominal .7 mm insuffisant. Conserver retrait façade .65 mm : dégager la portée intérieure de .3 mm (arrière verre à 1.65 mm au lieu de 1.35), avec essais de jeu axial 0/.05/.10 mm. Gabarit laiton Ø5 hypothétique, arrière remplacé par trois entretoises distinctes plutôt qu'un disque plein. Prolongement des trois appuis M2 d'environ .9 mm, variantes de jeu, contrôle de l'insertion écran et support ainsi que des obstacles et de la portée de verre. Pas de modification A29/A32/A33 ni de silhouette extérieure.
- Script [etudier_a34_fixation_ecran.py](etudier_a34_fixation_ecran.py), commit 20a846cd5e838e30689365f61f2da22be7785ad9. Exports séparés uniquement si conditions géométriques remplies. Calcul non encore vérifié ; pas de validation physique, nappe/vis/serrage et accès restant à confirmer. Éviter doublon du suivi automatique.


## A34 — résultats

- CI 49259722487 SUCCESS ; [rapport](etude_a34_fixation_ecran/AUDIT_A34.json). Verre réel 1 mm, retrait .65, portée 73.175 %, 81 positions sans collision. Appuis M2 prolongés .9 mm : jeu nominal nul sans intersection, variante .75 mm jeu .15 également acceptable avec calage. Coque/support .2 mm, support/caisson .9976 mm. Deux STEP/STL candidats publiés, A29 conservée. Le jeu nul ne prouve pas le serrage ; diamètre laiton, nappe, vis et accès restent à vérifier. Prochaine priorité : contrôle combiné des pièces A34/A32 et trajectoire caisson équipé, avant toute nouvelle modification. Pas de libération impression.


## A35 — contre-audit de l'assemblage combiné A32/A34

- Guillaume autorise la poursuite. Reprendre les quatre STEP candidats publiés, sans modifier la géométrie ni écraser A29. Script [auditer_a35_assemblage_complet.py](auditer_a35_assemblage_complet.py), commit c1ccdc31f8bd381c18a0f9e4d2771bc1b4bb2e45. Matrice d'intersections et distances, chemins insertion du XVF nu, ESP, écran et support, caisson avec les deux PR, socle équipé HP et BME hypothétique bas profil. Vérifier également portées joint, excursion PR et jeux faibles. Export assemblage de visualisation non imprimable d'un bloc. Les prises de bord XVF, câbles et vis réelles, maintien électronique et tolérances restent à valider. Calcul non encore vérifié ; aucune libération impression.


## A35 — résultats combinés

- CI 49266420697 SUCCESS ; [audit](audit_a35_assemblage_complet/AUDIT_A35.json). Zéro intersection statique sur 55 paires et sur les dix trajectoires échantillonnées, joint 100 % des deux côtés, excursion PR extérieure 2 mm. Quatre pièces valides, enveloppe 132,1346 × 135,8568 × 117 mm. XVF nu seulement, prises hypothétiques, BME 6 mm hypothétique (réel 19 mm avec connecteur), vis et câbles non modélisés. Jeu coque/caisson 0,05 mm trop faible pour garantir montage FDM. A36 localise les zones de contact sous déplacements XY de 0,1 à 0,5 mm avant toute correction, sans modifier la géométrie. Pas de libération impression.


## A37 — résultat confirmé et étude corrective A38

- CI 49326598340 SUCCESS ; [audit complet](audit_a37_contre_audit/AUDIT_A37.json), [vue éclatée avec gabarits](audit_a37_contre_audit/A37_VUE_ECLATEE_COMPOSANTS_GABARITS.stl). A37 ne modifie pas les STEP d'origine. Le premier calcul a expiré ; version optimisée terminée.
- Jeu 0,05 mm localisé entre toit caisson Z97,8 et coque Z97,85 (298 solutions de distance). Translation +Z de 0,1 mm : intersection 67,99856 mm³ ; rotations X/Y ±0,25° : 79–84 mm³. Translations XY ±0,5 mm et retrait vertical nominal sans intersection aux positions testées.
- XVF : huit hypothèses, PCB et prise 33×8×20 passent ; gabarits USB/jack en conflit coque, jack également avec caisson/PR. Largeurs/profondeurs et positions des prises simplifiées, pas de découpe autorisée sur ce seul résultat. Reprendre repère de la carte et géométrie des connecteurs avant modification.
- BME branché 13,5×10,5×19 : 188 positions testées près des ouïes, zéro candidat. La vue éclatée affiche donc encore le proxy bas profil sous socle. Chercher support latéral bas profil avec connexion coudée/fils ou implantation élargie, sans agrandir coque.
- PR conservateurs : zéro intersection et jeu HP 3,1655 mm chacun. Aucune validation physique.
- A38 : [script](etudier_a38_toit_caisson.py) commit fa7220b2be309a52122a5f6bea71d0d78a27ccf4, workflow 08b155d55b084fbd31f4501c786511885df03453. Trois variantes d'abaissement du volume supérieur 0,45/0,75/1 mm, contrôle interfaces, joint et retrait, inclinaisons. Épaisseur et continuité acoustique réelles encore à vérifier. Aucune modification définitive ni libération impression, résultats A38 à relire.


## A39 — BME invisible, XVF affiné (14/12)

- Guillaume demande explicitement que le BME ne soit pas visible/dépassant ; dessous autorisé en dernier recours. Conserver silhouette A22+2 et pieds existants. La vue éclatée A37 déporte intentionnellement le BME ; le proxy sous socle 6mm n'est pas une implantation validée.
- [Étude A39](etudier_a39_bme_cache_xvf.py) : gabarit bas profil 13,5×10,5×6 mm à fils directs/connexion coudée (hypothèse), recherche derrière ouïes puis socle avec retrait périphérique ≥7 mm, parois opaques, cache ventilé vers le bas démontable, deux vis M2 à tête affleurante, trou PCB Ø3, passage fils uniquement hors volume acoustique/joint et axes de vis. Vérifier encombrement total, HP/PR, accès, fixation, joint et table. La connectique droite 19mm ne rentre pas dans les 10mm sous socle. Si aucun candidat, ne pas forcer ni exposer le capteur ; poursuivre recherche.
- XVF : plan Seeed officiel relu graphiquement, USB au -Y local, jack incliné près de l'USB, deux boutons sur ±X, XIAO opposé. Épaisseurs totales dessin 4,51/6,20/4,80/5,66 mm ; enveloppes approximatives issues du plan et dépassements mesurés. Refaire contrôle statique et insertion, 90/270 et miroir ; aucun évidement de coque sur une hypothèse non confirmée. A38 toit en cours indépendamment, A32/A34 conservés.
- Script commits 266e67c66ff6a5b8ae21e3446af57a68e16ed7c5 et 5789dc37a8ec7ee1c39f70983338a879f06e398d, workflow 3ef8dfc3e1780d646264998be709a89ed4867ea2. Calcul non encore vérifié ; aucune géométrie finale validée.


## A40 — préférence utilisateur : BME dessous côté avant

- Guillaume propose le dessous côté avant. Cette implantation devient prioritaire pour éviter la chaleur ESP et cacher le module. Étude indépendante A40 sur socle A32 : centres X0 puis ±8/16/24, Y−39 à −54, rotations 0/90 ; cache 24×18 mm, garde nominale table 2 mm, retrait périphérique 7 mm minimum. Passage fils devant le caisson (Y max < −44,5), contrôles des vis/pieds/HP/joint, module bas profil conditionnel 6 mm. Ni hauteur ni silhouette modifiées. Les anciennes ouïes restent jusqu'à validation de la nouvelle implantation, puis suppression à étudier. A38/A39 inchangées.
- [Script A40](etudier_a40_bme_avant.py), commit 4637b7a2f26160f417394cb46d141f82e8ec0b81 ; workflow 8da54f4222d915f1d0736397c5137c475274c5a0. Calcul lancé, aucun résultat ni emplacement définitif encore validé.


## A38/A39/A40 — résultats et A41 diagnostic avant compact

- A38 : [rapport](audit_a38_toit_caisson/AUDIT_A38.json), CI 49340153296 réussie. Trois variantes solides valides, jeu global 0,4875 mm, insertion nominale sans collision et portée joint 100 %. Variantes 0,75/1 mm passent inclinaisons ±0,5° ; 0,45 mm collision 0,499 mm³ dans une inclinaison. Aucun export car seuil de jeu script 0,49 mm non atteint (écart 0,0025). Préférence 0,75 mm, vérifier épaisseur de toit et origine du nouveau minimum ; pas de pièce retenue ni libérée.
- A39 : [rapport](audit_a39_bme_cache_xvf/AUDIT_A39.json), CI 49341263919 réussie. Quinze emplacements latéraux bas profil 6 mm libres sur gabarit (sans support). Aucune solution dessous complète. USB/jack/boutons/XIAO gabarits en conflit coque, jack avec caisson 10,57 mm³. Toujours approximations, orientations 90/270 seules. Aucun dégagement réalisé.
- A40 : [rapport](audit_a40_bme_avant/AUDIT_A40.json), CI 49342028059 réussie mais zéro candidat complet ; rejets non enregistrés avant validation finale. Ne pas déduire impossibilité du BME lui-même.
- A41 : [script](etudier_a41_bme_avant_compact.py) commit a70e62627e56ed637570db82c87ea7e2759dd43d, workflow 0f7d0575f7535aa85824a659367c2d257e23216c. Balayage avant fin de 4 empreintes 24×18 à 16,5×13,5, retrait ≥5 mm, garde table 2 mm, journalisation obstacles et passages de fils séparés. Aucune pièce modifiée ni export de fixation. Résultats à vérifier. Conserver anciennes ouïes jusqu'à solution effective.


## A42 — correction réelle candidate du toit et de la coque XVF

- Guillaume demande d'aller jusqu'à la finalisation. L'A41 BME avant reste en calcul, ne pas déduire une implantation de données non publiées.
- [Script A42](etudier_a42_toit_xvf.py) commit 898bd7f54314311856a9a97f3e5bee8c59b73270, workflow 724bbbed6a3e5bcc7415221bbf4b365a8be65a8f. Toit abaissé de 0,75 mm, seuil candidat 0,48 mm (A38 mesuré 0,4875), épaisseur 4 mm contrôlée sur échantillons, géométrie basse et joint, inclinaisons ±0,5°, trajectoire et interfaces. Export STEP/STL seulement si tous ces tests passent. Aucun ancien fichier écrasé.
- XVF : évidements intérieurs des gabarits A39 pour orientation 90°, miroir ±, garde 0,35 mm, limite peau externe 2,5 mm et protection des trois supports existants. Contrôles de collision statique, insertion et conservation de bbox. Export candidat seulement si aucun conflit résiduel. Dimensions connecteurs encore approximatives, câblage et accès à vérifier. Aucune découpe extérieure automatique.
- Rectification visuelle : la V7 A2/A3 a un dessus intégré translucide, sans disque plexiglas séparé ; la vue A37 contenait un proxy hérité erroné, à retirer des prochaines vues. Résultats A42 non encore disponibles, pas de libération impression.


## A42 — résultats confirmés, mise à jour du 14/12 à 18h59

- Guillaume rappelle que le journal texte doit être renseigné systématiquement, après chaque étude et résultat, avec les fichiers, choix, échecs et limites, avant de passer à l'étape suivante. Ne pas laisser un statut « en cours » sans le compléter dès publication des résultats.
- [Rapport A42](audit_a42_toit_xvf/AUDIT_A42.json), publication commit 56f5da38e9e9761e7baae7ca925f4ebaa5f6bf95. **Toit caisson abaissé de 0,75 mm : candidat exporté STEP/STL**, solide valide, jeu coque 0,4875 mm, zéro changement volumique sous le plan de contrôle, 102 points d'épaisseur nominale 4 mm contrôlés sans perte, aucun empiètement sur les volumes d'air sondés, portée joint 100 %, insertion et quatre inclinaisons ±0,5° sans collision détectée. Ces contrôles échantillonnés ne certifient pas l'étanchéité physique.
- **XVF : trois variantes de coque candidate exportées** (miroir -1, +1 et combiné). Gabarits USB, jack, boutons et XIAO sans intersection avec les pièces testées et trajectoires échantillonnées libres, supports de fixation conservés (0 mm³ enlevés aux trois volumes protégés), bbox conservée. Le rapport sélectionne la variante combinée, à contre-vérifier sur les positions et connecteurs réels, fiches et câblage, puis avec l'ensemble monté. Pas de preuve de fabrication finale.
- A41 BME sous socle avant : calcul toujours en cours lors de cette lecture, résultat non publié. Conserver cette implantation préférentielle et anciennes ouïes jusqu'à solution effective. Prochaines priorités : résultat A41, support BME invisible, retrait des ouïes si validé, câblage/vis/accès, contrôle assemblage combiné A42 + socle retenu et vue éclatée conforme au dessus intégré sans plexiglas fictif.
- **Aucune libération impression définitive**, aucun ancien modèle écrasé. Les nouvelles pièces restent des candidats de conception.


## A43 — intégration réelle des candidats A42 et logement BME avant

- Demande Guillaume : poursuivre jusqu'au résultat, tenir systématiquement le journal. A42 est la nouvelle base de travail **candidate** : coque miroir combiné et caisson abaissé de 0,75 mm, A34 support écran, A32 socle. Aucun écrasement des anciens STEP.
- A41 toujours en exécution au début de cette étape ; ne pas attendre son résultat pour tester une correction ciblée. Le filtre de passage fil A40 peut expliquer des rejets prématurés (trous proches du gabarit module ou de la paroi) ; ceci est une hypothèse à vérifier, pas une preuve d'impossibilité du logement avant.
- [Script A43](etudier_a43_bme_final_integration.py), commits 5308090c06bdf2f184ae8e80b4a881dbf00d390b et 8da8d6862697f5e9314189881ad8c2c86498ab67. Workflow 01cbb1b6b2c27bd721627964b468b152964df4e4. Recherche ciblée avant sous socle, enveloppes 24×18, 23×17, 22×17 mm, module 13,5×10,5×6 mm conditionnel à connectique basse. Cache opaque avec fentes décalées, 2 mm garde table, retrait périphérique ≥5 mm, fixation par trou PCB, vis cache affleurantes, passage fils indépendant. Journalisation de chaque rejet (profil, encombrement, support, fil, assemblage, maintenance). Export socle/cache seulement après contrôles et démontage échantillonné.
- Si BME candidat obtenu, fermeture des anciennes ouïes latérales par restauration locale de la paroi dans les volumes de découpe historiques, avec contrôle bbox et intersections. Sinon conservation de l'ancienne coque A42 et socle A32. Ne pas supprimer les ouïes prématurément.
- Audit combiné sur pièces exportées : matrice statique, insertion caisson avec PR et socle équipé, contrôle des deux hypothèses de connecteurs XVF et retrait caisson/PR face à ces gabarits. Deux STL de visualisation (monté et éclaté), sans faux plexiglas de la V6. Le BME n'y figure que si l'implantation candidate passe. Les vis/câbles réels, étanchéité physique, tolérances, thermique et slicer restent à valider.
- **Calcul lancé, résultat non encore vérifié, aucune libération impression.**


## A41 — résultats partiels récupérés après interruption

- CI 49345910729 interrompue au timeout ; les trois premières tailles ont terminé et sont attestées dans les logs du job 151853535460. L'artefact ZIP 16789749185 contient le JSON intermédiaire, non publié sur la branche. 24×18 : 189 enveloppes libres, 189 avec passage de fil ; 20×16 : 229 et 229 ; 18×15 : 233 et 224. La quatrième taille n'a pas terminé. Ces nombres comptent les orientations/positions échantillonnées, pas des supports validés.
- Les résultats confirment l'existence de place sous le socle avant. Ne pas réduire arbitrairement le capteur : poursuivre A43 avec un logement compact, fixation et passage fil séparé, puis fermeture des anciennes ouïes si les tests passent. A43 en cours, aucune libération impression.


## A43 — assemblage candidat réussi (14/12/2026)

- Workflow 49355383424 terminé avec succès ; résultats publiés par commit 1b01ec6d3e71900b8a878754c61c0d32526ed72b. [Audit intégral](audit_a43_integration/AUDIT_A43.json). 
- BME sous socle avant : centre X0 Y−50 mm, rotation 0°, logement 24×18 mm, retrait périphérique 8,7976 mm, garde table 2 mm. Passage de fils Ø2,4 mm, position locale X0 Y−6,475 mm. Socle et cache valides et exportés, aucun conflit détecté avec pièces/gabarits, accès outils contrôlés, joint 100 %, retrait module et cache sans collision aux positions échantillonnées. Condition : gabarit bas profil 6 mm nécessitant connectique adaptée (19 mm d'origine non compatible).
- Fermeture des anciennes ouïes BME : coque candidate valide, bbox inchangée, 291,808763 mm³ restaurés, zéro intersection avec les éléments testés, export réussi.
- Audit combiné : geom_candidate=true, matrice statique sans intersection >=0,001 mm³, sept trajectoires (caisson, PR gauche/droit, socle, HP, BME, cache) passent ; deux hypothèses miroir XVF passent contrôles statiques, insertion des cinq gabarits connecteurs et passage caisson/PR. Vues [montée](audit_a43_integration/A43_ASSEMBLAGE_CANDIDATS.stl) et [éclatée](audit_a43_integration/A43_VUE_ECLATEE_CANDIDATS.stl) publiées, sans faux plexiglas.
- **A43 = référence candidate d'intégration, pas libération impression définitive**. Restent vérification câblage et vis réelles, connectique XVF et BME, ventilation/thermique, étanchéité physique, tolérances FDM et slicer ; alimentation reportée. Ne pas interpréter zéro collision sur gabarits et trajets discrétisés comme preuve physique. Prochaines étapes : audit ciblé des vis/outils, assemblage en ordre réel, épaisseurs/printabilité, essais locaux avant impression complète. Aucun ancien fichier écrasé.


## A44 — mesure du volume acoustique net

- Guillaume demande confirmation du connecteur XVF et volume du caisson. A42/A43 : deux gabarits de prise de nappe 33×8×20 mm sans collision, jeu caisson/prise 2,8 mm dans A42, trajectoires contrôlées dans A43. Cheminement réel de nappe et connecteurs physiques encore à valider.
- Dernier volume de référence A22 : 381,75 ml net théorique. Il ne faut pas le présenter comme volume A43, car les renforts, fixations et toit ont changé. A29 indiquait une perte supplémentaire de 3,9956 ml par rapport à son propre témoin. A44 recalcule sans modifier la géométrie à partir du STEP A42 repris dans A43, avec deux méthodes (air nominal corrigé, et extraction de cavité par fermeture virtuelle). Déduction des gabarits HP/PR conservateurs ; volume physique non garanti.
- [Script A44](calculer_volume_a44.py) commit 49d6deb569f5c4d7ea46cab3f2b72cff3ba5ebb7, workflow 32dab0689eac3570053f04d87b1d5ea377b80a9b. Calcul lancé, valeur A43 non encore publiée. A43 reste référence candidate ; aucune libération impression.


## A45 — étude de récupération de volume à l'avant (sans modifier A43)

- Demande Guillaume : voir si un gain acoustique est possible à l'avant sans gêner l'écran. A43 conservée comme référence candidate. Aucun changement de coque, socle, écran ou fixation existante.
- [Script A45](etudier_a45_gain_avant.py) commit 533d6d5b28347f877d3abe3e2365663be48cb034, workflow 085dd4005cdfdb339b4a772ae28c7d7f1b248d98. Cartographie locale derrière écran, essais de lobes avant sous/au-dessus/latéraux, largeurs 24/40/56 mm (latéraux 16 mm), avancées 2/4/6/8 mm, parois et caps nominaux 3,5 mm. Maintenir 2 mm supplémentaires de marge sur volume ajouté face écran/support et 0,5 mm face coque, vérifier connexion à air existant, joint, collisions, gain net incrémental et insertion après écran. Câble écran réel et accès outils à contrôler ultérieurement. Export uniquement candidat répondant aux tests. Aucun résultat encore vérifié, aucune libération impression.


## A44 — volume mesuré sur géométrie candidate, résultats

- CI 49358419417 terminée SUCCESS. [Rapport A44](audit_a44_volume/VOLUME_A44.json). Méthode de référence air nominal corrigé par STEP : A32 brut 619,6524 ml, déplacement gabarits HP/PR 203,0183 ml, net 416,6342 ml ; A43 brut 616,9425 ml, déplacement 203,0158 ml, net 413,9267 ml (≈0,414 L). Différence A32→A43 −2,7075 ml (−0,65 %). Ne pas comparer directement avec 381,75 ml A22 : géométrie et gabarits de déplacement différents.
- Méthode indépendante par complément et obturation virtuelle : aucune cavité principale isolée, volume intérieur toujours connecté à extérieur dans ce modèle de calcul. Cause à diagnostiquer (obturations virtuelles incomplètes ou fuite modélisée) avant affirmation d'étanchéité ou de volume exact. Le résultat net est un proxy, pas une mesure physique. A45 en cours, ne pas modifier la référence A43 sans validation du gain et de l'étanchéité.


### A45 — contrainte de montage écran explicitée par Guillaume

- L'écran et son support sont fixés sur la coque externe AVANT de descendre cette coque sur le caisson acoustique. Ne jamais valider un gain avant uniquement en position finale. Conserver le couloir vertical balayé par l'ensemble écran/support (et réserve de nappe à vérifier) au-dessus de sa position finale. Priorité au volume sous l'écran, puis aux côtés hors couloir balayé.
- Le script A45 en cours teste déjà le mouvement relatif inverse (caisson descendu face à coque, écran et support fixes) sur 16 positions de 0 à 108 mm : équivalent géométriquement à la descente de coque équipée sur caisson fixe. Il vérifie 2 mm de marge sur le volume ajouté en position finale, mais seulement les intersections aux positions discrètes du trajet. Avant de retenir un candidat, contrôler la marge sur le trajet entier et le montage de la coque équipée, nappe comprise si son enveloppe est disponible. Ne pas supprimer le retrait haut pour gagner du volume si cela compromet l'emboîtement. A43 conservée.


## A46 — fixation écran intégrée à la coque et libération des côtés

- Guillaume propose, sur la vue éclatée, de supprimer les deux larges zones latérales du support indépendant et d'intégrer ses trois points de fixation directement à la coque externe, afin de libérer de l'espace pour le caisson. A43 conservée intacte, étude A45 indépendante.
- [Script A46](etudier_a46_ecran_integre.py) commit 7652c287cec81bc1db40f4114fc010f0cf907089, workflow 4a07ef92c52035f3cda81a0b97627a8c6f91824e. Essai de trois bras radiaux courts reliés à la façade interne, largeur 5,5/7/8,5 mm, rayons d'ancrage 32/34/36 mm, profondeur 3/4 mm. Trois points M2 et plan d'appui Y+8,85 mm conservés, verre et silhouette inchangés. Contrôles de connexion des ancrages, accès outils arrière, insertion écran par l'avant, collisions et mouvement relatif coque équipée/caisson. Export seulement si candidat conforme et économie de plastique sur l'anneau.
- Les anciens bossages latéraux de coque ne sont pas supprimés automatiquement à ce stade. Si A46 passe, vérifier rigidité, nappe écran, longueur/accès vis, imprimabilité des bras, puis retester le gain acoustique avant avec la nouvelle enveloppe balayée. L'économie de plastique du support n'est pas encore un gain de volume acoustique. Pas de modification A43 ni libération impression. Calcul lancé, résultat à vérifier.


## A47 — logement BME intégré au socle, chargement par le dessus

- Guillaume propose de supprimer aussi le cache BME rapporté : logement directement imprimé avec le socle, ouvert côté intérieur pour y glisser le module, fond et côtés opaques et ventilation en sous-face. Conserver l'implantation avant, les dimensions extérieures et le retrait périphérique, éviter la cavité acoustique.
- [Script A47](etudier_a47_bme_socle_integre.py) commit 11805df3c48db2d5199ca036a61aedb8ac32b732, workflow 7327c9433c34a78d21eea634a21816a16ba7a883. Cuve 24×18 mm, fond intégré 1,2 mm, rails de guidage, appuis et siège de vis, deux fentes décalées de l'aplomb du capteur, garde table nominale 2 mm. Test en priorité du gabarit d'origine 13,5×10,5×19 mm (connecteur pouvant émerger dans l'espace interne), puis alternative basse 6 mm si nécessaire. Vérifier ouverture hors joint et caisson, insertion/retrait par le dessus coque enlevée, outil, montage socle équipé, conservation bbox. Export uniquement candidat conforme. Direction réelle du connecteur, retenue/vis, câbles, visibilité et thermique à confirmer. A43 conservée, aucun changement des anciennes pièces. Calcul lancé, pas de libération impression.


## Résultats A46/A47 — 14/12/2026

- A46 CI 49360600257 SUCCESS, [audit](audit_a46_ecran_integre/AUDIT_A46.json), commit 734b691eb75ef4cd9831eff907bea2e9995fcba8. Coque candidate intégrant trois bras largeur 5,5 mm, profondeur 3 mm, ancrages rayon 32 mm. Ancrages recouvrant la coque de 64,33982 mm³ chacun, conservation bbox, zéro collision statique et outil. Insertion écran 81 positions, passage caisson face à coque équipée 16 positions sans collision. Économie plastique 7924,61184 mm³ par rapport à l'anneau (pas un gain acoustique). Anciennes fixations latérales non supprimées automatiquement. Rigidité, impression et nappe à vérifier.
- A47 CI 49360942302 SUCCESS, [audit](audit_a47_bme_socle_integre/AUDIT_A47.json), commit 2bbde5092fc6709c6c5cd6c5d097c4d3a8b50731. Logement intégré 24×18 mm, centre X0 Y−52, orientation 0°, gabarit module **19 mm** accepté sans collision ; retrait périphérique 6,7976 mm, garde table 2 mm, ventilation nominale 19,8 mm². Joint 100 %, insertion haute 14 positions, outil et montage socle équipé 12 positions OK. Quatre essais antérieurs rejetés pour ouverture croisant caisson/joint. Connecteur réel, courbure fils, vis, ventilation/thermique et impression non certifiés.
- A45 encore en cours (49359010627). Prochaine consolidation : assemblage combiné A46/A47 avec caisson A43, puis gain avant seulement si compatible avec cette nouvelle enveloppe. Trois pièces imprimées visées, mais pas de libération impression ni d'écrasement A43. Priorité aussi à la résolution de l'étanchéité numérique A44.


## A48 — vue éclatée trois pièces demandée par Guillaume

- [Vue éclatée mécanique A48](preview_a48_vue_eclatee/KIMIA_A48_VUE_ECLATEE_3_PIECES.stl) : maillages STL réels A46 coque, A42 caisson et A47 socle, concaténés sans modifier leur géométrie, translations Z +130 / 0 / -45 mm, 59734 triangles. Contrôle structure STL et séparation des trois pièces en Z. Vue sans composants, ni support écran ni cache BME séparés. A45 non intégrée à cette vue. Validation combinée encore nécessaire ; pas de libération impression.


## A49 — renfort écran en Y et contrôle de l'ouverture ronde (14/12/2026)

- Guillaume demande de relier les trois fixations intégrées A46 au centre, selon son croquis en Y, et signale un méplat visible en bas de l'écran. Conserver les ancrages externes et les trois axes M2, ne pas recréer le support latéral encombrant.
- [Script A49](etudier_a49_ecran_y.py), commit c2605570bff2a05d10a007a6810949ebffd7685b ; workflow 1994beaf95df01583de71b7cb05e3ae556ad1688. Candidat indépendant A46, socle A47 et caisson A42. Essais de trois nervures reliées par un moyeu, largeurs 4,5/5,5/3,5 mm, profondeurs 3/2,5/2 mm, positions du moyeu ajustables. Contrôler recouvrement des bossages, perçages et accès arrière M2, validité monobloc, collisions, insertion écran par l'avant et descente relative coque équipée/caisson. Ouverture visible circulaire nominale Ø55,4 mm jusqu'à la face arrière du verre ; ne pas supprimer le dégagement inférieur nécessaire au PCB en arrière, ni réduire la portée restante du verre. Audit de la matière périphérique par secteurs : une surdécoupe antérieure éventuelle doit être diagnostiquée, pas masquée. Vue éclatée trois pièces exportée uniquement si les tests de géométrie passent.
- Calcul non encore vérifié ; contrôler visuellement le contour et le méplat sur STL, vérifier la rigidité physique, la nappe et l'imprimabilité. A46/A47/A43 conservées ; aucune libération impression. Reprendre cette demande avant toute optimisation A45 qui dépend de l'enveloppe de fixation écran.


## Résultat A49 et étude A50 — caisson avant élargi en U

- A49 CI 49362822972 SUCCESS, [audit](audit_a49_ecran_y/AUDIT_A49.json) : nervures 4,5×3 mm, ajout 679,71078 mm³, recouvrement des trois bossages 47,14146 mm³ chacun, un solide valide, zéro collision sur gabarits et trajets 81/16 positions. [Vue éclatée A49](audit_a49_ecran_y/A49_VUE_ECLATEE_3_PIECES.stl). **Méplat NON résolu** : découpe nominale Ø55,4 n'a retiré aucune matière et sondes périphériques nulles (profondeur/position à revoir sur surface réelle). Portée verre inchangée 73,175 %. Pas de validation visuelle ni de rigidité physique.
- A45 ancien support : gain net proxy 4,94406 ml, lobe 56 mm, avancée 6 mm, Z31–65, trajet 16 positions sans collision. Candidat indépendant non retenu automatiquement. Volume A44 413,9267 ml proxy, étanchéité numérique à résoudre.
- Guillaume propose d'élargir l'avant du caisson près des deux radiateurs passifs afin d'intégrer les renflements cylindriques dans une paroi plus continue, raccord inférieur arrondi autour de l'écran (U ouvert en haut pour le montage). Aucun changement de coque, socle, position HP/PR ni plan de fixation PR. [Script A50](etudier_a50_caisson_u.py) commit 03b4313004aa6df24290b2404692c1c0e20c0896, workflow 9e54aa4f4b43e3011a3bd523873cfb11d686d517. Essais largeur 78/84/90 mm, avance 4/6/8 mm, rayon U 28/30 mm, départ Z12/18, sommet Z92, parois ajoutées 3,5 mm. Vérifier ouverture dans l'air existant, protection des 8 axes de fixation PR, joint, collisions A49/A47, trajectoire coque équipée et marge écran 2 mm. Mesurer gain net proxy et publier STEP/STL seulement si candidat conforme. Ne pas annoncer suppression des renflements sans contrôle visuel, ni étanchéité physique. A42/A49/A47 conservées. Calcul lancé, résultat non vérifié.


## A50 rejetée et correction A51 — ne pas confondre bossages et collisions

- A50 workflow 49364144181 terminé, 36 essais rejetés au précontrôle : aucun contact avec PR eux-mêmes, écran ou coque sur ajout testé ; les 4 cylindres artificiels Ø7×13 mm autour des axes avant PR déclenchent tous les rejets. Départ Z12 touche aussi le gabarit BME ; Z18 ne le touche pas. Aucun STL A50 validé. Ce n'est pas la preuve que l'avance avant est impossible.
- Guillaume confirme que l'avance de la paroi doit englober les renflements PR plutôt que déplacer les radiateurs. A51 conserve le U et les dimensions extérieures. [Script A51](etudier_a51_caisson_u_fixations.py) commit 7acbd5153d21b54f2216d1e08ad202c74f98f123, workflow 77399ef89b6aa3b4246d091e4998787bad0e3187. Les bossages existants A26 Ø8,5×5,8 mm sont des réserves de matière et non des obstacles ; les avant-trous borgnes Ø2,6×3,8 mm doivent rester libres et leur fond intact. Vérification du maintien des volumes de bossage, accès outil depuis extérieur, PR latéraux, marge coque et écran pendant descente. Départ Z18/20 pour BME, autres dimensions A50 conservées. Aucune suppression de vis ou de protection. Contrôler aussi le gain net, joint et continuité acoustique ; méplat A49 non résolu. Calcul non encore vérifié, aucune libération impression.


## A52 — deux joues avant uniquement, croquis bleu Guillaume

- Clarification sur capture A43 annotée en bleu : les seules zones à avancer sont les deux joues latérales avant au droit des renflements PR ; ne pas avancer le centre et ne pas déplacer les radiateurs ou la coque. Raccord bas arrondi facultatif, à étudier séparément après les joues.
- [Script A52](etudier_a52_joues_avant.py) commit c9af0c872f58e5b5c3728d9bde0dde8860d68fed ; workflow 88c877cbbd0cd97da2a43c07503bfa9cabf268a0. Essais de deux extensions symétriques X ±24/27/30 à ±49 mm, avance 6/8/10/12 mm depuis Y−43, départ Z34/39 et sommet Z89/94, parois 3,5 mm. Couloir central intact (48/54/60 mm). Conserver le caisson A42, le socle A47 et la coque A49 comme sources intactes. Contrôles de communication de chaque extension avec la cavité, gabarits PR et pilotes borgnes, joint, collisions, trajet coque équipée, marge et gain de volume estimé. Export STEP et STL éclaté seulement si candidat conforme. Vérifier visuellement si les renflements sont réellement absorbés ; méplat écran A49 non résolu, étanchéité physique et imprimabilité non certifiées. A51 demeure une étude indépendante ; ne pas la retenir de préférence au croquis bleu sans comparaison.


## A53 — récupérer le volume sous les deux radiateurs passifs (croquis rouge)

- A52 terminée : 48 essais rejetés au précontrôle pour 228,51123 mm³ de matière ajoutée dans chaque gabarit PR ; valeur identique sur tous les essais. Aucun STL sélectionné. Revoir la construction de la cavité autour des PR, ne pas confondre ajout de paroi dans le gabarit et position réelle du radiateur. A51 encore en cours au dernier contrôle.
- Guillaume indique un autre volume disponible sur les deux côtés, sous les PR, en suivant le socle et en laissant le passage pour les vis de carrosserie. [Script A53](etudier_a53_volume_sous_passifs.py) commit 874b3417f899abd2447a0b58ae2c6ce23511c8f1 ; workflow 76408182d156d842c707675457d78a95b526da62. Étude indépendante A42/A49/A47 : deux extensions basses suivant profil extérieur décalé de 4,5/5,5/6,5 mm, Z9 ou 12 jusqu'à Z30 (sous bride PR Z32), Y−42 à +12/+28, épaisseur 3,5 mm. Empreinte du joint conservée, réserves locales des six axes de vis coque dont X±55 Y−10, jeu autour des vis/outil et contrôle HP/PR/BME/coque/écran et montage. Mesurer seulement le volume ajouté qui communique avec cavité existante, contrôler étanchéité et imprimabilité séparément. Ne pas modifier le socle ou la carrosserie. Export éclaté si candidat conforme ; calcul en cours, aucune validation physique.


## A54 — correction des passages PR lors de l'agrandissement avant

- A52 : 48 rejets identiques de 228,51123 mm³ par PR. Hypothèse précise : la fusion de l'extension et la soustraction du volume d'air nominal A19 ne préservent pas nécessairement les alésages réels A32. Rapport A32 : ouverture PR Ø53 mm, profondeur de coupe 5,1 mm, gabarits PR sans collision. Ne pas traiter la collision comme fictive : vérifier la matière ajoutée avant et après correction.
- [Script A54](etudier_a54_joues_passages_preserves.py), commit 3a709334d8e63ecccf93c0230d6071a6c61e64d9 ; workflow b237cf8f2f7364abc5c40b8092d0321f8b058776. Soustraction explicite des deux alésages Ø53 uniquement de la matière ajoutée, comparaison du volume de matière dans les alésages avant/après, conservation des bossages et pilotes, vérification des collisions et de l'insertion latérale des PR et du passage de la coque équipée. Aucun contrôle désactivé. Exclusion des alésages du calcul de gain. Même objectif de deux joues avant symétriques, retrait central conservé. A42/A49/A47 intacts. Résultat à vérifier avant toute sélection ou fusion avec A53. Le méplat reste non résolu et les validations physiques restent à faire.


## A51 résultats et A55 diagnostic insertion PR de référence

- A51 terminée, [audit](audit_a51_caisson_u_fixations/AUDIT_A51.json). Candidat largeur 90, avance 8, rayon 28, Z18–92 : gain proxy 10,00384 ml, zéro intersection statique, joint 100 %, jeu ajout/coque 3,6978 mm (trajet 3,56), écran 9,1657 mm, trajets coque équipée sans collision. Candidat rayon 30 : gain 8,281 ml. Les 8 candidats testés en insertion PR échouent tous à 84,0376 mm³ par côté, aux mêmes décalages 4/8/12/16 mm. Pas de sélection ni export. Le gabarit conservateur utilise Ø54 sur le panier tandis que l'ouverture A32 est Ø53 ; intersection annulaire théorique sur 1 mm = 84,04 mm³. Cela suggère une limite de l'ouverture antérieure plutôt qu'une collision due à l'avance avant, mais reste à vérifier sur A42 intact.
- [A55 diagnostic](diagnostiquer_a55_passifs_reference.py), commit 6e7e9af0beb825e3c5c0691fb8c17c5154772ba5 ; workflow 0b656c8eabfad7e283287566cf736804cecd0475 : comparer les trajets latéraux nominal Ø52,3 et conservateur Ø54 sur A42 non modifié. Aucun changement géométrique ni désactivation des contrôles. Si la référence bloque, vérifier les dimensions axiales réelles du PR avant d'adapter le passage ou de déclarer montage validé. A53/A54 toujours en calcul lors de ce contrôle.


## A55 confirmé et A56 — sortir un candidat intermédiaire unique

- A55 terminé : [audit](audit_a55_passifs_reference/AUDIT_A55.json). Sur A42 intact, deux trajets nominaux Ø52,3 sans intersection (17 positions chacun) ; gabarit conservateur Ø54 donne exactement 84,0376 mm³ par côté aux décalages 3 à 16 mm échantillonnés. Le blocage A51 est donc déjà présent dans la référence. Vérifier le diamètre axial réel du panier avant impression ; monter les PR sur le caisson avant la coque équipée.
- A53/A54 toujours en calcul CAO. Pour obtenir un résultat exploitable sans nouvelle exploration exhaustive, [A56](etudier_a56_candidat_cible.py) commit 8891fca5447fc29cb5ecc94081bc93424f8cd82a, workflow a1743c54184c76b83ce086ccfa6005618087545c. Un seul candidat A51 (90 mm largeur, avance 8, rayon 28, Z18–92 ; gain précédemment calculé 10,00384 ml). Conserver le contrôle statique conservateur, vérifier insertion nominale et absence de collision avec matière nouvellement ajoutée sur trajet conservateur, publier aussi les intersections absolues A42 et A56. Export conditionnel STEP/STL éclaté intermédiaire, pas une consolidation A53/A54 ni une libération impression. Aucun ancien fichier supprimé.


## A56 résultat — candidat intermédiaire publié

- CI 49373238695 SUCCESS, [audit A56](audit_a56_candidat_cible/AUDIT_A56.json), [vue éclatée STL](audit_a56_candidat_cible/A56_VUE_ECLATEE_3_PIECES.stl). Gain net proxy 10,00384 ml (total estimé 423,93 ml selon référence A44). Zéro collision statique, insertion nominale PR sans collision, aucun contact du gabarit conservateur sur matière ajoutée pendant insertion (17 positions/côté), intersection conservatrice préexistante inchangée. Descente coque équipée 16 positions sans collision, jeu minimal ajout/coque 3,56 mm, écran 9,1657 mm ; joint et bossages préservés. Candidat intermédiaire uniquement ; A53/A54 non consolidés et méplat A49 non résolu, étanchéité physique et diamètre réel PR à vérifier. Pas de libération impression.


## A53/A54 terminées et A57 — consolidation des deux optimisations

- A53 : [audit](audit_a53_volume_sous_passifs/AUDIT_A53.json), 12 essais, aucun export à cause du trajet PR conservateur préexistant (84,0376 mm³). Meilleur gain proxy 10,78855 ml (retrait 4,5 mm, jeu coque 0,5 mm). Variante retenue pour la consolidation : retrait 5,5 mm, Z9–30, Y−42/+28, gain 9,49952 ml, jeu coque 1,5 mm, six réserves de vis libres, aucune collision statique ou de descente coque.
- A54 : [audit](audit_a54_joues_passages_preserves/AUDIT_A54.json), 48 essais. La conservation explicite des alésages supprime l'intersection A52 de 228,51123 mm³ avec chaque PR sur les candidats conformes. Meilleur gain proxy 9,89917 ml : X±24 à ±49, avance 10 mm, Z34–94, jeu coque au trajet 1,56 mm, écran 8,9965 mm. Aucun export (trajet conservateur préexistant). Une anomalie de mesure d'un bossage de référence à 0 dans cet essai justifie le recalcul sur STEP fraîchement chargé, sans exploration multiple.
- [A57](etudier_a57_consolidation_volume.py) commit b6722872e2731e650f5acd2c13513d6e699c2952, workflow 67756e46cb88d0fc4ba219c3512c785eb14728f3 : un seul candidat, intégration des deux géométries A53/A54 depuis A42, et non cumul sur A56 (alternative avant). Contrôles de collision statique, insertion nominale, trajectoire conservatrice comparée à la référence et absence de collision avec la matière ajoutée, passages vis, joint, bossages, alésages et marge coque/écran. Gain combiné attendu de l'ordre de 19,4 ml, à mesurer réellement et non additionner comme un résultat validé. Préserver les STL A56. Méplat A49 toujours non résolu, et aucun accord d'impression physique. Export de la nouvelle vue éclatée uniquement si critères numériques conformes.


## A58 — correction du relief écran et contre-audit global des trois pièces

- Source du contour irrégulier identifiée dans A33 : union du passage rond Ø51,4 et d'un dégagement PCB inférieur rectangulaire tronqué à R27,7, jusqu'à la façade. A49 Ø55,4 n'a retiré aucune matière : le logement avant d'origine est Ø60. [A58](auditer_a58_assemblage_global.py) commit 4e247ed1b632fba1d092d0ac37478df318c49516, workflow 6e3185364bc8311a7f1bc1b60c40215a3414e904. Reprendre uniquement le raccord inférieur derrière le verre par profil radial progressif R25,7–27,7, maintenir la bouche ronde Ø60 et mesurer son contour réel sur 36 directions, avant/après. Contrôler retrait de matière effectif, portée du verre ≥50 %, conservation de la silhouette, Y et axes M2. L'ouverture PCB arrière ne peut pas être déclarée parfaitement concentrique : elle garde le dégagement inférieur nécessaire au PCB. Vérification visuelle encore requise.
- Contrôle global sur STEP A57 publié (pas de substitution silencieuse si rejet), coque corrigée A49 et socle A47 : matrice 3 pièces + HP, PR, écran, ESP, XVF et BME 19 mm avec trou, deux hypothèses de prises XVF, excursion PR, joints, accès vis, trajectoires écran, XVF, ESP, BME, insertion PR nominale et matière nouvelle, montage caisson équipé sur socle et descente de coque équipée. Export éclaté 3 pièces uniquement si les critères numériques passent, avec contrôle du fichier STL binaire. A57 encore en calcul lors du lancement, récupération automatique du rapport par le workflow A58 ; A56 disponible comme version intermédiaire. Aucune affirmation d'étanchéité physique, câble réel, alimentation ou libération impression.


## A57 validée, A58 contre-audit et A59 comparaison XVF

- A57 : [audit](audit_a57_consolidation_volume/AUDIT_A57.json), [STL éclaté](audit_a57_consolidation_volume/A57_VUE_ECLATEE_3_PIECES.stl) vérifié présent. Gain net proxy 19,39869 ml, total estimé 433,32539 ml. Zéro intersection statique, montage nominal PR et nouvelle matière sur trajet majoré sans collision, joint et huit bossages préservés, jeu ajouté/coque 1,5 mm et écran 8,9965 mm. Deux extensions consolidées, pas de libération impression.
- A58 : [audit](audit_a58_assemblage_global/AUDIT_A58.json), aucun export, zéro collision statique, 16 trajets réussis sur 17. Portée verre 69,234 % (avant 73,175 %), retrait 6,18026 mm³, raccord inférieur arrondi, bouche R30 mesurée circulaire ; résultat visuel non confirmé. Seul trajet XVF vertical du disque nu échoue aux décalages −16, −24, −32, −40, −52 mm (maximum 0,48165 mm³). Position finale sans collision, XVF/caisson 5,75 mm, prises/caisson 2,8 mm. A42 avait validé le disque et les gabarits d'éléments de bord sur les positions testées, y compris −16, −24, −40 : ne pas attribuer automatiquement cet écart à l'agrandissement du caisson.
- A59 : [script](auditer_a59_montage_xvf.py), commit eab70126dfe52fa0e3c244a61654c160d1272c49, workflow a2a6c5adda017ea2bfb4f9baac769238bbe61941. Comparaison A42/A49/coque corrigée réimportée aux mêmes positions, localisation des intersections ; recherche d'un trajet avec décalage XY temporaire et gabarits rigides des éléments de bord. Aucun changement de position finale, aucun nouvel évidement de coque. Export conditionné au contrôle global, dimensions réelles et câbles toujours à valider.


## A59 résultat et A60 finition esthétique du caisson

- A59 terminé sans sélection : sur mêmes hauteurs, A42 ne présente aucune collision du disque XVF, A49 et coque corrigée A59 présentent les mêmes petits contacts localisés à l'avant (Y−56,05 à −55,9476), maximum 0,48165 mm³. Aucun trajet alternatif retenu avec enveloppes rigides testées. Ne pas modifier silencieusement les supports ni imputer le contact au caisson.
- Guillaume demande une finition fluide des extensions A57, pas de nouveaux blocs. [A60](etudier_a60_finition_caisson.py) commit 0b11847431b71e11d50373635906c01c1d2bf3e5, workflow e7794d1b601a358594b85f9b050d6c102ca25b1b. Un seul candidat dérivé de la construction A57 : congés avant R5/R3, contours bas arrondis R2 et raccords de hauteur courbes par loft R3, cavités décalées nominalement de 3,5 mm. Conservation du montage et des alésages, des réserves de vis et du joint ; contrôle de confinement des cavités, collision et insertion, marge ajout/coque au moins 1 mm, gain proxy au moins 17,5 ml sur référence A44 (objectif de perte <1,9 ml vs A57). Export conditionnel, contrôle esthétique sur STL requis. A57 conservée intégralement, A49/A47 inchangés, problème XVF A59 indépendant et non résolu. Ni étanchéité physique ni épaisseur locale exhaustive ni libération impression certifiées.


## A60 échec CAO et correction A61

- A60 CI 49385558426 en échec sur validité des solides des raccords bas avant contrôle des collisions. Aucun STL ni rapport A60 publié ; ne pas assimiler l'échec du loft à un manque de place.
- [A61](etudier_a61_finition_caisson.py) commit 37133d5a61feb7bef1a81f6a2a49c3f32e97786c, workflow 9bfc84b1f6cbdca51bb09deb6387879c639fe795. Remplacer les lofts fragiles par congés natifs du prisme arrondi, rayons 3/2/1 mm si solides valides ; sinon garder profil XY arrondi R2 et noter explicitement absence de congé haut/bas. Vérifier confinement de la cavité, gain minimal 17,5 ml et marge coque 1 mm, fixations et trajets identiques à A60. Congé avant R5, tentative R3 en façade. Aucun ancien fichier écrasé. Contrôle esthétique et physique toujours nécessaires.


## A61 résultat — finition caisson validée numériquement

- CI 49386843838 SUCCESS, [audit A61](audit_a61_finition_caisson/AUDIT_A61.json), [vue éclatée vérifiée présente](audit_a61_finition_caisson/A61_VUE_ECLATEE_3_PIECES.stl). Congés avant R5, tentative R3 en façade (application effective à confirmer visuellement), profils inférieurs R2 et congés natifs R1 des deux côtés. Volume net proxy 433,29808 ml, perte de 0,02731 ml vs A57. Zéro collision statique, insertion nominale PR et trajet caisson conformes, aucun contact nouveau avec gabarit conservateur PR (interférence de référence inchangée). Marge ajout/coque 1,5 mm, écran 10,0342 mm, joint et fixations préservés. A49/A47 inchangés : insertion XVF A59 non résolue, correction écran A58 non intégrée. Contrôle esthétique et étanchéité physique encore nécessaires. Pas de libération impression.


## A62 — raccordements continus demandés sur captures A61

- Guillaume signale les marches verticales des deux joues avant, l'arrêt abrupt de l'extension basse et un orifice suspect sur la face PR. A61 X extérieur ±49 contre plan PR ±49,291 mm, congés R5/R3 indépendants ; limite basse Y−42 contre Y−53 pour les joues. Le jeu réel et les contraintes locales doivent être mesurés, pas déduits seulement de la capture.
- [Script A62](etudier_a62_raccords_continus.py), commit 3f0db35094f3ed63864db8e9494b0a21c8ad85aa ; workflow 775292ab8a5eb1641f4af67439da1a42722d37c6. Variante indépendante depuis A42/A49/A47 : alignement des faces extérieures des joues sur le plan PR, suppression du congé qui interrompt le plan extérieur, arrondi des angles intérieurs, prolongement du profil bas vers Y−53 sous réserve du profil coque et des six réserves vis. Audit des bornes réellement obtenues et de la matière au fond des huit pilotes Ø2,6 (2 mm de fond attendu), en plus des contrôles A61. L'identification du trou marqué en bleu reste à confirmer sur le modèle. Aucun changement de plan PR, coque, socle, écran ou joint ; A61 conservée. Résultat de calcul et contrôle visuel encore nécessaires, ne pas annoncer un raccordement validé ni une étanchéité physique. Si rejet, documenter sa cause précise. Le problème XVF A59 et le passage PR conservateur demeurent indépendants.


## A62 résultat et A63 — refaire le profil avant, contrôler le jour latéral

- A62 CI 49390747363 SUCCESS, [rapport](audit_a62_raccords_continus/AUDIT_A62.json), [STL](audit_a62_raccords_continus/A62_VUE_ECLATEE_3_PIECES.stl) publié ; 438,76418 ml proxy, jeu coque 1,5 mm, écran 9,0014 mm, zéro collision statique et trajet caisson nominal OK ; huit fonds borgnes contrôlés. Congés inférieurs asymétriques (0/1 mm). Guillaume rejette visuellement les blocs avant persistants (flèche bleue) et signale une fente verticale côté droit en bas (flèche rouge). Ne pas confondre cette fente avec les huit pilotes PR, ni la déclarer normale sans identification.
- [A63](etudier_a63_profil_continu.py) commit adaa884ad0f0dc57bf12f4aff870cd50d103e30a, workflow 4ac917eeef3c52ee9fd5d5693ff517deb5401429 : construire le contour avant en XY à partir du profil A19 existant et de l'extension, limité par le retrait coque 5,5 mm et les réserves de vis, puis extruder la joue sur Z9–94 pour supprimer la coupure Z30–34. Même profil arrondi bas R2 sans congé haut/bas asymétrique. Vérifier la peau extérieure basse hors des réserves de vis, des deux côtés, et rejeter si matière manquante dans la zone contrôlée. Localisation précise de la fente d'après capture non établie, audit de peau partiel, étanchéité globale et contrôle visuel restant nécessaires. Conserver plan PR, joint, A42/A49/A47 et A62 ; publier uniquement après les mêmes contrôles de montage et de collision. Aucune libération impression.


## A63 rejet et A64 — dégagements localisés sur coque réelle

- A63 CI 49393737607 terminée, [audit](audit_a63_profil_continu/AUDIT_A63.json) : aucun candidat sélectionné, collision coque 220,397009 mm³, tous les autres gabarits et réserves vis à zéro. Le contrôle peau basse n'a pas été atteint. Aucun STL A63 validé.
- [A64](etudier_a64_raccords_degagements.py) commit 4be2a55d688e47c024057cb3753a521c7a5bbed7, workflow e4b585aa793ef2ffd5e4904832f92ea1cea3a1be. Identifier les intersections réelles de la matière ajoutée avec la coque aux 16 positions de montage, enregistrer leurs volumes et coordonnées, retirer localement leur boîte englobante +1,5 mm et symétriser ; retrait de la cavité +5 mm pour réserver 3,5 mm supplémentaires. Conserver profil continu Z9–94, A42 intacte, plans PR et fixations. Vérifier de nouveau toutes collisions, marges, montage, joint, fonds borgnes et bande extérieure basse de 1,5 mm hors dégagements. Ne pas déclarer la fente de la capture identifiée ni fermée sur ce seul contrôle ; validation visuelle et étanchéité globale restant nécessaires. A62 reste dernier STL validé numériquement. Calcul A64 non vérifié au lancement.


## A64 résultat et A65 — marge minimale coque

- A64 CI 49478655418 terminée, [audit](audit_a64_raccords_degagements/AUDIT_A64.json) : zéro collision statique et sur 16 positions de montage caisson ; trajets PR nominaux et absence de collision nouvelle du gabarit conservateur OK ; huit fonds borgnes intacts, joint 100 %, aucune matière manquante dans les deux bandes basses auditées. Gain proxy 34,20783 ml, soit 448,13453 ml total non certifié. Seul rejet : marge ajout/coque 0,8587 mm inférieure au minimum 1 mm. Pas de STL sélectionné. La fente exacte de la capture n'est toujours pas localisée ni visuellement confirmée.
- [A65](etudier_a65_marge_coque.py) commit 7088e6d8e2b1b32290996848deafcb46dd0544a8 ; workflow a5cf579e4a843a0d6300d07c7f17c8276bfc68c3. Retrait du contour avant augmenté de 5,5 à 6 mm, dégagements locaux +2 mm au lieu de +1,5 et retrait de cavité +5,5 au lieu de +5 mm ; maintien du contour bas, seuil de 1 mm et tous les contrôles A64. Aucun STL antérieur écrasé, résultat et contrôle visuel à vérifier. Pas de libération impression.


## A65 rejet et A66 — changement de méthode demandé par Guillaume

- A65 terminée, [audit](audit_a65_marge_coque/AUDIT_A65.json), même marge minimale 0,8587 mm ; pas de sélection ni nouveau STL. Arrêter la succession de corrections de blocs. Guillaume demande de partir de la coque fermée avec composants installés et d'optimiser le caisson dans l'espace effectivement disponible. Deux fentes suspectes visibles en partie basse de A62 ; ne pas les confondre avec les huit pilotes PR borgnes. A44 n'avait pas isolé la cavité principale après obturation virtuelle des ouvertures connues ; origine non identifiée, défaut de cap virtuel possible.
- [A66](auditer_a66_assemblage_ferme.py), commit b18351ae208dae9fd78ab97a4281ae40226e09ac, workflow 20e991d0e722e0f6b55d0a1d175f617df1a168a0 : diagnostic sans modification CAO. Assemblage A62/A49/A47 à positions réelles, composants et variantes de prises XVF séparées, export assemblage fermé et intérieur équipé, coupes XY à 12 hauteurs, cartographie de l'espace non occupé à l'intérieur du contour nominal avec exclusion des vis. Comparaison A42/A62 de la connexité de l'air avec bouchons virtuels, puis obturation temporaire des bandes basses pour localiser une éventuelle fuite ; ne pas considérer ces obturations comme des réparations. Reconcevoir ensuite le contour continu en fonction des coupes et des trajets, pas par ajouts successifs de blocs. Câbles et alimentation non modélisés, étanchéité physique et insertion XVF A59 non résolues. Résultat A66 à vérifier.


## A66 résultats et A67 — contour continu arrondi, priorité finition

- A66 CI 49481423851 SUCCESS, [assemblage fermé](audit_a66_assemblage_ferme/A66_ASSEMBLAGE_FERME.stl), [intérieur équipé](audit_a66_assemblage_ferme/A66_INTERIEUR_EQUIPE_SANS_COQUE.stl), [rapport](audit_a66_assemblage_ferme/AUDIT_A66.json). Zéro collision statique du caisson A62, jeu global coque 0,4875 mm (distinct de la marge de ses ajouts), ESP 0,65, HP 0,55, écran 9,0014, XVF 5,75, hypothèses prise 2,8, BME 3,75 mm. Les coupes PNG ont été consultées : Z15/20/25 interruption de la paroi basse droite dans A62, Z35–75 décrochements rectangulaires avant et supports écran réels. L'obturation virtuelle des ports et des bandes basses n'a pas isolé la cavité dans A42 ni A62 ; cause exacte non localisée, ne pas conclure sur l'étanchéité physique. Les zones vert pâle incluent aussi l'air interne au caisson, pas seulement le volume extérieur récupérable.
- Guillaume autorise une perte raisonnable de volume au profit de surfaces continues, angles arrondis et absence de blocs rectangulaires. [A67](etudier_a67_contour_organique.py), commits 1700fa9c5e217c5b9b46ba0cc34f6ba32c2ac1a2 et 8a37de1e573c498052f9df9ecf428c1c0000eb92 ; workflow 704ff2c888bf5bb838650fdf7a60e3fb3e1fe086. Repartir du STEP A42, supprimer les extensions basses A62, projeter les obstacles réels de l'assemblage à l'avant (Z9–94), jeu de projection 1,5 mm ; remplacer le profil avant par une courbe continue à transition progressive X12–27, épaules avancées 7 ou 9 mm, arrondi de contour XY R2,5. Reporter le delta nominal sur A42 sans changer socle, plans PR, perçages borgnes, joint ni arrière. Aucun objectif minimal de gain de volume. Contrôles de collision, trajets, fixations et reprise de l'audit d'étanchéité avec bouchons chevauchants ; si mécanique OK, STL étude clairement non libéré, assemblé et éclaté, même si étanchéité virtuelle encore indéterminée. Inspection esthétique nécessaire, pas de promesse d'arrondi de toutes les arêtes 3D. A59 XVF reste indépendant. Calcul lancé, résultat non vérifié.


## A67 revue visuelle et A68 — audit du montage complet sans changement de forme

- A67 contour avancé 9 mm, proxy 436,75363 ml, zéro intersection statique du caisson, 16 positions de son insertion nominale OK, huit fonds borgnes et joint préservés. Rejet sur marge ajout/coque au trajet (0,4875 mm) et test majoré PR (84,0376 mm³ par côté, à distinguer du conflit hérité et d'une éventuelle erreur de booléen). Le candidat 7 mm présente une valeur d'intersection aberrante 58217,68534 mm³ : ne pas l'utiliser. Le candidat 9 mm a été exporté pour revue visuelle seulement, [STL éclaté](audit_a67_contour_organique/VISUEL_A67_NON_VALIDE_ECLATE.stl) ; Guillaume juge la forme meilleure et demande vérification de tout le montage.
- [A68](auditer_a68_montage_global.py), commit afbf5f88a12b8d827c3b005ba6c64b83bfcfc07b, workflow f7a9d6c78d7dd5bd49054dbe3c0317cc69af5989 : reproduire strictement le candidat A67 9 mm, comparer SHA256 STL et volume proxy, exporter STEP de référence non libéré et le réimporter. Contrôler toutes paires, variantes prises XVF séparées et éléments de bord, accès écran, ESP, pose BME et HP, PR sur caisson, ensemble sur socle puis fermeture coque équipée, accès outils, joint des deux côtés, et marges aux positions échantillonnées. Comparer les intersections PR majorées de référence et candidat sur géométries entières, rejeter numériquement toute intersection excédant le volume des opérandes ; ne pas assimiler conflit hérité à validation. Refaire le contrôle de cavité avec plusieurs plans virtuels de bouchage bas. Aucun changement de forme, aucune libération impression, câbles et prise alimentation non modélisés. Résultats à vérifier après exécution.


## A68 résultat — conserver A67, points résiduels

- CI 49492920263 SUCCESS, [rapport complet](audit_a68_montage_global/AUDIT_A68.json). STL reproduit SHA256 identique A67, STEP réimporté, proxy 436,75363 ml. Matrice statique complète et deux hypothèses prises sans collision ; joint 100 % des deux côtés, accès 3 outils écran et 8 PR OK. Fermeture coque équipée, pose caisson/PR sur socle équipé, ESP, BME, écran axial, PR nominaux OK. Marge minimale nouvelle matière/coque sur trajet réimporté 2,6688 mm ; ne pas confondre avec marge globale historique 0,4875 mm.
- XVF disque : contact max 0,48165 mm³ déjà connu A59, gabarits de bord 0 et 3 : 43,595495 et 38,8944 mm³ ; deux prises principales passent individuellement. Écran par dessous non passant, utiliser trajet axial. HP testé à tort depuis dessus (collision 1544,029029 mm³), ordre A30 prévoit montage depuis dessous : vérifier trajet négatif, ne pas modifier le socle sur ce test. PR Ø54 majoré : 84,037603 mm³ identiques A42/A67 aux huit positions avec intersection, nouvelle région zéro ; autres positions erreur forme nulle à traiter explicitement, nominal OK. Étanchéité virtuelle toujours non démontrée pour A42 et A67, trois plans de bouchage. Aucune libération impression, câbles et alimentation non modélisés. Conserver la forme A67 approuvée ; traiter seulement les points résiduels après localisation.


## A69 — quatre contrôles ciblés, aucune modification du caisson

- Guillaume confirme le HP monté par dessous et les deux radiateurs passifs (appelés condensateurs dans la conversation) montés sur le caisson avant fermeture. Ne pas modifier le socle sur la base de l'essai A68 depuis dessus. Les huit fixations PR et le passage nominal sont déjà vérifiés.
- [A69](auditer_a69_points_residuels.py), commit 66ebf3bfedb5da5581c415b2afac9163bba10bfb, workflow 1b38b2ca513a924e09e6eb6dd53a69a4f2a46d2c. Reprendre STEP A67 exact issu A68 ; tester HP par dessous avec PR/caisson/BME, deux PR majorés vs A42 avec traitement explicite des intersections nulles et fonds borgnes ; étanchéité par bouchons virtuels, partitions à plusieurs hauteurs et localisation indépendante de chemin d'air voxel 0,5 mm si résolu. Comparer A42/A49 pour disque et bord XVF et essais de translations/inclinaisons rigides par hypothèse, sans toucher coque ni caisson. Aucun changement de forme et aucune libération impression ; câblage et dimensions réelles toujours à confirmer. Calcul lancé, résultats non vérifiés.


## A69 résultat — HP OK, fuite arrière localisée, XVF à résoudre

- CI 49600477535 SUCCESS, [rapport](audit_a69_points_residuels/AUDIT_A69.json). HP par dessous : 21 positions sans collision avec socle, caisson, BME et PR. PR nominaux : 17 positions par côté OK, huit fonds borgnes intacts. Gabarit Ø54 majoré : 84,037603 mm³ aux mêmes huit positions A42 et A67, zéro nouvelle région d'intersection, toutes positions calculées sans erreur. Vérifier diamètre réel, ne pas déclarer gabarit majoré passant.
- Étanchéité : cavité haute isolée par partition Z32,35 (415,18525 ml brut) mais pas Z19,5 ; voxel indépendant 0,5 mm trouve un trajet arrière X0, Y43,5 à 56, Z32–33 vers extérieur, près de la transition de logement ESP (Z32,35). Localisation diagnostique, dimensions exactes du défaut à établir par coupes STEP. Ne pas confondre avec passage câble Z68 ou trou PR. Préserver jeu ESP 0,65 mm, HP 0,55 mm et profil avant A67. XVF : disque A42 passe, A49 contact 0,48165 mm³ ; bord 0 collision héritée 43,595495 mm³, bord 3 A49 38,8944 mm³ ; aucun des 13 trajets rigides par hypothèse retenu. Les dimensions et orientation des gabarits restent à confirmer. A67 inchangé, pas de libération impression. Si « condensateurs » désigne des composants électroniques distincts des radiateurs, aucun gabarit dédié trouvé dans les audits consultés ; ne pas annoncer leur validation.


## A70 — refermer le fond du logement ESP32

- Guillaume confirme que le trou est visible dans le logement ESP32. Priorité étanchéité ; pour XVF, privilégier une insertion de travers, pas de modification de coque à ce stade. Analyse A19 : au changement de profil Z32,35 la cavité basse déborde du contour extérieur haut, sans dalle de fermeture. Reconstituer le fond à partir de la différence de profils, raccord continu aux parois existantes, épaisseurs candidates 3,2/2,4/1,8 mm sous le plan du logement. Si nécessaire seulement, traiter aussi la transition de vis arrière Z19,5. Pas de changement avant, coque, socle, positions composants.
- [Script A70](etudier_a70_etancheite_esp.py), commit 53e1c75074da320c1230574b1861f4f9dfc03030, workflow f9dcf0f6a8522a947a85c73e0488438308d14673. Critères : cavité isolée avec ouvertures fonctionnelles bouchées virtuellement, fraction air nominal isolée >=99 %, même contrôle STEP réimporté, zéro collision statique et ajout en trajectoires HP/PR/coque, jeu HP >=0,5 mm et ESP >=0,59 mm, joint et fonds borgnes intacts, volume recalculé. Export uniquement si tous les critères passent. Pas de validation physique ni libération impression. XVF laissé inchangé.


## A70 résultat — fond ESP réparé en essai, étanchéité non validée

- CI 49610821102 SUCCESS, [rapport](audit_a70_etancheite_esp/AUDIT_A70.json). Six essais géométriquement valides, zéro collision statique, joint 100 %, huit fonds borgnes intacts. Fond ESP 3,2 mm : 981,43 mm³ ajoutés, proxy net 435,82232 ml, HP 0,55 mm, ESP 0,60 mm, ajout/coque 3,5 mm. Toutes variantes, y compris deuxième transition Z19,5, échouent à isoler la cavité dans le test global. Aucune sélection/export A70. A67 reste la référence. Avant d'ajouter davantage de matière, localiser le trajet résiduel après reconstruction et vérifier séparément que les bouchons virtuels correspondent exactement aux ouvertures fonctionnelles. Ne pas conclure à une deuxième fuite physique sans localisation. XVF non modifié.

- Guillaume demande à inspecter la géométrie lui-même : export visuel séparé de l'essai A70 fond ESP 3,2 mm, non validé, sans nouvelle modification. Script `visualiser_a70_non_valide.py`, workflow a875d97e96e3eac9d25d18f1b99c4ebd6ab1b111. Contrôle de reproduction de la matière ajoutée 981,43 mm³ ; aucune libération impression.


## A71 — fermeture directe du trou visible sur la capture de Guillaume

- Capture A67 : ouverture arrière au bas du logement ESP, visible à travers le modèle. Fermer directement par une paroi plastique continue, suivant les contours arrière existants et reliée aux transitions horizontales ; épaisseur 3,2 mm, variante 2,4 mm uniquement si nécessaire. Préserver ESP, HP, coque, socle, avant A67. Script `etudier_a71_fermeture_visible.py` commit b37a37e57f2573f4eec54d6376d4372d84644875 ; workflow 4f675e4c0958a192c222e7aa348c61ed34c3c536. Export STL candidat pour inspection dès validation statique, même si étanchéité globale non démontrée, avec quatre coupes avant/après. Aucun résultat encore vérifié, aucune libération impression.


## A71 résultat — visuels disponibles, candidat non retenu

- CI 49615810172 SUCCESS, [rapport](audit_a71_fermeture_visible/AUDIT_A71.json). Paroi 3,2 mm : 435,30971 ml proxy, statique zéro, HP 0,55 et ESP 0,60 mm, joint 100 %. Passage HP/PR inchangé. Collision nouvelle matière/coque pendant fermeture max 809,47692 mm³ ; variante 2,4 mm 588,38106 mm³. Cavité non isolée aux deux épaisseurs. Aucune sélection, A67 conservée. Visuels [A71 3,2 mm](audit_a71_fermeture_visible/A71_3p2_VISUEL_NON_LIBERE_CAISSON.stl), [A70 fond seul](visuel_a70_etancheite_esp/A70_VISUEL_NON_VALIDE_CAISSON.stl) publiés pour inspection. Ne pas adopter la paroi arrière entière : identifier précisément le trou et respecter le balayage des bossages de coque.


## A72 — inspection arrière sans nouvelle géométrie

- Guillaume signale un petit orifice et deux tiges verticales de part et d'autre du logement ESP32. L'orifice Ø4 mm à X0 Z68, Y35→55 est le passage de fils prévu par A19, à confirmer sur le visuel. Les deux tiges peuvent être des restes de parois de l'encoche ESP ou des dégagements de vis A29 ; ne pas supposer leur fonction. A71 écartée. Comparaison des véritables modèles A26, A29, A67 et A70 à caméra identique, coupes arrière aux deux transitions et au droit des tiges, repérage de la réservation de vis, recherche du trajet résiduel après réparation A70. Aucun ajout ou retrait de matière supplémentaire. Script auditer_a72_diagnostic_arriere.py, commit f452cf6409b8de381340cb60d685f209d8d820dd ; CI 2e12dc1d33ff0e101299f44fe3c425664d5cad52. Résultats non encore vérifiés.


## A72 résultat et A73 correction locale

- CI 49618560851 SUCCESS : les sections A29/A67/A70 montrent deux îlots de 1,398 mm² chacun X±14,65–15,9237 Y58,1067–59,8227, Z32,5 à 75 au moins, absents comme îlots distincts en A26. Résidus du dégagement A29, non supports ESP dédiés. Trajet voxel A70 différent de A67 : sortie nominale X21 Y−40 Z10 puis vers l'avant à Z8,5 ; la fuite arrière initiale n'est plus le trajet trouvé. Le raccord inférieur avant au démarrage des extensions Z9 est suspect. Ne pas conclure à l'étanchéité globale.
- A73 : reprendre A70 exact, couper seulement les deux îlots, reconstituer le fond du raccord avant depuis la section réelle à Z10,5, épaisseur 3,2 mm à partir de Z9 avec recouvrement intérieur, conserver joint sous Z9. Contrôles de collision, montage, fonds borgnes et cavité. Script e47513fdb87382664454b703a7f22ddbb36ed277 ; CI 0baf549e9bb06d1381106793539469e11692992c. Aucun changement de coque, aucun résultat encore vérifié, aucune libération impression.

- A73 CI 49621565232 : échec à `assert valid(cleaned)` lors du retrait des tiges. La première découpe s'arrêtait à Z79,95 et pouvait laisser des fragments. Correctif 95b8707adbfd3f90c9b9220aeb13a895f5735234 : découpe complète jusqu'à Z81, diagnostic des solides, retrait des seuls fragments confinés aux enveloppes des tiges, rejet si volume retiré hors plage. Aucun changement de la correction avant ni des autres pièces. Calcul à vérifier.

- A73 CI 49623268729 SUCCESS : suppression des tiges 133,09067 mm³, solide unique valide, aucune collision statique, joint 100 %, huit fonds borgnes intacts, HP/PR insertion OK, volume proxy 435,82232 ml. La fermeture coque échoue aux offsets −16 et −24 mm (145,91324 et 131,19443 mm³). Cavité non isolée, y compris STEP réimporté. Le correctif avant ne réduit pas le recouvrement air nominal extérieur : ne pas considérer la fuite comme fermée. [STL A73 non libéré](audit_a73_nettoyage_cible/A73_CAISSON_NON_LIBERE.stl), [rapport](audit_a73_nettoyage_cible/AUDIT_A73.json). Aucune libération impression.


## A74 — contrôle assemblé demandé par Guillaume

- A73 utilisait une plaque basse virtuelle (Z3,9–5,9), deux bouchons PR et un bouchon de câble ; HP, socle et joint réels n'étaient pas assemblés dans ce test. Ne pas conclure à une fuite physique sur ce seul résultat. A74 charge le STEP A73 publié et assemble socle A47, joint A27, HP, deux PR et bouchon du câble, compare interfaces nominales et idéalisées. Localise les intersections coque aux déplacements −16/−24, sépare les ajouts arrière A70 et avant A73, exporte les zones de contact exactes en STL et PNG. Aucun changement de géométrie. Script 9438ae37d4cda0adea014dc4f64354436397d924, CI e746a23df8d1c2b90af6fbcb22ab40a0fa246909. Résultats à vérifier.

- A74 CI 49625028834 SUCCESS : collision A73 exactement au fond ESP ajouté, deux zones symétriques X abs 13,2–16,65, Y49,3938–58,0777, Z29,15–32,4 dans repère caisson. À −16 mm : 72,9566 mm³ par côté ; à −24 : 65,5972 par côté. A67 zéro à ces positions. [Zones rouges](audit_a74_assemblage_reel/CONTACT_Z16.png). Attention : décomposition booléenne front_add_mm3 =148085,54 incohérente, ne pas utiliser ce volume ; intersections directes du caisson complet et de la coque localisées indépendamment. Essais de cavité avec socle A47, joint A27, HP/PR et bouchon fil, puis joints idéalisés : graine toujours dans région extérieure. Portées en contact nominal, joint couverture 100 %. Fuite restante non localisée, aucune modification. Correction à limiter au fond ESP et à vérifier sans recréer de trou.


## A75 — correction effective des deux raccords A73

- Repart du STEP A73 publié : restauration du dégagement d'origine A29 des deux passages de vis uniquement dans le fond ESP ajouté, sans altérer la coque ni les fixations. Raccord inférieur avant construit à partir du profil A67 9 mm réel, dans les deux sens du changement de section, avec recouvrement sous Z9 ; variante de recouvrement et transition Z19,5 uniquement si nécessaire, dans le même calcul. Préserve tiges supprimées, joint, ouvertures et fixations HP/PR. Contrôles sur le solide complet (pas une différence booléenne douteuse), trajet coque, HP par dessous, PR latéraux, huit fonds borgnes et cavité assemblée (socle, joint, HP, PR et obturation câble) et bouchons virtuels, réimport STEP. Exporte le candidat conforme ou un visuel de montage clairement non validé pour l'étanchéité si aucun ne passe. Script 9ff87907655c751646695fc31eb8d15199c9756f, workflow 43b5ef1d7d5a2de2dba169d2f260f209ff5e255f. Aucun résultat de calcul encore confirmé, aucune libération impression.

- A75 CI 49628197120 SUCCESS : sélection raccord_avant, solide valide, statique zéro, fermeture 20 positions sans collision, HP 13 positions et PR 17 par côté OK, joint et huit fonds borgnes 100 %, HP 0,55 mm et ESP 0,60 mm. Cavité assemblée isolée 432,31194 ml, bouchons virtuels isolés, STEP réimporté confirmé. Export A75_CA0_NUMERIQUE_NON_LIBERE. Étanchéité physique et insertion indépendante XVF restent à vérifier.

- A76 : recherche de trajectoire XVF inclinée jusqu'à 65°, translations et redressement progressifs, deux hypothèses connecteur, vérification CAD des trajectoires trouvées. A75 et coque A49 inchangés. Script 15f78a966499d27778482882a161ced9fea20a0b, CI 0471c8b20ecafba8063618cad90a1446b0cc1919. Résultats à vérifier.

- A76 terminé SUCCESS (49630366822) : trajectoire identique pour les deux hypothèses connecteur, 201862 poses de présélection, inclinaison maximale 25° puis 20° sur l'autre axe, translation Y maximale 4 mm, aucune collision volumique aux poses CAD vérifiées. Jeu minimal pratiquement nul (contact), enveloppes connecteurs approximatives : montage physique à confirmer. Coque A49 et caisson A75 inchangés.


## 15/12/2026 — recontrôle pré-impression A49 / A47 / A75 + A76 (aucun changement de CAO)

- Lecture des rapports A47, A49, A68, A69, A75 et A76 sur la branche de travail. A75 sélection raccord_avant : zéro intersection statique des gabarits, fermeture 20 poses, HP par dessous 13 poses vs caisson (A69 21 poses sur ancien assemblage, socle inchangé), PR nominaux 17 poses de chaque côté, 8 fonds borgnes intacts, portée joint 100 %, jeu HP 0,55 mm et ESP 0,60 mm. Cavité numérique isolée 432,31194 ml, y compris réimport STEP avec joints et bouchons idéalisés. A49 écran axial 81 poses et accès 3 outils ; A47 BME insertion supérieure 14 poses, jeu sous module 2 mm. A76 deux hypothèses de connecteur, 76 poses clés chacune et intermédiaires vérifiés, pas d'intersection >0,001 mm³, tilt 25°, translation Y 4 mm, jeu minimal ~0 (appui/contact non localisé par le rapport). Le XVF doit être monté avant les autres éléments susceptibles de gêner ; son passage réel avec câbles doit être essayé.
- Contrôle indépendant des trois STL binaires réellement publiés : taille exacte du fichier conforme à son nombre de triangles ; coordonnées d'origine, arêtes fermées avec exactement deux faces, orientation cohérente, aucun triangle dégénéré et un seul composant connexe pour chacun. Coque A49 (blob 4db4a77990172e27d4c9ba7950b9e2738e8a1364) : 22 016 triangles, dimensions 132,135 × 135,857 × 103,200 mm ; socle A47 (648bcb41b209249fd931a2b708e1e69bd02b78e1) : 17 608 triangles, 132,135 × 135,857 × 17,000 mm ; caisson A75 (3dc61104ee189d8ab384c39ca869e79e5d165a65) : 22 206 triangles, 102,559 × 120,000 × 92,050 mm. Les quatre microfacettes A75 qui fusionnent à une quantification de 0,00001 mm ne sont pas dégénérées dans les coordonnées originales ; après retrait des facettes effondrées, le maillage reste fermé à cette quantification. Aucun fichier modifié.
- Contrôle par sections horizontales espacées de 0,2 mm, à mi-couche (décalage infinitésimal si intersection exacte d'un sommet) : coque 516, socle 85, caisson 460, soit 1 061 sections non vides et contours tous fermés. Ce contrôle géométrique ne remplace ni le tranchage réel ni la validation des supports, ponts, parois minces, auto-intersections éventuelles ou adhérence. Pas de G-code généré.
- Verdict : trois STL individuels cohérents et candidats à un premier prototype FDM, sous réserve de prévisualisation slicer sur l'imprimante réelle. Ne pas lancer une série ni considérer la version définitive libérée : tester en premier le passage XVF sur la coque imprimée, vérifier le diamètre réel des PR (gabarit majoré Ø54 non passant dans les audits antérieurs), câbles/connecteurs, vis réelles, étanchéité physique et accès aux supports de fabrication. Connecteur d'alimentation volontairement reporté. Aucun nouveau calcul de recherche de trajectoire, aucun changement des trois géométries, aucun changement des statuts de libération des rapports.


## A77 — alimentation USB-C intégrée

- Guillaume demande un support plastique plein à percer après réception et une ouverture USB-C dans la coque extérieure uniquement. PCB photo AliExpress 21,6 × 12,8 mm, texte contradictoire ; support 24 × 14 × 5 mm, ouverture provisoire 9,4 × 3,8 mm, réserve fils. Recherche emplacement arrière sur STEP A49 avec A75/A47 inchangés, contrôles statiques et fermeture. Script 2bb152b152a0975c0e63043373bdfd5f6fc5c7a7, CI 96eae504003ece0a54a76d84a724c64b1dea37ed. Résultat non encore vérifié ; pas de libération impression.

### Résultat A77 et étude ciblée A78 — 16/12/2026

- A77 actuel : 8 positions centrales X0, Z16 à 30, toutes évaluées et toutes en collision avec le caisson (meilleure intersection 644,53788 mm³ à Z26). Aucun STEP/STL USB-C sélectionné. Les trois fichiers A49/A75/A47 restent inchangés.
- Contrôle indépendant sur les STL publiés : au centre arrière, coque Y64,059 à 68,059 et caisson jusqu'à Y60, soit seulement 4,059 mm de jeu ; incompatible avec une carte horizontale profondeur 12,8 mm sans toucher au caisson.
- Variante A78 : USB-C vertical décalé à X+17,95, Z31, PCB 21,6 × 12,8 × 1,6, support plein sans avant-trous sur coque seule. Enveloppes présélectionnées par rayons sur maillage sur toute la hauteur du balayage vertical : marge caisson échantillonnée ≈ 0,7 mm PCB, 0,85 mm support, 6,82 mm port, 1,75 mm câble. Contrôle approché uniquement ; logement local dans la paroi nécessaire, épaisseur résiduelle et insertion de la fiche à vérifier. Port et implantation carte estimés sur photo AliExpress ; la description produit contredit les dimensions de la photo.
- Script A78 70be85ad6531247a1323bb8b1b34664f7d69d974, CI 5456c39605b0a0d449f053d393b6ce68db49331f : une implantation ciblée et un miroir uniquement en cas d'échec, vérification BRep statique, volumes balayés continus et insertion PCB. Aucune modification du caisson, du socle ou du firmware. Aucun verdict d'impression définitive avant résultat et essai réel du connecteur.

### Résultat final A78

- CI 49728163604 terminée avec succès. Première implantation X+17,95/Z31 retenue. Toutes les intersections statiques support/PCB/port/câbles vs caisson, socle, HP, PR1/2, ESP : 0 mm³. Volumes balayés continus de ces éléments contre caisson, HP et PR1/2 : 0 mm³. Insertion de la carte/port sur neuf poses : aucune collision. Coque valide, un seul solide, dimensions extérieures inchangées ; support soudé à la coque (volume d'intersection 192,972918 mm³). Exports A78 dans audit_a78_usb_c_vertical/.
- Contrôle indépendant du STL exporté (blob 0853a6366c63c226832581c157f6db7cd4fd16a8) : 22 468 triangles, taille binaire 1 123 484 octets conforme, aucun triangle à sommets identiques, aucune arête ouverte ou non-manifold, orientation cohérente. A75/A47 inchangés. Validation numérique de l'implantation USB-C uniquement ; vérifier le tranchage, la paroi résiduelle et la fiche USB-C réelle avant libération définitive. Les réserves précédentes relatives à la monte PR majorée, XVF et essais physiques demeurent.

## A79 — ventilation électronique arrière

- Guillaume valide trois fentes traversantes verticales arrondies en partie haute de l'ESP32. Coque A78 seule modifiée, X -7/0/+7, Z86, fentes 3 × 18 mm, rayon 1,5, ligaments 4 mm, aire nominale cumulée 156,206 mm². Entrée basse via ouverture ESP existante si dégagée. Caisson A75, socle A47 et intégration USB-C intacts. Pas de gain thermique chiffré sans mesure.
- Script 703cac1ab561e4ad0ae92b14f9fc1ba2f7412ef1, CI 31633c8d726c105da21b600f3e81e21ffa967d75. Vérification ciblée de matière retirée, volumes d'intersection, solidité topologique, dimensions et STL ; aucun balayage de positions. Résultat à contrôler. Pas de libération physique d'impression.

### Résultat A79

- CI 49732170572 SUCCESS, A79 sélectionnée : coque valide, solide unique, dimensions extérieures inchangées. Trois ouvertures entièrement dégagées ; matière retirée 629,036569 mm³, aucune intersection des outils avec caisson/socle/ESP. STL 23 640 triangles, 0 arête ouverte/non-manifold, 0 sommet dégénéré, orientation cohérente. A75/A47/A78 préservées, USB-C non touché. Exports dans audit_a79_ventilation/. Ventilation passive non mesurée, tranchage et essais physiques restant à faire.

## A80 — suppression ancienne ouverture arrière

- Guillaume demande de fermer proprement l'ancien passage rectangulaire horizontal (capture annotée). Origine V6 monobloc : découpe 20 × 10 mm, X0/Y65/Z39. Restaurer uniquement la paroi d'origine (profil A22 +2 mm, épaisseur nominale 4 mm) dans cette zone, sans surépaisseur ni méplat. USB-C A78 et 3 ouïes A79 conservés ; caisson A75, socle A47 intacts. La fermeture supprime cette entrée d'air basse potentielle, grilles latérales inchangées ; efficacité thermique non validée.
- Script f535f3ba537eb9a978e24c9cf5f03756e304b50d et CI 74eb1c91549806f3d989cfa627de1f8b394998cc. Comparaison exacte paroi témoin et profil, contrôle matière uniquement dans ancienne ouverture, collisions statiques et balayage continu caisson, borne géométrique passage XVF A76, maillage. Résultat à vérifier, pas de libération physique.

### Résultat A80

- CI 49733799243 SUCCESS, A80 retenue. Paroi témoin ref A49 et profil A22 en correspondance exacte ; 805,329577 mm³ restaurés exclusivement dans ancienne découpe, aucune matière manquante ni écart de volume. Zéro collision statique (caisson/socle/ESP/HP/PR) et volumes balayés contre caisson/HP/PR ; borne de séparation XVF A76 face au patch ≥10,097162 mm. Trois aérations et nouvelle prise USB-C sans matière ajoutée ; coque solide 1, bbox inchangée. STL 23 460 triangles, aucune arête ouverte/non-manifold, orientation correcte. A80 STEP/STL/éclaté dans audit_a80_arriere_ferme/. Réserves de tranchage, montage physique et refroidissement réels conservées.

## A81 — entrée d'air sous le socle

- Guillaume valide des entrées d'air basses discrètes sous le logement électronique arrière après fermeture A80. Présélection sur STL A47/A75/A80 : marge très étroite entre pied/lèvre et coque. Trois fentes oblongues ciblées, centre 7,5×1,5 mm à X0 Y63, latérales 5×1,3 mm à X±7,8 Y62,5 avec rotation ±7° ; secours 4,5×1,2 mm si nécessaire. Préserver pied, lèvre, vis, joint, BME, caisson étanche et coque A80. Air sous socle vers électronique ; efficacité thermique non mesurée.
- Script 8cb5decaf2b423c2e136d8c522324684350fc193 et CI 1075b74ce8afd11176c9ca8d9183d8bd86d42a6a. Contrôle BRep local, dégagement des fentes jusqu'à Z30, absence de coupe dans pied/lèvre, contrôle joint, vis, maillage. Résultat à vérifier ; pas de libération physique.

### Résultat A81

- CI 49734810927 SUCCESS, première variante sélectionnée : fente centrale 7,5×1,5, deux latérales 5×1,3 mm, aire totale 23,041792 mm². Aucun recouvrement gardes avec caisson/coque/joint/portée/HP, aucune matière supprimée dans pied/lèvre, garde vis intacte et débouché numérique jusqu'à Z30 ; joint 100 % avant/après. Socle valide monobloc, bbox inchangée, STL 18 652 triangles sans dégénérescence ni arête ouverte/non-manifold. A81 exports dans audit_a81_socle_ventile/. Trio actuel : coque A80, caisson A75, socle A81. Trancher et vérifier ouverture effective des fentes étroites, thermique et montage physique ; réserves antérieures conservées.

## A82 — sécurisation passage des radiateurs passifs mesurés Ø54

- Guillaume valide le passage de Ø53 à Ø55 sur les deux entrées du caisson, sans déplacement des radiateurs ni vis. Contrôle du STL A75 : rétrécissement concentrique limité à une collerette axiale de 1 mm, logement derrière déjà Ø55,2 nominal. Découpe ciblée 1,4 mm de longueur, Ø55, rayon de jeu nominal 0,5 mm. Contrôler continûment le balayage axial Ø54 et sensibilité Ø54,4, portée circulaire, 8 fonds borgnes et gardes, joint bas, volume étanche virtuel avec le socle A81, validité STL. Coque A80 et socle A81 intacts.
- Script bb74dafc8c421a7237f0380c3c1c4996279b59fe, CI 16f470d023533d60b48c7d94ee1bb9da41671185. Résultat à vérifier, pas de libération physique avant slicer et essais réels.

### Résultat A82 — passage PR sécurisé

- CI 49878502768 SUCCESS, A82 retenue : 169,646003 mm³ retirés par côté exactement dans la collerette 1 mm, dimensions extérieures inchangées. Balayage axial continu du panier Ø54 : intersection avant 84,037603 mm³ par côté, après 0 mm³ ; jeu minimal 0,5 mm ; gabarit Ø54,4, queue et bride également 0 mm³. Huit fonds borgnes conservés à 100 %, aucune atteinte à la garde des bossages, ligament pilote 3,726912 mm ; portée des deux PR et joint bas 100 % ; matrice statique 0. Réimport STEP et assemblage A81 avec joints/bouchons idéalisés : cavité isolée, volume net 432,44766 ml. STL fermé 22 194 triangles, aucune arête ouverte/non-manifold ni dégénérescence, orientation cohérente. Trio actuel A80/A82/A81, exports A82 dans audit_a82_passifs_55/. Candidat à impression après tranchage ; valider montage, câblage, débattement des PR, fit XVF/USB-C, étanchéité et thermique réels.

## 28 décembre 2026 — premier retour de montage physique A80/A81/A82 : connectique XVF3800

- Guillaume a récupéré les trois pièces imprimées et commencé le montage à blanc du XVF3800 dans la coque A80. Les deux dégagements locaux de la coque pour le **jack 3,5 mm et l’USB-C du XVF3800** sont trop étroits d’environ **1 mm chacun en largeur** (constat physique). Le retour concerne les évidements internes autour de la carte, et non le port USB-C d’alimentation arrière A78.
- **Correction à planifier avant la prochaine impression :** augmenter la largeur totale de chacun des deux dégagements d’environ 1 mm (0,5 mm de chaque côté si centrage conservé), à confirmer par mesure des zones effectivement retouchées. Préserver la hauteur/profondeur, les fixations, passages des microphones, silhouette extérieure et épaisseur résiduelle de la coque ; vérifier l’insertion du XVF réel et absence de collision avec caisson/électronique.
- Pour l’exemplaire actuel, Guillaume prévoit une retouche locale au cutter. Résultat de la retouche et montage complet encore à vérifier. **Documentation uniquement : aucun STL, STEP ou script de génération modifié ; aucune nouvelle révision libérée.**

### Retour de montage physique — assise du haut-parleur CE70PR sous le socle A81

- Constat de Guillaume lors de la présentation du HP réel par-dessous : le petit rebord/embouti circulaire du panier à proximité de la bride ne pénètre pas complètement dans l’ouverture du socle ; la bride ne peut donc pas s’asseoir correctement à plat. Le sens de montage par-dessous reste celui validé précédemment.
- **Correction à planifier avant la prochaine impression :** prévoir un chanfrein d’entrée côté inférieur du socle, ou agrandir légèrement l’ouverture si le diamètre de l’embouti le nécessite. Mesurer le diamètre extérieur et la hauteur du rebord réel du HP, ainsi que l’ouverture imprimée, avant de fixer la cote. Préférer un dégagement local si suffisant plutôt qu’un agrandissement sur toute l’épaisseur. Conserver les quatre perçages sur entraxes 55 × 55 mm, la portée plane suffisante pour le joint, la rigidité du socle et l’étanchéité du caisson. Vérifier l’assise complète sans serrage forcé, le passage du panier et le débattement de la membrane.
- Aucun STL, STEP ou script modifié à ce stade ; correction à regrouper avec les autres retours du montage réel.

### Retour de montage physique — profondeur de vissage XVF3800 dans le dessus A80

- Guillaume observe une épaisseur de matière disponible pour les vis du XVF3800 d’environ 1 mm au niveau du dessus imprimé. Profondeur utile des trois avant-trous M2 à mesurer individuellement ; distinguer la peau résiduelle au fond du trou de la longueur réelle de prise dans le bossage. Risque de traverser/marquer la face supérieure, d’arracher le filetage ou de déformer la peau FDM lors du serrage.
- **Correction à étudier avant prochaine impression :** renforcer localement les trois ancrages borgnes, en visant une longueur de prise suffisante (ordre de grandeur 3 mm à valider selon vis et matière), avec peau extérieure intacte. Si la géométrie empêche d’ajouter de la matière sans déplacer la carte, étudier des brides de maintien déportées. Préserver la position axiale du XVF, accès/alignement des quatre micros et LEDs, dégagement des connecteurs, chemin de montage, jeux caisson/carte et esthétique. Ne pas simplement augmenter la profondeur des trous à travers le dessus. Valider sur pièce imprimée et avec les vis réelles, sans serrage forcé. Aucune modification CAO pour l’instant.

- Photo du dessus imprimé : les trois appuis actuels sont des bossages très courts. Guillaume propose de remplacer les vis par **trois petites tiges/pions intégrés à la coque, traversant les trois trous existants du PCB XVF3800**. Variante à privilégier pour étude : pions de centrage avec retenue démontable (petit capuchon/clip isolant, ou bride indépendante si le diamètre ou la place excluent un clip miniature). Mesurer diamètre des trous et épaisseur du PCB ; fixer le jeu et la longueur sur coupon FDM. Conserver plan d’appui et orientation du PCB, vérifier surtout l’insertion inclinée A76 (les pions dépassants peuvent la bloquer), la tenue aux vibrations et les jeux côté caisson. Le thermorivetage rendrait le démontage destructif : non retenu comme solution de maintenance sans accord. Pas de modification CAO à ce stade.

## 29 décembre 2026 — retour de montage physique : deux ouvertures au toit du caisson A82

- Guillaume constate, photos du caisson imprimé à l'appui (vue de dessus et vue oblique), **deux ouvertures symétriques traversantes aux extrémités avant des deux ailes hautes du caisson**. Elles communiquent avec le volume acoustique sur la pièce réelle. Ce ne sont pas les passages de fixation arrière A29 ni des évents acoustiques volontaires. Défaut d'étanchéité à corriger avant la prochaine impression.
- Contrôle du STL A82 publié (blob `c435afc17701d6e5f7b29cec1b944e74ceac5715`, 22 194 triangles) par intersections verticales du maillage : dans la zone avant, par exemple X=±30,1 mm, Y=−46,1 mm, la peau du toit au-dessus de la cavité est comprise entre Z=93,8 et Z=94,0 mm, soit **0,2 mm seulement**. Des mesures voisines donnent la même épaisseur. Cette peau résiduelle trop mince est une cause probable de l'ouverture sur l'impression FDM ; la correspondance exacte de toute la zone avec les trous réels et le comportement du slicer restent à contrôler. L'audit A82 d'isolement numérique (432,44766 ml) et le maillage fermé ne constituent pas une preuve d'étanchéité de la pièce imprimée.
- **Correction prochaine révision :** reconstruire les deux zones de toiture des ailes avec une épaisseur utile cible de 3 à 3,5 mm, de préférence par ajout de matière côté intérieur, sans modifier le gabarit externe ni gêner l'emboîtement de la coque, l'écran, le XVF3800, les radiateurs passifs ou les fixations. Contrôler aussi les raccords et l'épaisseur minimale locale de l'ensemble du toit (pas seulement quelques points), la continuité avec les parois, le volume net, les jeux statiques et les trajectoires d'assemblage. Vérifier la fermeture effective dans la prévisualisation couche par couche du slicer, puis physiquement après montage des joints et du HP/PR.
- **Prototype actuel :** Guillaume prévoit d'obturer les deux trous avec une petite pièce de plastique rigide et du silicone, sans obstruer les dégagements fonctionnels ni dépasser dans les zones d'emboîtement. Vérifier l'étanchéité après durcissement. Aucun STL, STEP ou script modifié ; aucune nouvelle révision libérée. Documentation à intégrer aux autres retours du montage réel.

### Retour de montage physique — maintien de l'ESP32 dans le logement arrière

- Guillaume signale l'absence de maintien satisfaisant de la carte ESP32 dans son logement. Sur le prototype actuel, il envisage deux trous en partie haute du caisson. Ne percer qu'une zone pleine extérieure dont l'épaisseur et la séparation avec la cavité acoustique sont confirmées ; ne pas traverser la paroi acoustique. Sinon préférer une fixation sur la coque ou un support adhésif isolant adapté, démontable et stable.
- **Correction à étudier avant la prochaine impression :** deux petites pattes/oreilles intégrées avec passage pour collier de serrage, ou dispositif de retenue démontable adapté à la carte réelle. Préserver la position et le jeu de la carte, l'accès aux prises, l'antenne, les composants, la ventilation et l'insertion de la coque ; éviter tout effort sur les soudures et toute nouvelle fuite acoustique. Vérifier les dimensions et la tenue de la solution sur pièce imprimée. Aucun changement de CAO à ce stade.

### Retour de montage physique — interférence des radiateurs passifs pendant insertion du caisson dans la coque A80

- Les ND65-PR sont montés sur l'A82 (quatre fixations par radiateur). Guillaume constate avec le caisson équipé que la membrane touche des saillies internes de la coque au cours de l'insertion. La photo montre notamment une patte/bossage latéral de fixation près de la zone de passage du radiateur ; identifier précisément les saillies en cause et mesurer la retouche nécessaire. Ne pas confondre ce problème de trajectoire d'assemblage réelle avec le passage axial du panier Ø54 dans le caisson (corrigé en A82).
- **Prototype actuel :** Guillaume prévoit une retouche locale des bossages gênants. Préserver la matière autour des fixations et éviter tout contact abrasif avec la membrane. Démonter/protéger les radiateurs avant usinage et retirer les copeaux.
- **Correction prochaine impression :** étudier un raccourcissement ou chanfrein des saillies sur le trajet d'insertion (ou une implantation alternative préservant la fixation si nécessaire). Recontrôler le chemin complet du caisson équipé des deux radiateurs réels, leurs brides, joints, têtes de vis et enveloppes de membrane, y compris les tolérances FDM ; contrôler en position finale le débattement des membranes par rapport aux bossages et aux grilles. Préserver la tenue mécanique de la coque/socle, l'accès aux vis et l'étanchéité acoustique. Ne pas déduire d'un montage statique sans collision que la trajectoire est libre. Aucun STL, STEP ou script modifié.
- **Précision après emboîtement réel :** Guillaume a réussi à insérer le caisson équipé en appuyant légèrement sur les membranes des radiateurs passifs. Une fois en position finale, il ne constate plus de contact au repos. Le défaut concerne donc principalement le trajet de montage/démontage, avec risque de détérioration des membranes. La prochaine révision doit permettre l'insertion sans appui sur celles-ci, tout en préservant les fixations. Le dégagement dynamique complet en fonctionnement reste à vérifier ; le constat au repos ne le certifie pas. Aucune retouche des bossages confirmée ni modification CAO.

### Retour de montage physique — anciens bossages latéraux d'écran dans la coque A80

- Guillaume identifie deux petits bossages cylindriques de part et d'autre du support en Y de l'écran sur la coque imprimée. Ils correspondent aux anciens ancrages d'écran hérités de la conception V6, conservés lors de l'intégration A46 puis du renfort en Y A49 (voir `etudier_a46_ecran_integre.py` et journal A46). Ils ne sont plus les points de vissage directs du module Waveshare, fixé sur les trois points M2 du Y. Ne pas les confondre avec les colonnettes de fixation du socle.
- **Prochaine révision :** étudier la suppression ou réduction de ces deux bossages obsolètes pour libérer de l'espace. Vérifier préalablement qu'ils n'apportent pas d'ancrage structurel au Y ni à la façade ; conserver le support actuel, ses trois fixations M2, la rigidité, la portée du verre, les dégagements de l'écran et la trajectoire d'insertion. Contrôler le montage de l'écran réel avant décision définitive. Aucun fichier CAO ni STL modifié.

## 2 janvier 2027 — retour de montage physique : intégration affleurante de l'écran Waveshare dans la coque A80

- **Constat de Guillaume sur la pièce imprimée, écran monté et vissé sur les trois points du support en Y :** le jeu annulaire visible autour de la vitre est trop grand et celle-ci est trop en retrait de la surface extérieure. La photo de face montre le contour blanc visible ; la photo intérieure confirme le montage par le support en Y. Aucun défaut fonctionnel de l'affichage n'est établi par ce constat.
- **Demande pour la prochaine impression :** écran visuellement intégré, centré, avec un jeu périphérique minimal compatible avec l'impression FDM et la vitre arrivant à ras de la façade au droit de son contour (ni en retrait marqué, ni saillante). Conserver le même écran et le gabarit extérieur de KIMIA. Relever au pied à coulisse le diamètre réel de la vitre, celui du logement imprimé et le retrait axial actuel (valeurs non mesurées à ce stade). Réduire le diamètre du logement selon ces relevés (jeu radial indicatif 0,2 à 0,3 mm à valider sur coupon imprimé) et ajuster la feuillure et/ou les appuis du support en Y pour obtenir l'affleurement, sans contrainte sur la dalle. Contrôler les trois fixations M2, la nappe et les connecteurs, la tenue mécanique, la rigidité de façade ainsi que les dégagements avec le XVF3800 et le caisson lors du montage/démontage.
- **Prototype actuel :** conserver l'écran monté et poursuivre les essais ; pas de réimpression pour ce défaut esthétique. Documentation uniquement : aucun STL, STEP ou script de génération modifié, aucune nouvelle révision libérée.
