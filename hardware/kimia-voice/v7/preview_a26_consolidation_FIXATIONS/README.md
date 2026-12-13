# KIMIA Voice V7 — A26 consolidée depuis A22 +2mm

**Étude CAO, pas de validation pour impression définitive.** La géométrie extérieure A22 +2 mm reste la référence : 132,135 × 135,857 × 117 mm avec pieds, même façade, même emplacement HP et 2 PR, mêmes grilles. A22/A25, A3 et V6 intacts.

## Fichiers 3D principaux

- `00_A26_COQUE_6VIS_XVF_MICROS_RAINURE.step` / `.stl` — coque (6 vis avec 2 latérales), orientation XVF **90° HYPOTHÉTIQUE**, 3 colonnettes, 4 micro-ports Ø2 provisoires et tenon.
- `00_A26_SOCLE_6VIS_HP_CORRIGE.step` / `.stl` — socle HP avec entraxes 55×55, rainure périphérique affleurante et trous des 6 vis coque / 4 vis caisson.
- `00_A26_CAISSON_4VIS_8PR.step` / `.stl` — caisson avec 4 points de fixation et 8 bossages PR.
- `01_A26_COQUE_XVF_3M2_4MICROS_ORIENTATION_HYPOTHESE.step` — variante coque XVF 90° avant ajout du tenon périphérique.
- `02_A26_SUPPORT_ECRAN_ENTRAXES_REELS_ETUDE.step` — support écran 3 M2 aux entraxes mesurés.

**Les trois STEP principaux ont été réimportés comme solides valides**, mais une variable CAO du caisson devient invalide après certains contrôles booléens ; la cause et l'assemblage physique restent à résoudre. L'impression finale est donc bloquée.

## Compléments de fixations passés dans la CAO

Dans [`complements/`](complements/) :

- `05_A26_COQUE_SUPPORT_ESP_SUSPENDU_ESSAI.step` — deux appuis ESP suspendus sous le toit, jeu PCB **0,5 mm**, aucune intersection gabarit caisson/écran/PCB, STEP réimporté valide. Câbles, verrouillage, vibrations non vérifiés.
- `07_A26_SOCLE_PORTE_BME_SOUS_FACE_BASSE_CONNEXION_COUDEE.step` — support BME sous le socle à **X44 / Y35 / Z−5**, même silhouette et hauteur totale, collisions nulles et STEP réimporté valide. **N'accepte pas le connecteur d'origine 19 mm** : seulement une connexion coudée ou 4 fils directs d'encombrement théorique 6 mm.
- `CONTROLE_COMPLEMENTS_A26.json` — résultats, échecs et limites.

## XVF et blocages d'impression

- Plan Seeed : 3 trous M2 X±21,355/Y+24,50, X0/Y−34 et quatre microphones X/Y±33. Douze rotations évaluées.
- Scénarios de prise 33×8×20 décalée de 18 mm : **90° / 270°** à zéro intersection et **2,8 mm** de jeu caisson, sous réserve d'orientation vraie, de câble et de rayon de courbure.
- HP/caisson : **0,15 mm**, trop faible pour validation. Le vrai profil axial du panier Ø69 et le joint HP manquent.
- PR : interférences de brides déjà présentes à caractériser, débattement/masses/étanchéité à tester.
- Joint caisson : essais de gorge et de bande rejetés car croisaient les trous de vis ; garder la portée plane en attendant un chemin continu sans fuite.
- ESP et BME : supports candidats CAO, montage physique, tenue, alimentation des modules et câbles non testés.
- La prise d'alimentation arrière reste volontairement **reportée**.

Consulter en premier le [journal mécanique central](../JOURNAL_AVANCEMENT_MECANIQUE.md) ; il conserve toutes les variantes réussies/échouées. **Ne pas confondre succès GitHub Actions et autorisation d'imprimer.**
