# KIMIA V7 Audio Premium — relevé réel et validation avant impression

**Statut : EN ATTENTE DES PIÈCES — ne pas lancer l'impression de la coque définitive.**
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
| Relevé des cotes réelles | À faire |
| A3 intégration réelle | À faire |
| Tests de montage et impression | À faire |
| Étanchéité, accord, réponse, AEC et écoute comparative | À faire |

Ne pas fusionner automatiquement la branche ; les STL de prévisualisation ne constituent pas une autorisation d'impression définitive.
