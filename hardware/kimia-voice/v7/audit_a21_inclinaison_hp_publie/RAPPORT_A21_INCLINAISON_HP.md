# Essai A21 — avancer et incliner légèrement le HP

La valeur positive de la colonne `avant_releve_angle_deg` signifie
**bord avant du HP plus haut que le bord arrière**. La pente
pour une bride de 70 mm vaut ~1,22 mm à 1°, 2,44 mm à 2°, 3,66 mm à 3°.

**Attention : sur cette orientation, l’aimant remonte mais bascule
aussi légèrement vers l’arrière.** Il faut mesurer le conflit avec
le caisson et non présumer que l’inclinaison donne du jeu.

| Avance mm | Avant relevé ° | HP/paroi 3,5 mm mm³ | HP/paroi locale 2,1 mm mm³ | HP/socle plat mm³ | HP/PR mm³ |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 512.42 | 0.00 | 1121.39 | 0.00 |
| 0 | 1 | 731.22 | 58.40 | 1979.56 | 0.00 |
| 0 | 2 | 951.29 | 175.84 | 2698.24 | 0.00 |
| 0 | 3 | 1116.93 | 330.48 | 2793.36 | 0.00 |
| 0.5 | 0 | 367.57 | 0.00 | 1121.39 | 0.01 |
| 0.5 | 1 | 565.88 | 5.36 | 1979.87 | 0.02 |
| 0.5 | 2 | 792.48 | 84.69 | 2693.48 | 0.02 |
| 0.5 | 3 | 998.75 | 213.09 | 2757.73 | 0.02 |
| 1 | 0 | 239.33 | 0.00 | 1121.39 | 0.09 |
| 1 | 1 | 414.92 | 0.00 | 1980.19 | 0.15 |
| 1 | 2 | 621.47 | 19.73 | 2689.12 | 0.18 |
| 1 | 3 | 851.52 | 114.37 | 2722.93 | 0.16 |
| 2 | 0 | 46.29 | 0.00 | 1310.53 | 0.93 |
| 2 | 1 | 163.98 | 0.00 | 2155.47 | 1.23 |
| 2 | 2 | 323.43 | 0.00 | 2842.30 | 1.37 |
| 2 | 3 | 516.43 | 2.72 | 2803.34 | 1.34 |

## Bilan

0 options avec avant relevé sans conflit dans les gabarits contrôlés (hors socle de support à incliner).
Ne pas utiliser ce résultat pour imprimer : **le socle plat et la bride inclinée ne sont pas un assemblage étanche**.
Le rapport JSON contient également les angles de signe opposé pour comparer le sens de bascule.
