
![Logo](https://raw.githubusercontent.com/XAV59213/piscinexa/main/images/logo.png)

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz) [![Release](https://img.shields.io/github/v/release/XAV59213/piscinexa?label=release)](https://github.com/XAV59213/piscinexa/releases/latest) [![Hassfest](https://img.shields.io/github/actions/workflow/status/XAV59213/piscinexa/hassfest.yaml?branch=main&label=Hassfest&logo=github)](https://github.com/XAV59213/piscinexa/actions/workflows/hassfest.yaml) [![HACS validation](https://img.shields.io/github/actions/workflow/status/XAV59213/piscinexa/validate.yaml?branch=main&label=HACS%20validation&logo=github)](https://github.com/XAV59213/piscinexa/actions/workflows/validate.yaml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) [![Downloads](https://img.shields.io/github/downloads/XAV59213/piscinexa/total.svg?label=Downloads)](https://github.com/XAV59213/piscinexa/releases) [![Version](https://img.shields.io/github/v/release/XAV59213/piscinexa?label=VERSION&color=blue)](https://github.com/XAV59213/piscinexa/releases/latest) [![Home Assistant](https://img.shields.io/badge/HOME%20ASSISTANT-%3E%3D2026.12.2-41BDF5.svg)](https://www.home-assistant.io) [![GitHub Stars](https://img.shields.io/github/stars/XAV59213/piscinexa?style=social)](https://github.com/XAV59213/piscinexa/stargazers)

[![Discuter sur Forum Domotique](docs/badges/forum-domotique-badge-40.svg)](https://forumdomotique.com/forums/topic/133-projet-piscine-besoin-de-testeur/)
[![Découvre ma vitrine](docs/badges/vitrine-badge-40.svg)](https://xav59213.github.io/)

📖 Présentation complète en français sur [la page Piscinexa de ma vitrine](https://xav59213.github.io/sujets/133-projet-piscine-besoin-de-testeur/messages.html) · [toutes mes intégrations](https://xav59213.github.io/mes-integrations/)

[![Buy Me A Coffee](https://img.buymeacoffee.com/button-api/?text=xav59213&emoji=&slug=xav59213&button_colour=5F7FFF&font_colour=ffffff&font_family=Cookie&outline_colour=000000&coffee_colour=FFDD00)](https://www.buymeacoffee.com/xav59213)

## Via HACS (recommandé)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=XAV59213&repository=piscinexa&category=integration)

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=piscinexa)


# Intégration Piscinexa pour Home Assistant (version 1.2.1) 💧
Ce composant personnalisé Home Assistant vous permet de gérer la qualité de l’eau de votre piscine (pH, chlore, température, volume) ainsi que la filtration, les recommandations de traitement, et d'ajouter des automatisations personnalisées.
## Langues supportées 🌍
L'intégration Piscinexa prend en charge plusieurs langues : français et anglais. Les chaînes visibles dans l'interface utilisateur sont traduites en fonction de la langue configurée dans Home Assistant.
## ⚙️ Setup

Shortcut:  

- Allez dans **Paramètres -> Intégrations -> Ajouter une intégration**  
- Cherchez **"Piscinexa** et suivez les instructions dans le **config flow**.  

---

- Copiez le dossier custom_components/piscinexa dans le répertoire config/custom_components/ de votre Home Assistant.- Redémarrez Home Assistant.- Allez dans **Paramètres → Appareils & services → Ajouter une intégration**.- Recherchez **Piscinexa**, suivez les étapes de configuration.- Configurez les dimensions, le pH/chlore actuels et cibles.
## Fonctionnalités 🧪
- Calcul du volume d’eau- Temps de filtration recommandé- Quantité de pH et chlore à ajouter- Capteur de log intégré (sensor.piscinexa_log)- Entrées numériques ajustables via l’UI- Services personnalisés :  - piscinexa.test_calcul  - piscinexa.reset_valeurs- Boutons intégrés à l’interface- Tableau de bord YAML prêt à l’emploi- Panneau latéral **Piscinexa** et carte Lovelace `custom:piscinexa-card`, enregistrés automatiquement
- Cibles pH et chlore réglables (`number`), persistées, prises en compte dans les calculs
- Valeurs saisies (pH, chlore, température, filtration du jour) conservées après un redémarrage
- Alertes `binary_sensor` (pH, chlore, filtration) et blueprint de notification
## Panneau latéral 🏊
Dès qu’une piscine Piscinexa est chargée, une entrée **Piscinexa** (icône piscine) apparaît dans le menu de gauche de Home Assistant. Elle ouvre le tableau de bord : température, volume, pH et chlore (valeurs actuelles et cibles), conseils de dosage pH+/pH-/chlore, filtration, type de piscine, alertes d’état, et les actions `test_calcul`, `reset_valeurs` et `apply_treatment`. Les cibles de pH et de chlore se règlent directement dans le panneau. S’il y a plusieurs piscines, un sélecteur permet de passer de l’une à l’autre. Le panneau disparaît quand la dernière entrée Piscinexa est déchargée. Aucune ressource JavaScript n’est à ajouter à la main.
## Carte Lovelace 🃏
La carte `custom:piscinexa-card` est servie et enregistrée par l’intégration (ressource module `/piscinexa_static/piscinexa-card.js`). Elle apparaît dans le sélecteur de cartes. L’éditeur visuel permet de choisir le titre, la piscine (entrée de configuration) et d’afficher ou masquer les boutons d’action. Les cibles pH et chlore sont modifiables sur la carte. Les entités sont découvertes via le registre, sans `entity_id` personnel.
## Cibles et mesures 🎯
Les cibles se règlent via :
- `number.<nom>_ph_target_reglage` et `number.<nom>_chlore_target_reglage`
- le flux d’options de l’intégration
- le panneau latéral ou la carte Lovelace

Les capteurs `sensor.<nom>_ph_target` et `sensor.<nom>_chlore_target` restent en place (mêmes `unique_id` / `entity_id`) et affichent la cible courante. En saisie manuelle, `number.<nom>_ph_mesure`, `number.<nom>_chlore_mesure` et `number.<nom>_temperature_mesure` permettent de saisir les mesures. Ces valeurs sont restaurées après un redémarrage.
## Alertes 🔔
Trois capteurs binaires `problem` sont créés pour chaque piscine :
- `binary_sensor.<nom>_probleme_ph` : pH hors 7,2–7,6
- `binary_sensor.<nom>_probleme_chlore` : chlore hors 1,0–3,0 mg/L
- `binary_sensor.<nom>_probleme_filtration` : à partir de 20 h, si un capteur de puissance est configuré et que la filtration du jour n’atteint pas le temps recommandé

Ces entités n'envoient pas de notification toutes seules. Pour être prévenu **une seule fois**, importez le blueprint [`blueprints/automation/piscinexa/alerte_probleme_piscine.yaml`](blueprints/automation/piscinexa/alerte_probleme_piscine.yaml) : il attend 15 minutes (réglable) que le problème reste actif, puis envoie une notification, en mode `single` pour éviter le spam. L’ancien blueprint `alerte_qualite_eau.yaml` reste disponible.
## Énergie ⚡
Si un capteur de puissance est configuré, `sensor.<nom>_consopuissance` expose la puissance (W) et `sensor.<nom>_energie` l’énergie cumulée (kWh), utilisable dans le tableau de bord Énergie.

Exemple YAML :

```yaml
type: custom:piscinexa-card
title: Piscine
# entry_id: abc123  # facultatif ; utile s’il y a plusieurs piscines
show_actions: true
```
## Mise à jour 🔄
Si vous installez manuellement, remplacez simplement le dossier custom_components/piscinexa par la nouvelle version, puis redémarrez Home Assistant.
## Exemple de tableau de bord 📊
Un fichier YAML est fourni ici : [piscine_dashboard_advanced.yaml](https://github.com/XAV59213/piscinexa/blob/main/custom_components/piscinexa/piscine_dashboard_advanced.yaml)

![Tableau de bord Piscinexa dans Home Assistant : chlore, pH, température et filtration](https://raw.githubusercontent.com/XAV59213/piscinexa/main/images/Capture%20d%E2%80%99%C3%A9cran%20du%202025-05-18%2012-17-32.png)
## Changelog 📜
Consultez le fichier CHANGELOG.md pour voir l'historique des versions et des modifications de l'intégration Piscinexa.
## Licence 📄
L'intégration Piscinexa est distribuée sous la licence MIT. Consultez le fichier LICENSE pour plus de détails.
## Signaler un problème 🐞
Si vous rencontrez des bugs ou avez des suggestions, veuillez ouvrir une issue sur GitHub.
