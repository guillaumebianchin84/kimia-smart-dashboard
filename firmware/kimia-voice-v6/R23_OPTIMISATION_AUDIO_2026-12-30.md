# KIMIA R23 — optimisation audio ciblée (30/12/2026)

Candidat distinct issu de R22, pas de déploiement. Aucun changement de XMOS, gain, fréquences, routage, LED/DOA/AEC, scripts, TTS/STOP, Wi-Fi ou interface. Compatible par conception avec I2S master 48 kHz 1.0.9/1.1.0 (à valider sur matériel).

## Analyse
- R22 est déjà alignée avec formatBCE : capture I2S 48k stéréo 32 bits -> décimateur 16k (canal 0 STT, canal 1 MWW), HP 100ms, HTTP annonce 250000/média 500000 octets, FLAC, mixeur en PSRAM, Sendspin FLAC/PCM. Rien ne justifie d'augmenter systématiquement ces buffers. MWW 500ms = environ 16 kio (16000 octets) à 16k/16bit mono.
- ESPHome 2026.11.1 micro_wake_word.cpp détecte l'impossibilité d'écrire un bloc complet dans son ring buffer et demande au consommateur de purger. Cela dégrade temporairement la détection. Le log ne prouve ni un défaut du DSP, ni une erreur du buffer HP, ni une saturation soutenue du CPU. Les avertissements peuvent être regroupés ; un compteur des logs n'est pas un compteur des trames perdues.
- Correctif amont confirmé : formatBCE #109 (19/11), bus I2S full duplex unique, permis par ESPHome #19959, inclus dans 2026.11.1. Retire le partage des pins entre deux instances, réserve un seul périphérique et maintient RX/TX appairés. Pas de changement électrique du câblage GPIO7/8/1/2, XMOS reste maître. Aucun gain chiffré de CPU/RAM ni correction du débordement prétendue.
- Le driver 2026.11.1 transforme les échantillons vers le slot matériel avant de vérifier le format full duplex (i2s_audio_speaker_standard.cpp), ce qui est compatible en principe avec notre mixeur stéréo 16 bits vers 32 bits. Le package de formatBCE utilise le même format.
- Ajout d'un compteur HA de warnings MWW (filtre tag micro_wake_word et texte exact, non persistant, publication 30s, pas de polling I2C, pas de logs supplémentaires). Garde 500ms et tous les autres buffers. En cas de croissance significative du compteur, analyser charge et cadence avant toute augmentation. Pas de modification forcée de task_core, des modèles STOP/Nabu, de task_stack_in_psram ou des allocations internes sans mesures.
- CI sur ESPHome 2026.11.1 avec secret factice : config + compilation uniquement. Ne pas flasher un éventuel artefact de compilation CI (secret Wi-Fi factice). R22 préservée; retour arrière OTA habituel.

Sources :
https://github.com/esphome/esphome/pull/19959
https://github.com/formatBCE/Respeaker-ESPHome-integration/commit/4679986464d369bb0322f64581afbcbaa10e87e7
https://github.com/formatBCE/Respeaker-ESPHome-integration/blob/2026.12.6/packages/xvf3800/hardware.yaml
https://github.com/formatBCE/Respeaker-ESPHome-integration/blob/2026.12.6/packages/core/media-player.yaml
https://github.com/esphome/esphome/blob/2026.11.1/esphome/components/micro_wake_word/micro_wake_word.cpp
https://github.com/esphome/esphome/blob/2026.11.1/esphome/components/i2s_audio/speaker/i2s_audio_speaker_standard.cpp

Validation physique : une session d'usage normal (wake word, STOP, TTS, musique et interruption), compteur MWW, compteurs I2C, pas de série d'essais de tailles de buffers. N'installer qu'après CI verte.
