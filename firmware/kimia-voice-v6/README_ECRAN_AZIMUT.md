# KIMIA Voice V6 — intégration écran et regard (27 novembre 2026)

Candidat de banc, **non compilé et non flashé**. Branche isolée, pas de fusion.
Base : fichier Expert Nabu 20241205.4 sans polling (2275 lignes), utilisé au banc.
Le visage est repris de `feature/kimia-voice-v5-visage-lvgl-v1`, fichier
`firmware/kimia-voice/visage-v1/visage-lvgl.yaml`. Pilote écran et BME issus
des packages V6 sur main. Le fichier `kimia-voice-expert-ecran-azimut.yaml`
est autonome (pas de package local à recopier). Il utilise les mêmes composants
externes que la base vocale, mêmes wake words, STOP, réglages Expert et diagnostic I2C.

## Câblage de cet essai (remplace les anciennes propositions REV B/F pour ce firmware)

| Fonction | ESP32-S3 |
|---|---|
| XVF3800 I2C SDA / SCL | GPIO5 / GPIO6, 400 kHz, 13 ms |
| XVF3800 I2S DIN / DOUT | GPIO1 / GPIO2 |
| XVF3800 I2S LRCLK / BCLK | GPIO7 / GPIO8 |
| Périphériques SDA / SCL | GPIO4 / GPIO9, 100 kHz |
| LCD SCLK | GPIO10 |
| LCD IO0 / IO1 / IO2 / IO3 | GPIO11 / GPIO12 / GPIO13 / GPIO14 |
| LCD CS / RST / BL | GPIO15 / GPIO16 / GPIO17 |
| TP RST / INT | GPIO18 / GPIO21 |

LCD_TE non raccordé. Masses communes, niveaux logiques 3,3 V.
Le BME280 et le tactile partagent uniquement peripherals_i2c.
Adresse BME présumée 0x76 (adapter à 0x77 si scan le montre).
Vérifier la tension SDA/SCL au repos avant connexion, surtout pour les modules annoncés 5 V.
Radar non intégré à cet essai.

## Visage

Les formes, couleurs, clignements et expressions d'origine sont conservés.
Les phases sont tirées du vrai voice_phase. La bouche s'anime quand le lecteur
joue effectivement une annonce de réponse. Le regard réutilise le dernier azimut
valide déjà acquis par le diagnostic existant : aucun nouveau polling du XVF,
aucune écriture XMOS ajoutée. En cas de timeout ou RETRY_64, conserver la cible.
Le regard est maintenu durant réflexion/réponse, recentré au repos, avec un
petit mouvement autonome toutes les 9 s. Le suivi est actif si les LEDs vocales
sont activées, car leur boucle acquiert actuellement l'azimut.

Deux réglages persistants dans HA :
- Ecran Regard Azimut face avant : valeur d'azimut relevée en parlant face à l'écran.
- Ecran Regard Inverser gauche droite : corriger le sens sans reflasher.

Page visage épurée à la demande : aucun texte, aucune étiquette de phase, aucun
bouton visible. Géométrie, couleurs et animations du visage inchangées ;
les réglages audio restent accessibles dans HA. Le tactile demeure déclaré,
mais sans action sur cette page.

## Mise en service

1. Sauvegarder le YAML actuellement installé.
2. Copier le fichier complet dans ESPHome. Conserver le nom de noeud kimia-wake-test
   pour l'OTA du prototype. La configuration Wi-Fi est identique au firmware XVF de test ; conserver
   le secret local `wifi_password`. Aucun secret `wifi_ssid` supplémentaire requis.
3. Lancer `esphome config`, puis `esphome compile` avec ESPHome 2026.11.1.
   Aucun flash automatique. Le preset ESP-VOCAT utilise le même contrôleur
   ST77916, mais sa séquence d'initialisation n'est pas validée sur ce panneau Waveshare.
4. Si validation réussie, flasher manuellement. Tester affichage, tactile,
   BME, wake word, STOP, TTS, lecture musicale et compteur d'erreurs I2C.
5. Pour le regard, parler devant l'écran, noter l'azimut stable, régler l'angle
   de face avant dans HA, puis essayer à gauche et à droite et inverser si besoin.
6. Si régression audio ou stabilité, reflasher la sauvegarde Expert.

Sources : branche visage originale, packages V6 existants, documentation ESPHome
mipi_spi / LVGL / media_player. Le succès de la compilation et le fonctionnement
physique de l'écran restent à confirmer.
