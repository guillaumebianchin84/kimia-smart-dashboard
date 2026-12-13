# KIMIA V7 Audio Premium — relevé réel et validation avant impression

**Statut au 13/12/2026 : composants reçus et première campagne de cotes physiques effectuée ; révision CAO mécanique et essais d'assemblage encore nécessaires. Ne pas lancer l'impression de la coque définitive.**
Fiche de travail du 28 novembre 2026. Aucune cote physique n'a encore été relevée dans cette fiche.

## 1. Révision de départ et règles de protection

- Base : **A2 dessus lisse monobloc sans plexiglas**, dérivée de l'A1 audio. Ne pas repartir de V6, ni du premier A1.
- [Générateur A2](generer_kimia_v7_audio_a2_top.py) ; [A1 audio conservé](generer_kimia_v7_audio_a1.py) ; [rapport A2 effectivement publié](preview_3d_a2_top/AUDIT_A2_TOP.json) ; [STL A2](preview_3d_a2_top/).
- Rapport A2 vérifié : 4 solides valides, 23 tests de recouvrement + 2 tests toit/électronique à 0 mm³, 96 positions d'insertion (pas de 1 mm) à 0 mm³. Volume net théorique 376,14 ml ; brut 620,58 ml. Encombrement théorique 132,135 × 133,857 × 117 mm avec pieds.
- Ce résultat ne valide que les enveloppes modélisées, pas les vis, connecteurs, pièces physiques, étanchéité, passage des micros ou résistance du toit.
- Ne pas modifier main, la V6, les générateurs A1/A2, leurs STL ou le firmware. Créer une nouvelle révision mécanique A3 et un dossier d'exports distinct à partir d'A2. Garder PR #40 en brouillon jusqu'à accord explicite. Aucun agrandissement extérieur ni changement de principe audio sans accord.
- Distinguer **mesuré**, **plan constructeur**, **hypothèse**, **à mesurer**. Les cases vides ne sont pas des zéros. Conserver source, photo et date des mesures. Si une cote contredit le modèle, corriger la CAO et refaire les essais ; ne jamais désactiver un contrôle pour obtenir un résultat vert.

## 2. Mode opératoire de relevé

Pied à coulisse, balance au dixième de gramme si disponible, règle, photos bien de face et de profil. Mesurer sans appuyer sur les membranes ou les micros ; pièces hors tension. Vérifier deux fois les cotes critiques. Toutes les longueurs en mm, masses en g. Photographier la référence exacte et la révision PCB.

Pour les PCB, photographier une face avec repères X/Y (origine clairement indiquée sur la photo ; pour le XVF, centre du disque, axe +Y vers USB-C, +X à droite en vue côté LED). Relever les coordonnées des centres des trous sur cette même vue. Pour trois trous, fournir aussi les trois distances centre-centre A-B, B-C et C-A pour contrôler la géométrie. Pour deux trous identiques, distance extérieure moins diamètre = entraxe. Si photo de la face opposée, signaler le miroir ; ne pas inverser les coordonnées au hasard. Pour les transducteurs, prendre Z=0 sur la face de joint de la bride et relever séparément les saillies intérieure et extérieure.

## 2 bis. Plans constructeur reçus le 05/12/2026

Sources fournies par Guillaume : `285-175--dayton-audio-ce70pr-4-specification-sheet.pdf` et `290-205--dayton-audio-nd65-pr 2-1-2-inch-aluminum-cone-passive-radiator-specifications.pdf`, une page chacune. Les valeurs suivantes sont des **cotes constructeur**, pas des relevés physiques. Ne pas modifier A1/A2/A3 design ni valider l'impression sur cette seule base.

| Paramètre | CE70PR-4 | ND65-PR |
|---|---|---|
| Bride | 70,0 ±0,3 mm carrée, coins R7 | 64 × 64 mm |
| Fixations | 4 trous Ø4,2 ±0,2 mm, cercle Ø79,0 ±0,2 mm indiqué sur le dessin | 4 trous Ø4,2 mm ; cote 66 mm indiquée sur la vue de face, implantation exacte à confirmer au pied à coulisse |
| Corps | Ø63,8 ±0,3 mm ; aimant Ø60,0 ±1,2 mm | cote 52 mm sur la vue latérale |
| Hauteur | 42,7 ±0,5 mm totale ; autres cotes axiales 41,2 ±0,3 et 38,6 ±0,3 mm | 25 mm totale et 20 mm depuis le plan de bride selon dessin ; masse, tige et écrou réels à vérifier |
| Cosses | 187# (+), 110# (-) | sans alimentation |
| Fs | 109 Hz | 73 Hz sans masse ajoutée |
| Sd | 24,6 cm² | 15,6 cm² chacun |
| Xmax | 4 mm | 5 mm (10 mm crête à crête) |
| Mms / Cms | 3,5 g / 0,61 mm/N | 3,2 g / 1,45 mm/N sans masse ajoutée |
| Vas | 0,523 L | 0,5 L |
| Autres | 4 Ω, Re 3,13 Ω, Qts 0,63, BL 3,11 Tm, 20 W AES, 85–13 000 Hz utilisables constructeur | Qms 2,69 ; Rms 0,56 kg/s |

Points à vérifier : ouverture HP avec tolérance de fabrication, position et saillie des cosses avec fils branchés, entraxes réels des deux radiateurs, épaisseurs de bride, tige et masses montées, réserve de débattement. Xmax n'est pas une cote de butée mécanique. Ne pas réduire la réserve arrière CAO de 48 mm sur la seule foi de la cote 25 mm du plan. Relever les jeux des trois grilles avec les pièces réelles. Prévoir un absorbant polyester intérieur mince et localisé, du butyle/aluminium extérieur sur les parois vibrantes si l'espace le permet, et des joints EPDM étanches ; mesurer les épaisseurs réelles et comptabiliser leur encombrement avant recalcul du volume acoustique. Ne pas remplir le caisson ni obstruer les membranes.

## 3. Fiche audio — Dayton CE70PR-4 (1 pièce)

| Mesure | Référence CAO actuelle (hypothèse) | Relevé réel |
|---|---|---|
| Référence / impédance inscrite | CE70PR-4 / 4 Ω | |
| Bride largeur × longueur, rayon des coins | 70 × 70, rayon 7 | |
| Ouverture utile / profil du panier à chaque profondeur | Ø63,8 découpe prévue | |
| Nombre, diamètre et coordonnées des trous | 4 ; PCD79 à confirmer | |
| Entraxes X/Y et diagonales | à mesurer | |
| Épaisseur bride, plan de joint et joint libre/comprimé | à mesurer | |
| Profondeur arrière maximale depuis face de joint | enveloppe actuelle jusqu'à z44 (repère CAO, pas mesure) | |
| Diamètre/profil aimant et panier | enveloppes Ø66 / Ø62 | |
| Saillie avant (suspension et membrane au repos) | à mesurer | |
| Encombrement de débattement avant/arrière (plan constructeur) | Xmax nominal ±4, à distinguer du débattement mécanique max | |
| Position et dimensions des bornes, cosses/fil branchés | à mesurer | |
| Vis retenues, longueur utile et accès tournevis | à définir | |

Photos : face avant, arrière, profil avec pied à coulisse, détail bornes. Vérifier dégagement vers la table avec pieds de 10 mm, fixation étanche, pas de contact au débattement. Ne pas pousser le cône pour chercher sa course maximale.

## 4. Fiche audio — Dayton ND65-PR (2 pièces)

Relever les deux exemplaires, noter toute différence ; les masses et l'accord devront rester symétriques.

| Mesure | Hypothèse CAO | PR gauche | PR droit |
|---|---|---|---|
| Référence exacte | ND65-PR | | |
| Bride largeur × longueur / coins | 64 × 64 | | |
| Diamètre/profil de découpe | Ø52 | | |
| Nombre, diamètre et coordonnées des trous | non figés | | |
| Entraxes X/Y, diagonales | à mesurer | | |
| Épaisseur bride et joint libre/comprimé | à mesurer | | |
| Profondeur panier depuis face de joint | 22 (enveloppe provisoire) | | |
| Diamètre maximal panier | Ø54 (enveloppe) | | |
| Profondeur arrière réelle au repos avec tige, écrou et masses | à mesurer | | |
| Enveloppe arrière avec course maximale et masse de réglage | 48 mm maximum provisoire dans A2 | | |
| Saillie avant au repos / réserve au débattement | course modélisée ±5 ; vérifier limite réelle | | |
| Diamètre et longueur tige, filetage, écrou | à mesurer | | |
| Masse des rondelles fournies, masse totale ajoutable et épaisseur | à peser si possible | | |
| Vis et accès de vissage | à définir | | |

Photos : face, arrière et profil, détail tige/masses. Ne pas supposer que la profondeur catalogue correspond à la course disponible. Vérifier avec masses montées et réserve de sécurité ; ne pas forcer les membranes. Mesurer l'accord par réponse/impédance après montage et ajuster les deux masses ensemble. La cible de 95 Hz est indicative, non garantie.

## 5. XVF3800 — intégration sous toit sans plexiglas

| Mesure (repère photo défini §2) | Relevé réel |
|---|---|
| Révision PCB, diamètre extérieur, épaisseur | |
| Fixation A : X, Y, Ø trou, surface libre autour | |
| Fixation B : X, Y, Ø trou, surface libre autour | |
| Fixation C : X, Y, Ø trou, surface libre autour | |
| Distances A-B / B-C / C-A centre-centre | |
| Micro 1 : X/Y de l'orifice acoustique et face concernée | |
| Micro 2 : idem | |
| Micro 3 : idem | |
| Micro 4 : idem | |
| Hauteur et largeur de chaque zone micro / joint possible | |
| Position et hauteur LED : rayon, zone occupée | |
| Hauteur maximale composants face LED et face arrière, emplacement | |
| USB-C : position et encombrement prise branchée | |
| Nappe / autres connecteurs : positions, hauteur et rayon de courbure | |
| Vis de fixation et longueur admissible sans toucher PCB/toit | |

Photos : dessus, dessous, profil, prises branchées. Les 3 accroches internes doivent correspondre aux vrais trous, permettre une dépose par dessous, éviter les composants et ne laisser aucune tête de vis visible sur le toit. 4 passages micro courts, étanches entre carte et toit, sans mettre les micros en communication avec le caisson ou obstruer les orifices. Toit A2 : 0,8 mm zone LED, 1,2 mm centre, à confirmer sur coupons 0,6/0,8/1,0/1,2 mm (diffusion, rigidité, impression sans défaut). Aucun plexiglas.

## 6. Électronique, câbles et accessoires

| Pièce | Mesures à relever | Relevé réel |
|---|---|---|
| ESP32-S3 N16R8 | L × l × e PCB ; hauteur totale deux faces ; trous ; borniers L/l/h ; position USB-C ; prises et fils branchés, accès retrait | |
| Waveshare rond 1,85 pouces | Ø verre/PCB ; épaisseur ; profondeur totale avec prises ; 3 inserts M2 et coordonnées ; sortie de nappe ; longueur vis admissible | |
| BME280 | L × l × e, hauteur composants, trous, connecteur branché, surface sensible et ouverture air | |
| Rallonge USB-C / alimentation | corps de prise, découpe, bride/vis, longueur intérieure branchée et courbure, maintien mécanique | |
| Câbles audio / écran / I²C | Ø ou section, connecteurs, longueur et chemin réel ; passage étanche audio ; réserve pour montage/démontage | |
| Visserie, inserts, joints | références, diamètres, longueurs, diamètre extérieur des têtes, outil, compression de joint, épaisseur après serrage | |

ESP démontable, accès USB sans couper de fils. BME ventilé vers l'extérieur et séparé des sources de chaleur et des vibrations, pas dans le volume acoustique. Vérifier la dépose de chaque pièce ; noter les dépendances de démontage réelles plutôt que promettre un accès indépendant non vérifié.

## 7. Critères bloquants avant export final

- [ ] Toutes les cotes critiques réelles et leur provenance renseignées ; références et révisions identifiées.
- [ ] Nouvelle A3 paramétrée ; A1/A2 et V6 conservées ; comparaison des dimensions externes.
- [ ] Modèles détaillés des transducteurs, membranes aux extrêmes, masses, vis, joints, supports, connecteurs branchés et câbles. Vérifier à la fois collision et jeu minimal ; définir les jeux selon les coupons et la précision de l'imprimante (pas simplement zéro intersection).
- [ ] Fixations des trois membranes étanches, surfaces d'appui planes, vis accessibles, longueur sans contact avec membrane/PCB ; pas de fuite par vis ou traversée de fil.
- [ ] Contrôle des ouvertures réelles : HP dans socle, paniers PR dans leurs découpes, grilles et pieds à débattement maximal. L'A2 ne vérifie pas toutes ces interfaces.
- [ ] Trois accroches XVF et quatre conduits micro conformes au PCB réel, toiture imprimable et LED visibles.
- [ ] ESP, BME, écran, alimentation et câbles installables/remplaçables ; BME isolé thermiquement.
- [ ] Chaque pièce imprimée valide, un seul solide si attendu, épaisseurs minimales, export STL fermé et échelle mm.
- [ ] Collisions non intentionnelles nulles ; contacts fonctionnels (joint, clips) explicitement documentés. Vérifier les marges, pas seulement le volume de recouvrement.
- [ ] Simulation d'insertion et de retrait de chaque sous-ensemble avec vis, câbles et outil, contrôle fin des passages critiques ; les 96 positions A2 ne sont pas une preuve de balayage continu.
- [ ] Volume d'air net recalculé après composants/supports/joints ; plan de mesure d'étanchéité, fréquence d'accord et réponse acoustique.
- [ ] Vérifier le sens d'impression, supports, pontage du toit, tolérances, rigidité des grilles et stabilité des pieds ; imprimer d'abord petits gabarits de perçage, inserts, clips et coupons LED.
- [ ] Publier STL/STEP A3, assemblage, vue éclatée, nomenclature, ordre de montage, photos/cotes et audit JSON ; lien GitHub direct aux STL.
- [ ] Accord de Guillaume avant impression du boîtier complet ; montage à blanc puis contrôle réel. Ce n'est qu'après montage et tests que la V7 pourra être déclarée validée physiquement.

## 8. Évolutions A3 demandées le 05/12/2026

Reprendre l'intégration globale des composants sur la base de l'A2 après relevé physique. Ne pas considérer les réserves actuelles comme des volumes définitivement perdus.

### Alimentation arrière
- Intégrer une prise d'alimentation fixe et démontable à l'arrière de la coque, affleurante si possible. Type (USB-C ou autre), tension, courant admissible et référence exacte à confirmer avec l'alimentation existante.
- Modéliser bride/écrou/vis, connecteur intérieur ET fiche extérieure branchée, rayon de courbure, maintien mécanique et passage de câble. Ne pas transmettre les efforts d'insertion aux PCB ; conserver l'accès maintenance.
- Garder le raccordement hors du volume acoustique ; ne pas créer de fuite, ni gêner l'insertion du caisson, les pieds ou l'électronique.

### Maximiser le volume acoustique utile
- Explorer l'espace disponible à l'avant (autour du support écran et de ses câbles, sans recouvrement ni obstruction de montage) et au-dessus (autour de l'ESP, du XVF et de ses connecteurs, en conservant accès et isolation des microphones).
- Favoriser un caisson unique étanche à géométrie adaptée ; vérifier la communication interne des extensions, les sections de passage, les épaisseurs de paroi et la rigidité. Ne pas confondre volume brut avec volume d'air net.
- Comparer volume net A2 estimé 376,14 ml et candidats A3 après retrait des volumes déplacés réels, joints et accessoires. Retenir la meilleure solution compatible avec montage, maintenance, rigidité et acoustique ; aucune hausse de dimensions extérieures sans accord.
- Recalculer l'accord des deux ND65-PR pour le volume retenu, puis mesurer l'accord réel ; ne pas conserver aveuglément les masses calculées pour l'A2.

### Grille inférieure de protection du CE70PR-4
- Ajouter une grille sous le haut-parleur actif, intégrée au socle ou démontable selon la meilleure solution mécanique. Aucune membrane exposée sans protection.
- Vérifier le débattement vers le bas, les marges avec la grille, la visserie et la table, la section libre cumulée des ouvertures et de l'évacuation périphérique sous les pieds. Viser une section libre au moins comparable à Sd du haut-parleur (24,6 cm² nominal) si réalisable, et limiter les bruits d'air ; valider acoustiquement.
- Préserver l'étanchéité de la bride du HP ; la grille protège l'avant, elle ne doit pas ouvrir le caisson vers l'extérieur par l'arrière.
- Contrôler rigidité, absence de vibrations parasites, accessibilité et démontage, et conserver les pieds de 10 mm sauf accord contraire.

### Design commun des trois ouvertures — nid d'abeille (choix utilisateur)
- Remplacer les fentes latérales A2 par deux ouvertures hexagonales en nid d'abeille, symétriques et centrées sur les deux ND65-PR. Appliquer le même motif sous le CE70PR-4. Motif intégré à la coque sur les côtés et au socle dessous, sans grille rapportée visible de préférence.
- Conserver une couronne périphérique rigide et une finition extérieure régulière. Parois d'alvéoles 1,5 à 2 mm comme point de départ uniquement ; dimensionner le pas, la profondeur, les rayons et la section libre suivant les mesures réelles et les contraintes FDM. Harmoniser le motif sur les trois faces, sans imposer des dimensions identiques si l'acoustique ou l'impression exigent une adaptation.
- Calculer la section libre réelle de chaque ouverture après troncature du motif et vérifier le trajet d'air jusqu'à l'extérieur. Viser une section au moins comparable à la surface rayonnante nominale de chaque transducteur (15,6 cm² par ND65-PR, 24,6 cm² pour CE70PR-4) si possible ; vérifier les pertes et bruits d'écoulement en essai réel.
- Vérifier le débattement maximal des membranes, les jeux de fabrication, la rigidité des alvéoles, le passage du caisson avec les deux radiateurs montés et l'impression des ouvertures latérales sans supports piégés. Pas de modification A2 ni de validation finale avant relevé réel.

### Façade : recentrage vertical de l'écran (choix utilisateur)
- Étudier le centrage par rapport à la hauteur visible hors pieds : z=53,5 mm sur l'enveloppe actuelle (0 à 107 mm), contre z=51 mm dans A2.
- Préserver diamètre, vitrage et centrage horizontal ; déplacer ouverture, bossages, bague et enveloppe écran ensemble. Vérifier l'aspect de face, le passage du caisson et les connecteurs réels.
- Variante préliminaire séparée : [générateur A3 design](generer_kimia_v7_audio_a3_design.py). Nid d'abeille latéral et maquette de grille basse non fixée, pas de validation physique. Les volumes, prise arrière et fixations finales restent à étudier après relevé.

### Assemblage coque monobloc / socle inférieur — choix corrigé par Guillaume le 05/12/2026
- Rainure périphérique au ras du bord du socle, entièrement dans l'enveloppe extérieure actuelle. Socle et coque affleurants, même profil XY, aucun rebord débordant ni élargissement. Étudier une feuillure intérieure avec languette complémentaire sous la coque, ou une rainure étroite dans sa zone d'appui, sans fragiliser le bord extérieur. Distinguer ce centrage de la lèvre existante du caisson acoustique.
- Profondeur 1,5 à 2 mm et jeu latéral 0,2 à 0,3 mm par côté comme hypothèses de départ seulement ; adapter à l'épaisseur réelle de la coque et du socle, avec coupon de tolérance. Préserver une portée plane et une épaisseur suffisante au fond de la rainure. Ne pas élargir le socle pour faire passer l'emboîtement.
- Retenir **une seule vis supplémentaire par côté, six vis au total** (quatre existantes + deux latérales), disposées symétriquement. Vis directement dans des avant-trous de bossages imprimés, sans inserts laiton. Choisir une vis adaptée au plastique, vérifier le diamètre d'avant-trou et la longueur engagée par essai sur coupon ; dimensionner le bossage contre la fissuration et éviter le serrage excessif. Têtes accessibles par dessous, invisibles des faces visibles.
- Contrôler les nouvelles fixations et leur accès outil hors volume acoustique, hors débattement des radiateurs, HP, grilles, câbles et pieds. Préserver le montage et démontage du monobloc par dessous.
- Joint souple EPDM très fin à étudier seulement si nécessaire pour les vibrations de contact ; ne pas créer de désaffleurement ni compromettre l'étanchéité indépendante du caisson. CAO A1/A2/A3 design inchangée jusqu'à relevé et validation mécanique.

### Fixation indépendante du caisson acoustique sur le socle
- Audit du générateur A1 réutilisé par A3 design : le caisson possède uniquement une lèvre de centrage périphérique sur le socle (hauteur 2 mm, jeu nominal 0,5 mm). Aucune vis dédiée ne solidarise actuellement le caisson au socle. Le montage n'est donc pas finalisé.
- Étudier quatre oreilles ou bossages de vissage extérieurs à la chambre, répartis autour de sa portée basse, vis adaptées au plastique depuis le dessous du socle, sans déboucher dans le volume acoustique. Nombre et positions provisoires, à optimiser après relevés physiques, selon place et répartition de compression du joint. Fixation indépendante des six vis de la carrosserie ; pas de maintien par simple coincement de la coque.
- Joint continu en EPDM à cellules fermées ou silicone adapté entre caisson et socle, sur une portée plane, avec compression contrôlée selon le matériau choisi. Distinguer ce joint d'étanchéité acoustique du joint éventuel de carrosserie. Éviter les contacts parasites caisson/coque ; le socle restera une voie de transmission mécanique à vérifier en essai.
- Vérifier épaisseur et rigidité des oreilles/bossages, résistance à la fissuration, accès aux têtes, longueur des vis, retrait du caisson, absence de conflit avec HP, radiateurs, pieds, rainure périphérique, six vis de coque et cheminements. Conserver le volume utile, aucun perçage non étanche dans le caisson. CAO inchangée avant dimensionnement réel.

Critères supplémentaires bloquants :
- [ ] Prise arrière intégrée et testée avec ses deux connecteurs branchés.
- [ ] Rainure périphérique de centrage coque/socle, nouvelles fixations latérales, jeux, serrage, outil et montage/démontage validés ; pas de conflit avec le caisson et les membranes.
- [ ] Fixation indépendante du caisson sur socle, joint continu comprimé, étanchéité et démontage vérifiés ; aucune fixation débouchant dans la chambre.
- [ ] Écran centré visuellement en hauteur, fixation et passage des câbles validés avec le caisson final.
- [ ] Comparatif des volumes A3 avant/arrière/haut, choix motivé, volume net et accord recalculés.
- [ ] Trois ouvertures nid d'abeille (dessous et deux côtés), section libre calculée pour chacune, débattement maximal, dégagement sous socle et montage validés.

## 9. Suivi

| Étape | État |
|---|---|
| A2 dessus lisse et audit CAO théorique | Validé sur les enveloppes |
| Achat CE70PR-4 et 2 ND65-PR | Commandé, déclaré par Guillaume |
| Réception CE70PR-4 et 2 ND65-PR | Reçus le 05/12/2026, déclaré par Guillaume |
| Relevé des cotes réelles | Première campagne effectuée le 13/12/2026 ; compléments ciblés encore nécessaires |
| A3 intégration réelle | Audit initial des hypothèses effectué ; nouveau modèle mécanique détaillé à réaliser |
| Tests de montage et impression | À faire |
| Étanchéité, accord, réponse, AEC et écoute comparative | À faire |

Ne pas fusionner automatiquement la branche ; les STL de prévisualisation ne constituent pas une autorisation d'impression définitive.

## 10. Mesures physiques reçues le 13/12/2026 et confrontation A3

**Provenance :** mesures directes au pied à coulisse par Guillaume sur les composants physiques, photographies échangées pendant la campagne du 13 décembre 2026. Relevé préalablement consigné sur `main` dans [PLAN_MONTAGE_V6.md](../v6/PLAN_MONTAGE_V6.md), section « Campagne de mesures réelles ». Ces données **ne signifient pas** que les deux exemplaires de ND65-PR ont été individuellement identifiés et contrôlés. Les valeurs sont réelles lorsqu'indiquées « mesuré » ; les jeux de débattement et volumes « hypothèse » restent à vérifier.

### 10.1 Dayton CE70PR-4 — HP actif (mesuré)
- Platine de montage **70 × 70 mm**, quatre trous **Ø4 mm**.
- **Entraxes X/Y mesurés : 55 × 55 mm**, soit **PCD calculé 77,78 mm** si les trous sont disposés sur un carré centré. **CONFLIT à résoudre** : modèle A1/A2/A3 `HP_PCD=79` mm et ancien plan fabricant indiquant Ø79. Ne pas imprimer les trous avec Ø79 sans levée de doute ; vérifier la géométrie sur la pièce.
- Saladier / partie circulaire **Ø69 mm**, aimant **Ø59 mm**.
- Profondeur totale **42,5 mm** mesurée de la **face avant de la platine** jusqu'à l'arrière de l'aimant ; platine épaisseur **1 mm**.
- Le générateur A1 utilise une ouverture de socle Ø63,8 mm et un gabarit HP simplifié Ø66 / Ø62. **Ø69 réel > Ø63,8 de 5,2 mm en diamètre** si la partie Ø69 doit franchir l'ouverture : clarifier à quelle hauteur se trouve cette section Ø69 avant de modifier la découpe. Cosses, saillie avant/membrane et joint restent à contrôler.

### 10.2 Dayton ND65-PR — radiateur passif (mesuré sur l'exemplaire présenté)
- Bride arrondie, maximum extérieur **64 mm**, environ **62 mm aux extrémités** (forme non strictement carrée).
- Quatre trous **Ø4 mm**, entraxes **46 × 46 mm** annoncés, diagonale calculée **65,05 mm** ; à comparer au dessin constructeur ancien « Ø66 », sans confondre l'enveloppe et le perçage.
- Panier **Ø54 mm**, profondeur totale **38 mm au repos avec masse(s), vis et écrou montés**. Épaisseur bride **1 mm**.
- L'enveloppe conservatrice A2 de **48 mm pour masse et excursion** reste en place pour l'instant : 38 mm au repos ne prouve pas la profondeur maximale en mouvement, ni l'encombrement axial depuis le plan de joint. Les deux radiateurs devront être vérifiés individuellement.
- Les trous des brides et les appuis de joints ne sont **pas modélisés** dans A3. Vérifier également l'outil de vissage et la course des membranes derrière les alvéoles.

### 10.3 ReSpeaker XVF3800 (mesuré sur ancien module)
- PCB rond **Ø100,5 mm**, épaisseur **1,1 mm** ; trois trous alternatifs de **Ø2 mm**, triangle **62 / 62 / 42 mm**.
- Port USB-C et prise jack dépassent chacun d'environ **4 mm** du contour du PCB ; deux boutons de **2 mm**. Jack décalé de **17 mm** à gauche de l'axe du trou de référence aligné avec USB-C selon la vue relevée.
- LED en saillie **1 mm** côté supérieur ; connexions de la face inférieure **jusqu'à ~15 mm**, estimation non encore mesurée.
- Quatre microphones ; une distance de **65 mm** rapportée entre microphones, **coordonnées XY individuelles non encore relevées**.
- L'A2/A3 comporte un **toit blanc monobloc sans plexiglas** (0,8 mm zone LED, 1,2 mm au centre), et non la feuillure plexiglas de la V6 ; conserver cette décision V7. Aucun perçage micro définitif et aucune fixation trois trous n'ont encore été modélisés. Les anciens clips de la V6 ne constituent pas une validation des trous Ø2. Vérifier possibilité de fixer sans abîmer pistes/micros.
- **Risque d'empilement :** le modèle A1 `envelopes()` représente le XVF par un simple disque de 1,6 mm et n'intègre pas les connecteurs descendants ; le test ESP/XVF à 0 mm³ ne valide pas les prises réelles.

### 10.4 ESP32-S3 et adaptateur (mesuré)
- Carte ESP32-S3 N16R8 : PCB **64 × 28 mm** ; hauteur **13 mm jusqu'aux pins** dans la configuration photographiée ; connecteurs branchés/câbles non compris.
- Carte d'extension à borniers : **84,5 × 74 mm**, hauteur assemblée avec ESP32 **19 mm**.
- Gabarit A1/A2/A3 de l'électronique : boîte `37,8 × 75,4 × 14` mm, **orientée différemment** de la carte réelle, et sans géométrie des prises. À remplacer par l'enveloppe orientée réelle + connecteurs avant de conclure à l'absence de collision.
- L'adaptateur à borniers n'est pas validé dans ce volume et reste une option seulement après contrôle de la place et de l'accès à la connectique. Préférer une solution démontable si nécessaire, sans changer l'extérieur.

### 10.5 BME280 GYBMEP (mesuré)
- PCB **13,5 × 10,5 mm**, épaisseur **1,5 mm**, hauteur connecteur inclus **19 mm**.
- Un trou **Ø3 mm**, centre à **2,5 mm des deux bords adjacents** dans un angle.
- Le support de la V6 supposait 20 × 15 mm ; en V7 A3 le **support BME n'est pas intégré** au modèle de collision complet. Prévoir support interne ventilé et accès câbles, isolé du caisson étanche.

### 10.6 Écran Waveshare tactile rond 1,85 pouce (mesuré)
- Verre **Ø55 mm**, épaisseur **1 mm**.
- **Montage par l'extérieur**, retenue intérieure par **trois fixations M2**.
- Triangle des inserts : **29,5 mm** entre les deux inférieurs, **38,5 mm** des inférieurs vers le supérieur.
- Entretoises laiton **4 mm** au-dessus du PCB ; épaisseur totale **8,2 mm** depuis l'avant du verre jusqu'au sommet des entretoises.
- Nappe **sortie latérale**.
- Retrait entre le bord du PCB et le bord du verre **~2 mm sur la majorité de l'arc jusqu'aux deux entretoises inférieures** ; **aucun rebord utilisable sur l'arc bas entre ces deux fixations**, PCB presque au ras du verre.
- La bague V6 réemployée repose sur **29,7 mm** de largeur inférieure, **9,1 mm** de profondeur nominale, verre **0,7 mm** : ces hypothèses ne correspondent pas aux mesures. Prévoir un appui **discontinu / dégagé dans l'arc inférieur**, fixation sans contrainte sur le verre, nappe non pincée et adaptation de la longueur d'entretoises. Conserver la position esthétique A3 de l'écran, **Z=53,5 mm**, tant qu'aucune collision réelle n'impose autre décision.

### 10.7 Audit de lecture des générateurs A2/A3 — 13 décembre 2026
- **Dimensions extérieures à verrouiller : 132,135 × 133,857 × 117 mm, pieds compris.** Pas de nouvelle homothétie, déplacement d'écran, modification de silhouette ni de motif esthétique sans accord.
- Les rapports `AUDIT_A2_TOP.json` et `AUDIT_A3_NOMINAL.json` ne relèvent **aucune intersection de leurs enveloppes simplifiées** et annoncent **620,58 ml bruts / 376,14 ml nets conservateurs** ; ceci n'est pas un audit complet des pièces physiques.
- A3 : nid d'abeille latéral estimé **18,94 cm² par ouverture de motif**, grille basse **23,47 cm²** de surface projetée ; ces valeurs ne garantissent pas la section libre effective à travers la coque, ni la marge dynamique. Pour comparaison, Sd des passifs **15,6 cm² chacun** et Sd du HP **24,6 cm²** : la projection inférieure est déjà **1,13 cm² sous Sd du HP**, avant toute obstruction supplémentaire.
- Grille inférieure A3 **séparée, sans fixation réelle**, entre Z=-7 et -5,2 mm, seulement **3 mm théoriques jusqu'à la table** avec les pieds Z=-10. Vérifier le trajet d'air, la rigidité, et l'excursion maximale à la grille.
- La conception n'intègre toujours pas complètement **six vis de carrosserie** (4 anciennes + 2 latérales), **rainure périphérique affleurante**, **fixation vissée indépendante du caisson avec joint étanche**, **prise arrière fixe**, et **support BME**. Ces décisions sont conservées de la section 8.
- Le code A3 réemploie le caisson A1/A2 sans agrandissement du volume ; le déplacement écran de +2,5 mm et les grilles n'équivalent pas à une nouvelle validation des cotes réelles.
- **Statut : lecture de code + contrôle des rapports de géométrie déjà présents, sans régénération locale de STL ni nouvel essai physique.** Ne pas déclarer la fabrication validée.

### 10.8 Ordre de travail avant release impression
1. Créer une **nouvelle itération mécanique V7** sur la branche de PR #40 en laissant **A1, A2 et maquette A3** intacts ; verrouiller numériquement l'extérieur A3.
2. Insérer les gabarits **réels** CE70PR, 2 × ND65-PR, écran, XVF et ESP, avec fixations/joints et prises branchées ; exécuter des tests de collisions en volumes **et de jeux minimaux**.
3. Étudier l'ouverture centrale et les brides de HP, le trajet des PR, leur pose et l'assemblage de leurs deux paires de vis ; ne pas déduire le comportement en excursion des 38 mm au repos.
4. Redessiner seulement les **éléments internes** : support ESP/BME, entretoises écran, trois ancrages XVF, caisson étanche et fixation sur le socle, rainure et six vis de coque, prise arrière ; conserver le nid d'abeille et l'écran A3.
5. Contrôler les dégagements de câbles et d'outils, le montage par-dessous et le démontage, puis recalculer volume net et accord acoustique ; ensuite seulement imprimer des coupons/gabarits de validation.


### 10.9 ESP32 nu : contrôle de profondeur XVF (13/12/2026)

**Décision Guillaume :** ne pas utiliser la carte d'adaptation à borniers 84,5 × 74 × 19 mm ; garder seulement **l'ESP32-S3 nu 64 × 28 mm**. Les deux côtés du caisson sont réservés aux **deux radiateurs passifs ND65-PR** ; ne pas prévoir d'implantation latérale qui réduit leur débattement.

**Nouvelle mesure physique avec fiche branchée sur le XVF3800 : 20 mm** depuis le PCB du XVF jusqu'à l'extrémité basse du connecteur. La précédente estimation 15 mm est obsolète. La photo montre notamment une nappe sous le XVF ; l'encombrement XY précis du connecteur et du départ de nappe reste non coté.

**Bilan vertical d'après le code A1/A3 (valeurs théoriques) :**
- Toit de tablette centrale du caisson : `LOW_TOP = Z80 mm`.
- Cote nominale de l'enveloppe PCB XVF : `BODY_TOP+4.8 = Z102.8 mm`.
- Extrémité basse du connecteur XVF branché : `Z82.8 mm` (102,8 - 20).
- Entre toit du caisson et connecteur, **2,8 mm** de jeu vertical dans la zone où les emprises XY se superposent.
- ESP nu hauteur mesurée **13 mm** (jusqu'aux pins), hors câbles. Avec **2 mm de support hypothétique**, carte dans `Z82..95` : **recouvrement vertical théorique de 12,2 mm** avec l'intervalle de descente du connecteur si la carte est juste sous celui-ci (calcul 95 - 82,8). Ceci **ne prouve pas une collision** tant que les coordonnées XY du connecteur et de la carte ne sont pas confrontées.
- Deux lobes latéraux du caisson atteignent `HIGH_TOP=97.8 mm`, ce qui interdit de placer librement la carte au-dessus des passifs.

**Action réalisée :** nouveau script de diagnostic [`verifier_esp32_reel_a4.py`](verifier_esp32_reel_a4.py) enregistré sur la branche V7 pour rechercher les positions non intersectantes avec la coque et le caisson selon les cotes 64 × 28 × 13 mm. Ce script **exclut volontairement** la collision XY du connecteur XVF car sa position et ses dimensions de prise branchée ne sont pas encore mesurées. **Le script n'est pas encore exécuté et les positions candidates ne sont pas validées.** Ne pas interpréter la seule absence de collision coque/caisson comme l'assurance que l'ESP passe.

**Décision provisoire :** chercher d'abord l'ESP nu à plat au-dessus de la tablette centrale avec sa grande longueur dans l'axe Y, et décaler si nécessaire hors de la zone exacte de la nappe XVF. Conserver intégralement les dimensions extérieures et le dessin A3 ; ne pas changer de volume acoustique tant que la recherche n'a pas été menée.


### 10.10 Résultat d'exécution effective du contrôle ESP32 A4 — 13 décembre 2026

**Exécution réussie** dans GitHub Actions : [run #49121360513](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49121360513). Le rapport JSON complet est publié dans l'artefact `KIMIA-V7-A4-ESP32-CHECK` (ID 16679251547).

**Résultat du balayage : 36 positions candidates**, dans l'enveloppe simplifiée **64 × 28 × 13 mm** avec support supposé **2 mm**, sans intersection volumique avec la **coque A3** ou le **caisson A1/A2**. Toutes les positions validées par ces seuls critères ont la longueur **64 mm alignée suivant Y (avant-arrière)**, et leurs centres sont :
- X = **−5, 0 ou +5 mm** ;
- Y = **−30, −25, −20, −15, −10, −5, 0, +5, +10, +15, +20 ou +25 mm**.
- Aucune position avec les 64 mm orientés suivant X n'a satisfait le criblage grossier dans la grille testée.
- Position centrale de travail **(X0,Y0)** : **candidate seulement**, car l'empreinte XY de la nappe et de la fiche du XVF n'est pas renseignée.

**Avertissement :** zéro intersection coque/caisson ≠ zéro intersection avec les véritables prises XVF/ESP, leurs câbles, les fixations, les joints, ni preuve de passage lors de l'insertion. Le connecteur branché XVF descend **20 mm** depuis son PCB : si même emprise XY, la carte au-dessus du toit du caisson chevauche ce connecteur en Z. Il faut relever l'implantation XY (prise + nappe branchée) et construire ensuite **une fixation réelle démontable**, testée avec espace de travail. Ne pas générer d'impression finale sur ce seul résultat.


### 10.11 Sensibilité à la position du connecteur XVF : calcul A4 exécuté

**Workflow GitHub Actions [#49121902350](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49121902350) : succès.**
La recherche conserve les **36 candidats** qui passent dans la coque et hors du caisson, puis introduit une **emprise XY hypothétique** du connecteur XVF de **20 × 20 mm** avec **3 mm de marge sur chaque bord**. **Ne pas confondre cette emprise XY hypothétique avec la profondeur verticale 20 mm, réellement mesurée.** Le connecteur réel et la nappe n'ont pas encore été cotés en X/Y.

| Hypothèse centre du connecteur XVF (mm) | Positions ESP restantes | Centres ESP survivants |
|---|---:|---|
| X0, Y−25 | **6** | X−5,0,+5 ; Y+20 ou +25 |
| X0, Y0 | **0** | Aucun candidat horizontal simple |
| X0, Y+25 | **9** | X−5,0,+5 ; Y−30,−25,−20 |

**Interprétation :** si la fiche et sa nappe occupent sensiblement la région centrale de 20 × 20 mm sous le XVF, l'ESP nu à plat au-dessus de la tablette centrale ne trouve **aucune position libre avec la garde choisie** dans le balayage actuel. Si la fiche est plus proche d'une extrémité Y, un décalage opposé paraît possible. Ceci n'est pas une preuve d'impossibilité générale, et ne justifie pas de rogner le caisson.

**Prochaine validation ciblée :** relever une seule enveloppe **X/Y du connecteur XVF branché et de son départ de nappe**, dans le repère du disque, puis recalculer la zone d'exclusion. En parallèle, explorer un support ESP incliné/vertical dans un espace libre, ou une petite réimplantation locale de la tablette **sans enlever de volume acoustique** si cela suffit. Ne pas changer le boîtier A3, ses grilles, ses deux PR ou la position extérieure de l'écran.

**Règle qualité :** la réussite du workflow A4 valide seulement les recouvrements géométriques explicitement testés, pas la fixation, l'insertion, la marge thermique/électrique, les vibrations ou le branchement des câbles.


### 10.12 Connecteur XVF réellement relevé — photo de face arrière, 13/12/2026

**Relevé utilisateur :** longueur connecteur nappe **33 mm**, largeur **8 mm** ; centre du connecteur à **environ 18 mm du centre du disque XVF3800**. La profondeur sous le PCB précédemment mesurée reste **20 mm** (ce n'est **pas** la largeur du connecteur). Orientation observée sur photo : USB-C à droite de l'image, nappe en bas ; en réorientant USB-C vers +Y, la longueur de 33 mm longe environ l'axe Y et le centre du connecteur se trouve du côté X, signe à confirmer selon vue arrière/avant.

**Contrôle 3D GitHub Actions exécuté et réussi :** [run #49122820359](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49122820359), avec une garde XY de **3 mm** et la carte ESP32 nue **64 × 28 × 13 mm** (+ support provisoire 2 mm). Ce modèle simule une emprise de connecteur **8 mm sur X × 33 mm sur Y**, centred à X=±18 mm et Y=0.

| Centre connecteur (hypothèse repère CAO) | Candidats ESP en XY sans chevauchement avec connecteur supposé |
|---|---|
| X+18, Y0 | **12**, tous à X−5, Y de −30 à +25 par pas 5 |
| X−18, Y0 (miroir) | **12**, tous à X+5, Y de −30 à +25 par pas 5 |
| X±15, Y0 | **0** |
| X±21, Y0 | **24** |

**Conclusion :** la disposition ESP à plat reste **plausible du côté opposé au connecteur**, mais **non robuste** vis-à-vis de l'incertitude de mesure ±3 mm : si le centre du connecteur est à 15 mm plutôt que 18 mm, aucun candidat de la grille ne passe avec la marge imposée. L'emplacement X opposé ±5/Y≈0 est uniquement une **position d'étude**, pas la fixation finale. Il faut prendre en compte la nappe et son faisceau réels au-delà du corps de connecteur, les pins/connecteurs ESP, fixations et chemin d'insertion. Un calcul zéro intersection n'est pas une garantie de jeu suffisant.

**Règle de conservation :** extérieur V7 A3, caisson, volume acoustique, grilles et deux radiateurs passifs **inchangés**. Ni la CAO A1/A2/A3 ni les STL existants n'ont été modifiés par ce test.


### 10.13 Choix d'architecture proposé le 13/12/2026 : ESP arrière puis éventuel écran remonté

**Priorité explicitement indiquée par Guillaume :** placer l'ESP32-S3 nu **verticalement derrière le caisson**, adapter la forme interne de ce dernier pour libérer un logement étanche côté électronique et **rehausser la partie supérieure du caisson dans la zone jadis réservée à l'ESP32** pour augmenter le volume net. Conserver l'enveloppe extérieure V7 A3, ses ouvertures nid d'abeille et les deux radiateurs passifs. Seule une variante CAO mécanique séparée peut être modifiée, pas les générateurs A1/A2/A3 existants.

**Alternative de second choix :** ESP32 en partie avant sous l'écran, quitte à **remonter l'écran**. Ceci modifierait la position esthétique A3 approuvée ; traiter comme variante indépendante, pas comme changement automatique de l'A3.

**Tests effectués :** A6 balayage vertical arrière sur géométrie A3 initiale : 13 positions de gabarit sans collision (recherche grossière, sans connectique). A7 premier caisson rehaussé : volume net 373,93 ml (moins bien que 376,14 ml A2), collisions caisson/équipements. A7B toit central rehaussé : 390,15 ml nets **estimés**, mais ESP en collision avec coque et intersections persistantes caisson/HP et radiateurs ; **non validé**. Les collisions doivent être corrigées, les tests ne doivent pas être retirés. Voir workflows A6/A7 et scripts dans le dossier V7. Le volume net n'est qu'une estimation à enveloppes simplifiées.

**Critères décisionnels :** zéro collision pour la carte, ses connecteurs et vis, le caisson, la coque et les HP/PR ; maintien de l'étanchéité et de jeux d'assemblage ; volume net réellement accru par rapport à A2 ; accès alimentation arrière, démontage et ventilation ; aucun changement extérieur tant que la variante arrière n'est pas épuisée.


### 10.14 Rectification : ESP à l'extérieur du caisson, réduction de sa paroi arrière

**Correction explicite de Guillaume le 13/12/2026 :** pas de logement encastré dans le volume acoustique. Il faut **avancer/adapter légèrement la paroi arrière du caisson** afin de placer l'ESP32 nu **verticalement derrière le caisson et devant la coque extérieure**, dans le compartiment électronique. Ensuite, **augmenter la hauteur du toit du caisson** dans l'ancien espace ESP32, tant que XVF3800, sa nappe, écran et deux PR le permettent. Cette interprétation remplace l'approche incorrecte A10 avec poche interne étanche et renforts enveloppants.

**Actions GitHub réalisées :** variante A12 à paroi arrière tronquée, puis A13 à encoche arrière **localisée ±36 mm en X**, coque V7 A3 inchangée. Les 9 variantes A13 ont été **exécutées** dans [GitHub Actions A13 #49126582633](https://github.com/guillaumebianchin84/kimia-smart-dashboard/actions/runs/49126582633) ; ESP nu est alors à `X0,Y35,Z65` orienté 64X ×13Y ×28Z (position d'étude).
- Sur les 9 essais A13, **aucune intersection ESP/coque, ESP/HP, ESP/PR et ESP/caisson** dans le gabarit simplifié.
- **Aucune variante mécaniquement validée** : les surfaces du caisson empiètent encore sur HP, PR et connecteur XVF (le script A13 imprime ces collisions ; succès du workflow = calcul réussi, NON modèle validé).
- A13 affiche **273,62 à 304,35 ml nets estimés**, inférieur aux 376,14 ml de référence ; ces résultats de volume sont provisoires et leur méthode de reconstruction autour des paniers HP/PR est encore à corriger. Une encoche 72 mm de large peut être beaucoup trop agressive et la surélévation centrale trop étroite.
- L'étude A10 avec encastrement et renfort n'est plus l'architecture souhaitée et **ne doit pas être présentée comme celle demandée par Guillaume**.
- **Consigne de suite :** optimiser une découpe arrière de surface minimale, conserver l'arrière latéral autant que possible, rechercher une implantation plus haut/bas si le HP le permet, et contrôler le caisson acoustique réel sans intersections. Ne pas modifier le modèle esthétique A3 approuvé.


### 10.16 Audit d'intégration R1 sur A3 d'origine — 13 décembre 2026

**Décision demandée :** avant toute nouvelle optimisation de volume, vérifier l'intégration de TOUTES les pièces avec les cotes mesurées et leurs fixations. **L'A3 source, la coque extérieure, le toit, le caisson et les autres générateurs n'ont PAS été modifiés** lors de cet audit.

- [Rapport lisible R1](audit_a3_integration_publie/RAPPORT_CONTROLE_A3_R1.md)
- [Contrôles numériques JSON R1](audit_a3_integration_publie/AUDIT_INTEGRATION_A3_R1.json)
- [Assemblage des gabarits A3 d'origine, non fabricable](audit_a3_integration_publie/00_A3_ASSEMBLAGE_GABARITS_R1.stl)

**Résultats constatés par exécution CAO :**
- Tous les solides de contrôle générés sont géométriquement valides. Le volume air net du modèle simplifié A3 reste **376,14 ml**. Cela ne valide pas les dimensions réelles, les joints ni les fixations.
- Le gabarit HP simplifié A1 (Ø66 mm à la traversée) **recouvre le socle de 1 121,391 mm³** à travers la découpe Ø63,8 mm. La pièce mesurée a une section maximale Ø69, mais la position axiale de ce diamètre reste à clarifier. **Ne pas déplacer le HP** pour compenser une géométrie de panier non résolue.
- Les trous HP **55×55 mm mesurés** donnent PCD = **77,782 mm**, mais le socle A3 perce PCD = **79 mm** : écart nominal **0,431 mm sur chaque axe** de chaque trou (0,609 mm radial). Le dessin constructeur et le relevé doivent être réconciliés avant perçage final.
- Les deux PR présentent **166,504 mm³ de chevauchement de leurs gabarits avec le caisson**, possiblement lié aux zones de bride mais non validable comme contact fonctionnel à ce stade. **Les 4 trous Ø4 à entraxes 46×46 mm de chaque PR ne sont toujours pas percés ni renforcés en A3.**
- Les **3 trous Ø2 du XVF**, formant triangle 62/62/42 mm, n'ont **pas** de supports vissés définitifs ; seules d'anciennes empreintes de clips sont dans la couronne A3. Leurs positions XY exactes par rapport au centre et à la rotation réelle restent non codées. Quatre orientations/signes **hypothétiques** d'une fiche 33×8×20 mm à 18 mm du centre montrent chacune un recouvrement **772 à 990 mm³ avec le caisson**. **Ne PAS en déduire qu'un trou est nécessaire :** le modèle de la fiche et sa rotation ne sont pas prouvés ; vérifier avant choix d'un toit entièrement plein.
- Le support Waveshare comporte trois colonnettes M2, mais leur triangle calculé (29,7 / 38,804 mm) diffère légèrement du relevé (29,5 / 38,5 mm). Le rebord du verre en partie basse et le chemin de nappe ne sont pas validés.
- Dans l'A3 d'origine, **aucune des 9 positions de gabarit ESP nu vertical 28(X)×13(Y)×64(Z)** testées ne passe sans recouvrement. Ne pas utiliser le support de l'ancienne carte 57 mm / plateau 75,4 mm comme validation de la vraie carte 64 mm ; il faut une implantation de PCB avec connecteurs **après** résolution du HP et de la prise arrière.
- La coque A3 possède un **trou de prise arrière 20×22×10 mm centré (X0,Y65,Z39)** mais aucun corps réel de connecteur. Un ESP nu centré (X0,Y53,Z65) occuperait **1 100 mm³ du même volume rectangulaire que cette ouverture**, ce qui pourrait gêner une prise en place : il ne s'agit pas d'une collision avec la coque évidée, mais d'une **interférence à contrôler avec la future prise physiquement montée**.
- A3 : **4** points de vissage coque/socle générés contre **6** demandés (dont deux latéraux manquants) ; **0** point de fixation indépendante du caisson contre **4** demandés ; rainure d'alignement coque/socle encore absente. La traversée de fil Ø4 dans le caisson n'est pas étanchéifiée en CAO.
- Le support définitif BME280 (PCB réel 13,5×10,5, épaisseur totale branchée 19 mm), la prise d'alimentation arrière, les vis, joints, câbles et l'insertion complète ne sont **pas** modélisés/validés.

**Séquence de correction obligatoire avant optimisation du volume :** 
1. Positionnement et profils complets des composants réels (HP axial, PR avec masses, XVF carte + fiche + ses trois trous et microphones, LCD + verre + nappe, ESP branché, BME, alimentation). Pas de découpes de caisson inventées.
2. Corriger les trous HP et intégrer les 8 ancrages PR et les 3 fixations XVF ; vérifier accès des vis et étanchéité.
3. Corriger le support d'écran et intégrer ESP/BME, la prise d'alimentation et les câbles, avec contrôle du dégagement réciproque.
4. Ajouter les 2 vis latérales (total 6) et les 4 fixations indépendantes du caisson, la rainure et le passage étanche de câbles.
5. Contrôler enveloppes réelles, marges de montage, démontage et joint continu par simulation de déplacement, puis seulement **optimiser le volume du caisson**.

**Statut :** A3 = référence esthétique, **PAS assemblage mécanique imprimable validé**. R1 = audit des dimensions et gabarits, **PAS autorisation d'impression**.


### 10.17 Constat sur les deux vis arrière (audit CAD sur A3, 13/12/2026)

**Constat important à intégrer avant toute refonte du caisson :** les vis de fermeture coque/socle arrière sont **X=±18, Y=54 mm**. Dans `generer_coque_monobloc_v6.py`, leurs bossages sont générés uniquement de **Z=5 à Z=17 mm** (`linked_post(..., v6.BODY_Z,12,...)`). Vérification volumétrique sur la **coque A3 assemblée**, par cubes de contrôle 4×4×2 mm aux centres ±18,54 : matériau présent à Z=12 et 16, **absent à Z=20,30,40,60,80**.

Pourtant, `generer_kimia_v7_audio_a1.py` applique à l'empreinte `F` du caisson **un évitement de rayon 7,5 mm et un couloir de 5 mm jusqu'au bord**, pour **toutes les quatre vis**, puis extrude cette même empreinte sur presque toute sa hauteur. Résultat : **deux évidements superflus en hauteur** autour des vis arrière, susceptibles de gaspiller du volume et de gêner l'optimisation de l'espace ESP.

**Important :** ce constat **ne prouve pas** que les vis sont la cause directe de la collision avec l'ESP. La vraie carte verticale a été modélisée de **Z=33 à Z=97**, donc **au-dessus des bossages qui s'arrêtent à Z=17**. Ce sont les **détours permanents du caisson**, pas la vis elle-même, qui sont inutilement contraignants.

**Contrôle complémentaire sur la coque A3 issue de STEP + HP proxy A1, sans caisson :** une carte verticale 28×13×64 centrée en (X0,Y51,Z65) ou (X0,Y53,Z65) n'a **aucune intersection volumique avec la coque ou le HP proxy**. Cela ne valide pas les ports et câbles. Les volumes (X±8,Y51,Z65) sont aussi libres pour la coque et le HP. Ces positions ne passent pas dans le **caisson A3 d'origine** sans réduction locale de sa paroi arrière, et elles sont proches de la **prise arrière Y65/Z39**, dont le corps réel reste non modélisé.

**Règle de refonte :** avant de déplacer les vis arrière, envisager de **ne réserver leurs passages qu'en partie basse (jusqu'à ~Z19/20 avec marge)**. Au-dessus, la paroi acoustique peut être redressée et raccordée de façon **continue, étanche, imprimable**, tout en préservant un **retrait étroit seulement pour l'ESP**. Le contrôle final exige les surfaces réelles du HP, de l'alimentation, la connectique et les fixations, avant toute annonce de gain en millilitres. Ne pas modifier A3 validée.


### 10.18 A22 — +2 mm uniquement derrière : premier résultat mesuré en CAO

Suite à la proposition de Guillaume, extension progressivement déformée des côtés de la coque en direction Y arrière ; largeur, hauteur, écran, emplacements HP et PR inchangés. Coque et socle A3 originaux conservés comme référence : variante indépendante `etude_a22_allonger_arriere_esp.py`.

**Meilleure présélection :** carrosserie passe de 132,135 × 133,857 × 117 mm à **132,135 × 135,857 × 117 mm**, ESP vertical 28(X) × 13(Y) × 64(Z) mm, centre (0 ; 54,5 ; 65) mm. Paroi arrière locale **3,2 mm** (autres zones 3,5 mm). Gabarits PCB/coque/caisson/HP/PR/écran/XVF sans nouvelles intersections ; **jeu minimum carte nue/coque 0,85 mm** ; **jeu HP/caisson 0,15 mm** — très faible, **pas une tolérance d'impression validée**. Volume air net théorique **381,75 ml**, soit +5,61 ml vs A3.

**Comparaison :** +1 mm seul n'offre que 0,113 mm de jeu coque dans une position sans collision ; insuffisant. Avec +2 mm et paroi de 3,5 mm complète, centre carte Y=54,8 donne 0,79 mm de jeu coque et 0,15 mm côté HP : proche du critère de 0,8 mm, mais non retenu comme configuration robuste. Une étude réelle sur dimensions HP et PCB branché reste nécessaire.

**Blocage supplémentaire :** gabarit ESP et **volume réservé à l'ouverture de prise arrière** se recouvrent d'environ **1400 mm³** ; la prise réelle et ses câbles ne sont pas dans la CAO. Déterminer le type, la position et le passage des fils avant validation. Les 3 fixations XVF, HP/PR réels, support ESP, BME, joint, 6 vis coque et 4 caisson restent à traiter. Pas de trou prévu dans le toit du caisson pour le connecteur XVF.

[Rapport A22 et modèles STL/STEP](preview_a22_allonge_arriere/README.md). **Statut : étude géométrique seulement, aucun accord d'impression.**
