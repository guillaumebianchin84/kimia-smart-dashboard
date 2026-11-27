# KIMIA Voice V6 — journal de reprise du 27 novembre 2026

## 1. Point d'arrêt exact

Le prototype KIMIA Voice (distinct d'Ikabot) est désormais monté sur son DevKit. Guillaume a indiqué que tout est monté et que l'installation du firmware complet écran/azimut a été relancée après correction du Wi-Fi. **Aucun résultat de compilation, flash ou démarrage de cette version complète n'a encore été communiqué.** Le prochain échange doit commencer par les nouveaux logs ESPHome, sans recommencer les essais déjà faits.

- Branche de travail : [feature/kimia-voice-v6-ecran-azimut](https://github.com/guillaumebianchin84/kimia-smart-dashboard/tree/feature/kimia-voice-v6-ecran-azimut).
- [YAML complet actuel](./kimia-voice-expert-ecran-azimut.yaml) : 2627 lignes, blob Git vérifié `4338e3751a46d2ac4e34828cf201da27209e4b57`, commit firmware `89d7948915c1054839bd357b7ee8faaf585b467a`.
- [Notice écran, calibration et câblage](./README_ECRAN_AZIMUT.md).
- Base vocale de secours : fichier local `kimia-xvf3800-expert-nabu-20241205-4-sans-polling.yaml` (2275 lignes), compilé le 25/11/2026 à 21:30:56, fonctionnel au banc avant intégration écran. Conserver cette sauvegarde locale. La version antérieure avec Wi-Fi secret supplémentaire n'est plus celle à utiliser.
- ESPHome 2026.11.1, XMOS 1.0.9 I2S master 48 kHz, ESP32-S3 N16R8 (8 Mo PSRAM), composant externe ref 2026.11.2. Nom du noeud `kimia-wake-test`, conservé pour l'OTA.
- La branche main et le firmware Ikabot ne sont pas modifiés. Ne pas fusionner avant validation réelle.

## 2. Matériel, câblage actuel — seul brochage à utiliser

Le changement du 27/11 est le montage **du même module ESP32** sur DevKit (pas un changement de puce). La MAC identique est donc normale. Ne pas confondre avec les affectations historiques REV B à F des anciens documents.

| Fonction | GPIO / paramètre |
|---|---|
| XVF3800 I2C SDA / SCL | GPIO5 / GPIO6, 400 kHz, timeout 13 ms |
| I2S entrée micro / sortie audio | GPIO1 / GPIO2 |
| I2S LRCLK / BCLK | GPIO7 / GPIO8 |
| Tactile + BME280 SDA / SCL | GPIO4 / GPIO9, 100 kHz, bus indépendant |
| LCD QSPI SCLK | GPIO10 |
| LCD IO0 / IO1 / IO2 / IO3 | GPIO11 / GPIO12 / GPIO13 / GPIO14 |
| LCD CS / RESET / rétroéclairage | GPIO15 / GPIO16 / GPIO17 |
| Touch RESET / INT | GPIO18 / GPIO21 |

Waveshare rond 1,85 pouce 360×360, ST77916 QSPI, CST816S tactile ; LCD_TE non raccordé. BME280 adresse présumée 0x76 (0x77 possible, vérifier scan). Radar LD2410 envisagé mais non intégré à ce firmware. Haut-parleur Visaton FR7 **4 ohms** sur sortie amplifiée XVF, pas la prise jack. GND commun, signaux logiques 3,3 V. Guillaume a indiqué devoir souder des prolongements de câble pour adapter la section des fils. Le fonctionnement matériel de l'ensemble reste à vérifier.

## 3. Historique I2C : ne pas refaire les mêmes essais

Le bus XVF présente depuis plusieurs jours des timeouts intermittents, alors que le chemin audio I2S et l'assistant restent opérationnels. Les échanges directs vers XMOS 0x2C peuvent réussir même lorsque le composant natif ReSpeaker se marque FAILED au démarrage ; codec AIC3104 à 0x18.

Essais historiques déjà rapportés : deux XVF3800, plusieurs ESP32 (dont XIAO), différents GPIO, alimentations séparées/masses communes, câblage direct, fréquences 100/400 kHz, plusieurs timeouts, firmwares XMOS 1.0.5/1.0.7/1.0.9, essais combined write/read et écriture STOP puis lecture START. Aucun n'a supprimé les timeouts. L'Ikabot fonctionnel constitue une référence de comparaison, mais le firmware réellement installé sur Ikabot n'a pas été démontré bit à bit identique au dépôt actuel. Pas de preuve de cause matérielle/logicielle à ce stade. Pas de mesure oscilloscope encore effectuée.

**Firmware de référence stable** : bus GPIO5/6, 400 kHz, 13 ms ; requête azimut en deux échanges STOP/START, sans délai ajouté. Commande AEC `{33, 0xCB, 17}`, réponse 17 octets. DONE=0 mesure valide ; RETRY_64 est un statut protocolaire, pas un timeout I2C. En cas d'échec, la boucle reprend ; pas de nouveau polling permanent des réglages Expert. Les logs affichent des compteurs par fenêtres de diagnostic (LED OK/ERR, AZ OK/ERR, TX/RX, DONE/RETRY).

Rapports détaillés antérieurs identifiés dans les fichiers de conversation : `KIMIA_XVF3800_I2C_Technical_Support_Report_2026-11-24_rev2.txt` et version initiale. À récupérer si besoin plutôt que répéter les manipulations.

## 4. Résultats DevKit du 27/11 AVANT écran

Logs 19:06:19–19:13:02, ancien firmware vocal du 25/11, même ESP32. Bus recovered au démarrage ; composant `respeaker_xvf3800 is marked FAILED: unspecified`. Pas de redémarrage observé dans l'extrait.

| Mesure | Réussites | Échecs | Taux d'échec |
|---|---:|---:|---:|
| Commandes LED | 471 | 21 | 4,3 % |
| Échanges azimut complets | 87 | 4 | 4,4 % |
| Total (LED + échanges AZ, sans compter TX/RX une 2e fois) | 558 | 25 | 4,3 % |

Parmi les 87 échanges azimut réussis : 42 DONE (mesures valides), 45 RETRY_64. Les durées de transactions réussies LED sont généralement autour de 1,6–1,8 ms en moyenne par fenêtre ; les AZ autour de 1,2–1,4 ms. Les erreurs persistent autour de 28–31 ms. Pas de cumul des erreurs TX/RX avec AZ ERR : ce sont les mêmes incidents.

La comparaison donnée dans la conversation avec un petit extrait antérieur (LED 20 OK/3 ERR ; AZ 43 OK/7 ERR) suggérait une amélioration d'environ 69 % en taux relatif. **Ce petit échantillon ancien n'a pas été revérifié pour ce journal** ; durée et phases de conversation différentes. Ne pas traiter l'amélioration ni sa cause comme démontrées. Sur le DevKit, plusieurs séries d'azimuts valides consécutifs (235°, 260°) sont exploitables pour le regard.

Wake word : détections Okay Nabu à 0,62 / 0,63 / 0,70 / 0,65 de moyenne glissante, maxima 1,00 ; seuil courant 0,53 (réglage restauré), fenêtre 5. STOP détecté à 0,55 et 0,47 (seuil 0,45). Attention : valeurs YAML initiales 0,70 / 0,50, les valeurs restaurées au banc sont différentes. Vérifier après OTA, ne pas modifier arbitrairement.

STT, traitement HA, TTS et retour en veille fonctionnent. Exemples : demande de l'heure, question au calendrier, conversation et relance du micro en suivi de conversation. STOP coupe une annonce et peut annuler une réponse avant lecture. Avertissements de saturation du ring buffer microWakeWord au début de deux annonces longues ; une opération du lecteur a pris 1617 ms lors d'une annulation avant lecture. Ne pas attribuer automatiquement ces incidents à I2C : ils sont à surveiller séparément, surtout avec LVGL. Music Assistant/Sendspin présent dans le firmware ; pas de test musical dans cet extrait.

## 5. Essai pull-up à faire PLUS TARD

Guillaume souhaite essayer deux résistances supplémentaires de 4,7 kΩ entre SDA et 3,3 V et entre SCL et 3,3 V, côté ESP32. Résistances XVF existantes rapportées à 4,7 kΩ : équivalent théorique 2,35 kΩ par ligne (si ces valeurs sont bien celles des pull-up), temps de montée RC divisé par deux à capacité constante, courant bas approximatif 1,4 mA. GND commun ; ne jamais connecter au 5 V. Vérifier au besoin les rappels déjà présents sur DevKit. Ce n'est pas une élévation de la tension logique, mais un renforcement du rappel. **Pas encore testé, ne pas changer les résistances maintenant** : priorité écran et fonctionnement global, puis comparaison à firmware et charge identiques.

## 6. Firmware écran : ce qui a réellement été fait sur GitHub

Base : firmware Expert sans polling, 2275 lignes. Reprise des formes du visage depuis la branche `feature/kimia-voice-v5-visage-lvgl-v1`, fichier `firmware/kimia-voice/visage-v1/visage-lvgl.yaml`. Pilote écran/BME issus des packages V6 existants.

- Création d'une branche indépendante sur main (commit de base `3a52d0d367316b2cdd6143a8ff9226d67472d9f9`).
- Intégration du firmware complet : `861312d4169f9ab1f73ca112e8ba40c7046ebb23`.
- Ajout des réglages de calibration HA : `c8159fcbcbc2f7c5cafe0429fdd233795d2b3bac`.
- **Demande impérative de Guillaume : garder le petit bonhomme exactement tel qu'il est**. Suppression des noms de phases, titre, boutons et volume affichés : `bd4d826e95fdbb42996594cd70885d1c107b8e39`. Géométrie des objets yeux/pupilles/bouche vérifiée identique à la version précédente. Pas de redesign, pas de nouveau personnage. Page = tête seule, aucune écriture. Clignements, formes/couleurs et expressions conservés.
- Wi-Fi : l'installation avait été arrêtée car le premier candidat exigeait un secret `wifi_ssid` supplémentaire. Rétablissement exact du bloc Wi-Fi XVF dans `89d7948915c1054839bd357b7ee8faaf585b467a`. SSID direct, mot de passe via `!secret wifi_password`, power_save_mode none, reboot_timeout 0s. Aucun nouveau secret. Ne pas publier de mot de passe ni d'adresse d'accès dans les documents. Le YAML est autonome hors secrets locaux/composants externes.

Les fonctions vocales existantes (OK Nabu, STOP, STT/HA, TTS, Sendspin, volume, gains casque/LINE OUT, égaliseur, réglages écoute DSP, diagnostics) ont été conservées. Pas de nouveau polling I2C sur XVF. **Aucun flash ni compilation n'a été exécuté par ChatGPT ; l'utilisateur a lancé l'installation.**

## 7. Suivi d'azimut et rendu écran

Le code réutilise la valeur filtrée circulaire de la boucle LED déjà existante, convertie en décalage horizontal des pupilles (sinus, calibration face avant et inversion possible). Lissage d'affichage toutes les 100 ms ; dernière cible conservée si timeout/RETRY. Maintien du regard durant réflexion/parole, retour au centre au repos avec mouvement autonome. L'animation de la bouche s'appuie sur le véritable état de réponse et lecture d'annonce. Le regard dépend actuellement de l'activation des LEDs vocales, car cette boucle acquiert l'azimut. Les phases restent internes.

Deux entités HA persistantes : `Ecran Regard Azimut face avant` (0–359°) et `Ecran Regard Inverser gauche droite`. Parler devant l'écran, relever l'angle stable dans les logs, régler la première ; tester gauche/droite et inverser si nécessaire. Orientation non validée. Pas de valeur d'angle ni texte de phase affiché sur le visage ; azimut exploité pour le regard.

Driver mipi_spi preset ESP-VOCAT : même contrôleur ST77916, séquence d'initialisation du panneau Waveshare non validée. QSPI 20 MHz, buffer LVGL 25 %, tactile déclaré sans action sur la page visage. Si problème écran, vérifier le vrai driver/initialisation, reset, couleur, alimentation et brochage avant de changer le firmware audio. Ne pas changer le visage pour corriger le pilote.

## 8. Prochaine action

1. Recevoir **les logs de compilation du firmware complet**. En cas d'erreur, corriger la cause précise sur cette branche et livrer un YAML complet, sans recommencer l'audit I2C ni réécrire les réglages Expert.
2. Si flash réussi : logs de démarrage, scan du bus périphériques, BME280, ST77916/LVGL, PSRAM, état XVF et codec. Confirmer l'affichage réel, pas une maquette.
3. Vérifier visuellement le visage seul et les animations. Calibrer le regard face avant / gauche / droite sans reflasher. Conserver l'apparence originale.
4. Tester wake word, STOP, TTS court et long, conversation, Music Assistant, température/humidité/pression, stabilité mémoire et compteurs I2C. Comparer à l'échantillon de référence ci-dessus avec des conditions proches ; séparer les timeouts I2C des erreurs de buffer audio.
5. En cas de régression gênante, revenir au YAML Expert vocal sauvegardé. Pas de fusion main avant accord et validation.
6. Plus tard seulement : essai des deux résistances pull-up supplémentaires, ou mesures oscilloscope comparatives si disponible. Pas d'achat d'oscilloscope nécessaire.

**Instruction de reprise :** « Reprends KIMIA Voice V6 à partir de ce journal, du YAML sur la branche et des nouveaux logs. Ne refais pas les essais I2C déjà effectués ; garde le visage original sans textes ni boutons et ne touche pas à la branche main. Priorité au fonctionnement réel de l'écran avec le vocal. »

## 9. Mise à jour après le premier essai du firmware intégré — 27/11, 20:56

Le premier candidat 2627 lignes a effectivement compilé le 27/11 à 20:41:26 et démarré. Wi-Fi/API/HA et Sendspin connectés, 8 Mo de PSRAM, deux bus I2C récupérés, BME280 détecté à 0x76. Le tactile 0x15 n'apparaît pas dans l'extrait du scan. XVF 1.0.9 annoncé, pas de FAILED XVF visible dans cet extrait. QSPI initialisé, mais écran complètement noir signalé par Guillaume. Le log ne prouve pas l'absence de rétroéclairage électrique ; pas encore de mesures tension. Avertissements ring buffer wake-word pendant le dump de configuration.

**Erreur de source identifiée :** le premier candidat avait été dérivé d'une ancienne maquette visage et d'un pilote écran expérimental. La vraie référence matérielle opérationnelle validée le 08/11 est [V16 écran/tactile/BME280](https://github.com/guillaumebianchin84/kimia-smart-dashboard/blob/feature/kimia-screen-esp32s3-20261107/firmware/kimia-screen-esp32s3/16_slide_mesures_bme280_valide_fige.yaml), blob `674cffa891593994b5e6acf4a16260175a9eace9`. Elle documente déjà un écran noir quand reset_pin GPIO18 est utilisé pour le CST816S, et le débit QSPI validé est 3 MHz, non 20 MHz.

### Nouveau candidat à installer (remplace le premier candidat écran)

[**kimia-voice-expert-ecran-v16-azimut.yaml**](./kimia-voice-expert-ecran-v16-azimut.yaml) — 3253 lignes, commit `b8d31d96d4506aa39869193fa77842153654ff1e`, blob `7038c88aa91ee66e50fc237e7f08406a3ee80aed`. Ancien candidat conservé pour comparaison et retour arrière. Pas de modification main ni du programme V16 figé.

- Blocs SPI et display strictement identiques à la V16 validée : ESP-VOCAT, GPIO10–16, QSPI 3 MHz. Rétroéclairage GPIO17, ALWAYS_ON, entité HA conservée.
- CST816S GPIO21 IRQ, skip_probe true, **aucun pilotage de GPIO18**. Pas de changement des deux bus : XVF GPIO5/6, périphériques GPIO4/9.
- Visage V16 authentique (yeux turquoise 116×116, pupilles 28×34) : géométrie et couleurs initiales comparées à la source, identiques. Étiquette de phase supprimée uniquement. Animations V16 reprises : clignements aléatoires, mouvements au repos, écoute verticale, réflexion circulaire, bouche 4 niveaux à 200 ms. Le décalage horizontal d'azimut est intégré aux animations actives. Les états réels remplacent le swipe de démonstration ; tap court ouvre la page BME280 validée, retour après 12 s. Veille automatique 120 s désactivée temporairement pour distinguer l'écran noir d'une veille normale. Aucun radar ajouté.
- BME280 V16, 0x76, oversampling 2x, intervalle 60s, valeurs sur la page de mesures et HA.
- Vérification statique après relecture GitHub : 26 blocs de configuration (dont audio, réseau, I2C, wake-word, VA) inchangés par rapport au premier candidat ; scripts et boucle audio/I2C conservés, aucune référence C++ id() non déclarée détectée, aucun doublon de clé racine détecté. Ces contrôles ne remplacent pas la compilation ESPHome.
- **Nouveau candidat non compilé/non flashé à ce point.** Prochaine étape : compiler ce nouveau fichier, vérifier visuellement le rétroéclairage et le visage, puis scan tactile/BME et test vocal. En cas d'écran encore noir, mesurer VCC, GND, BL GPIO17 à pleine luminosité et LCD_RST GPIO16 ; vérifier la liaison TP_RST, laissée non pilotée conformément à la V16, sans multiplier les changements logiciels. Ne pas ajouter les pull-up XVF avant ce test.

