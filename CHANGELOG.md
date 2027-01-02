### [1.2.1] - 2027-01-02

#### Changed
- Home Assistant minimum requis : **2026.12.2** (au lieu de 2025.4.0), comme Jour Férié, en raison de la faille de sécurité orjson. Le badge du README est aligné.
- Migration des schémas de validation de `voluptuous` vers `probatio` (`config_flow.py`, `services.py`, `websocket_api.py`).
- Types importés depuis leurs modules d’origine : `DeviceInfo` depuis `homeassistant.helpers.device_registry`, et `ConfigFlowResult` pour les flux de configuration.
- Vue HTTP de la carte : utilisation de `KEY_HASS` au lieu de l’ancienne clé `request.app["hass"]`.
- Chargement des traductions via `hass.async_add_executor_job`.
- Renommage des entités sur place grâce à `async_entity_id_changed`, avant la suppression de l’ancien fonctionnement en Home Assistant 2027.11.
- Blueprints et exemple de tableau de bord YAML : syntaxe actuelle `triggers` / `trigger`, `actions` / `action` et `perform-action`.
- Tests exécutés avec le paquet officiel `pytest-homeassistant` sur Home Assistant 2026.12.2.
- Version **1.2.1** : `manifest.json`, README et CHANGELOG alignés.

#### Fixed
- Correction d’une récursion lors de la lecture des capteurs de température, de pH et de chlore, relevée dans les journaux de Home Assistant 2027.1.0b0. Elle pouvait empêcher l’ajout du capteur de température. Les autres entités sont maintenant notifiées après la lecture, uniquement lorsque la mesure change.

#### Notes
- Les `unique_id` et les `entity_id` existants sont inchangés.

### [1.2.0] - 2026-12-28

#### Added
- **Cibles ajustables** : entités `number` pour le pH cible et le chlore cible (`number.<nom>_ph_target_reglage`, `number.<nom>_chlore_target_reglage`), persistées dans les options de l’entrée. Les capteurs historiques `sensor.<nom>_ph_target` et `sensor.<nom>_chlore_target` restent disponibles et suivent ces réglages. Les calculs de dose se mettent à jour dès qu’une cible change. Le panneau latéral et la carte `custom:piscinexa-card` permettent de modifier les cibles.
- **Mesures manuelles** : `number` pour le pH, le chlore et la température lorsque aucun capteur externe n’est configuré.
- **Persistance** : pH, chlore, température, cibles, temps de filtration du jour et énergie sont enregistrés (`Store` + `RestoreEntity`) et restaurés après un redémarrage de Home Assistant.
- **Alertes** : `binary_sensor` de type `problem` pour pH hors 7,2–7,6, chlore hors 1,0–3,0 mg/L, et filtration quotidienne incomplète à partir de 20 h (si un capteur de puissance est configuré). Blueprint `blueprints/automation/piscinexa/alerte_probleme_piscine.yaml` : notification unique après un délai, sans spam.
- **Énergie** : capteur `sensor.<nom>_energie` (kWh, `total_increasing`) dérivé de la puissance, utilisable dans le tableau Énergie.
- Classes, unités et `entity_category` : température, puissance, durée, volume, énergie. Les `unique_id` existants sont inchangés.
- `icons.json` (icônes d’entités et d’actions) et images de marque `brand/icon.png` / `brand/logo.png`.
- `diagnostics.py` pour le diagnostic de l’entrée de configuration.
- Suite pytest (`pytest-homeassistant-custom-component`) et workflow GitHub Actions `tests.yaml`.

#### Changed
- Version **1.2.0** : `manifest.json`, README et CHANGELOG alignés.
- `sensor.py` : classe de base commune (`DeviceInfo` unique), lectures via le runtime. `has_entity_name` n’est pas activé afin de conserver les `entity_id` historiques.
- Temps de filtration effectué : compteur **quotidien** (remise à zéro à minuit), au lieu d’un cumul sans fin.

#### Notes
- Les `input_number` / `input_select` factices historiques restent créés pour les tableaux de bord YAML, mais ne survivent plus seuls à un redémarrage : les `number` Piscinexa sont la source persistante.
- Sur Home Assistant antérieur à 2026.3, le dossier `brand/` est ignoré ; l’intégration fonctionne comme avant.

### [1.1.0] - 2026-12-28

#### Added
- **Panneau latéral Piscinexa** : entrée dans le menu de gauche (titre « Piscinexa », icône `mdi:pool`), enregistrée au chargement d’une entrée et retirée au déchargement de la dernière. Vue d’ensemble : température, volume, pH et chlore (actuel / cible), doses pH+/pH-/chlore, filtration, type de piscine, alertes d’état, actions `piscinexa.test_calcul`, `piscinexa.reset_valeurs` et `piscinexa.apply_treatment`. Sélecteur si plusieurs piscines.
- **Carte Lovelace** `custom:piscinexa-card`, servie et enregistrée automatiquement comme ressource frontend (aucune ressource à déclarer). Éditeur visuel : titre, choix de la piscine, boutons d’action. Présente dans le sélecteur de cartes.
- Découverte des entités via le registre (`unique_id` / commande WebSocket `piscinexa/pools`), sans `entity_id` personnel.
- Libellés français et anglais selon la langue de Home Assistant.

#### Changed
- Version **1.1.0** (fonctionnalité frontend, pas un correctif 1.0.x) : `manifest.json`, README et CHANGELOG alignés.

### [1.0.22] - 2026-11-20

#### Changed
- **README** : ajout d'un badge cliquable « GitHub Stars » dans la ligne des badges, vers la page des stargazers.
- Version alignée en 1.0.22 (`manifest.json`, README, CHANGELOG).

### [1.0.21] - 2026-11-20

#### Changed
- **README** : ajout du bouton cliquable « Discuter sur Forum Domotique » (40 px, `docs/badges/forum-domotique-badge-40.svg`) sous les badges, vers le sujet piscine du forum.
- Numéro de version du README aligné sur `manifest.json`.

### [1.0.20] - 2026-10-31

#### Changed
- **README** : badges HACS / CI alignés en tête, bouton Buy Me a Coffee en dessous, boutons My Home Assistant (HACS / config flow) sans doublon.
- `manifest.json` aligné en 1.0.20.

### [1.0.19] - 2026-10-31

#### Changed
- **Dashboard avancé** (`piscine_dashboard_advanced.yaml`) remplacé par la carte « sections » utilisateur : caméra extérieure, graphes pH/chlore sur `sensor.piscine_chlore_actuel` / `sensor.spa_ph_actuel`, énergie des pompes, entité de mise à jour `update.piscinexa_update`, badges éclairage / pompe / puissance, thème `transparentblue`. Les `entity_id` personnels (`camera.exterieur02`, `sensor.spa_ph_actuel`, `sensor.bermerain_temperature_2`, image de fond…) sont à adapter à chaque installation.

#### Fixed
- Dashboard avancé : typos corrigées (« Clhore » → « Chlore », « Ph » → « pH », chemin `pisine` → `piscine`).
- Traduction anglaise manquante ajoutée pour le capteur « Type de piscine » (`messages/en.json`).
- README : numéro de version du titre mis à jour et libellé du lien vers le dashboard avancé corrigé.

### [1.0.18] - 2026-10-30

#### Fixed
- README : images en URLs absolues pour un affichage correct dans HACS.

### [1.0.17] - 2026-10-28

#### Fixed
- **Actions enfin enregistrées** : `piscinexa.test_calcul`, `piscinexa.reset_valeurs` et `piscinexa.apply_treatment` étaient déclarées dans `services.yaml` mais jamais enregistrées ; les boutons « Tester » et « Réinitialiser » échouaient. Nouveau `services.py`, enregistré une seule fois au démarrage (`async_setup`) :
  - piscine visée par son nom (`name`, insensible à la casse) ; facultatif s'il n'y a qu'une piscine ;
  - `test_calcul` : relance tous les calculs de la piscine ;
  - `reset_valeurs` : remet le pH et le chlore actuels aux valeurs saisies à la configuration (sauf s'ils viennent d'un capteur) et la température à celle de la configuration, puis recalcule ;
  - `apply_treatment` : estime le nouveau pH ou chlore après un ajout de produit (formules historiques de Piscinexa), met à jour `input_number.<nom>_ph_current` / `_chlore_current` puis recalcule ; refusé si la valeur vient d'un capteur ;
  - erreurs traduites (piscine introuvable, nom requis, volume indisponible, valeur mesurée par un capteur) ;
  - les boutons attendent la fin de l'action et affichent l'erreur éventuelle.
- `services.yaml` : sélecteurs pour les champs (texte, liste pH+/pH-/Chlore, formes de produit, quantité).
- **Messages anglais manquants** ajoutés dans `messages/en.json` (type de piscine, état de la température, instructions d'installation, erreurs) et 3 messages français manquants dans `messages/fr.json`. En anglais, les capteurs « Type de piscine » et « État de la température » affichent désormais « Square » / « Round » et « Wait a bit » / « It's getting good » / « You can relax » au lieu du texte français.
- **Démarrage sans erreur** : les capteurs s'abonnaient aux changements d'état dès leur création, avant d'être ajoutés à Home Assistant, d'où des erreurs `'NoneType' object has no attribute 'async_create_task'` au démarrage. Les abonnements sont désormais créés dans `async_added_to_hass` et libérés automatiquement (`async_on_remove`) au retrait ou au rechargement de l'intégration (19 capteurs concernés, mises à jour inchangées).

### [1.0.16] - 2026-10-28

#### Fixed
- **Compatibilité Home Assistant 2027.5** : suppression de `CONNECTION_CLASS = CONN_CLASS_LOCAL_POLL` dans `config_flow.py` (constante dépréciée, supprimée en 2027.5 : l'intégration ne se serait plus chargée).
- **Traductions au format Home Assistant** (`translations/en.json`, `translations/fr.json`, nouveau `strings.json`), validées par hassfest :
  - les messages internes, les noms des capteurs et les choix proposés dans le flux de configuration sont déplacés tels quels dans `messages/en.json` et `messages/fr.json`, lus par l'intégration : textes, noms et identifiants des entités inchangés ;
  - erreurs du flux de configuration alignées sur les clés réellement utilisées (`name_invalid`, `name_duplicate`, `dimensions_invalid`, `ph_invalid`, `chlore_invalid`, `temperature_invalid`) : les messages d'erreur s'affichent enfin au lieu de la clé brute ;
  - libellés des champs ajoutés aux étapes qui n'en avaient pas (dimensions, pH, chlore, température, puissance, confirmations) et au flux d'options ;
  - `service` → `services` avec noms, descriptions et champs : les actions n'affichent plus `services.test_calcul.description` (clés retirées de `services.yaml`).
- `CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)` : configuration uniquement via l'interface.
- `manifest.json` : clés dans l'ordre attendu par hassfest (`domain`, `name`, puis ordre alphabétique), version inchangée.

#### Added
- CI : workflows hassfest et validation HACS sur chaque push et pull request.

### [1.0.15] - 2026-10-28

#### Changed
- Publication / HACS : chaque release GitHub joint désormais l'archive **`piscinexa.zip`** (contenu de `custom_components/piscinexa`, sans `__pycache__` ni `.pyc`). `hacs.json` passe en `"zip_release": true` / `"filename": "piscinexa.zip"` : HACS installe depuis ce zip et affiche un **compteur de téléchargements**. Nouveau workflow `release-zip.yaml` (release publiée à la main, lancement manuel, ou appelé par les workflows de release existants) qui vérifie que le tag correspond à la version de `manifest.json`. Aucun code de l'intégration modifié

### [1.0.14] - 2025-05-14 19:29 CEST

#### Fixed
- **Correction d'une erreur de syntaxe dans `sensor.py`** :
  - Résolu une erreur de syntaxe dans la méthode `native_value` de la classe `PiscinexaChloreSensor`. Une soustraction incorrecte (`self._hass.data - self._hass.data[DOMAIN][self._entry.entry_id]["chlore_current"] = value`) a été remplacée par une affectation correcte (`self._hass.data[DOMAIN][self._entry.entry_id]["chlore_current"] = value`).
  - Cette correction résout l'erreur `SyntaxError: cannot assign to expression here` signalée dans les logs de Home Assistant.

#### Changed
- **Refonte de `PiscinexaPhPlusAjouterSensor` dans `sensor.py`** :
  - La classe `PiscinexaPhPlusAjouterSensor` a été restructurée pour adopter la même logique et structure que `PiscinexaPhMinusAjouterSensor`, avec une condition inversée (`ph_current < ph_target`).
  - Ajout de valeurs par défaut explicites pour `ph_current` (7.0), `ph_target` (7.4), et `volume_val` (30.0) pour une meilleure robustesse.
  - Utilisation des mêmes coefficients que `PiscinexaPhMinusAjouterSensor` (0.012 L/m³ pour "Liquide", 1.2 g/m³ pour "Granulés") pour une cohérence dans les calculs.
  - Retour de `0` au lieu de `None` en cas d'erreur pour éviter l'état "inconnu" dans Home Assistant.

#### Added
- **Complétion des classes manquantes dans `sensor.py`** :
  - Ajout des méthodes et propriétés manquantes pour `PiscinexaPhTreatmentSensor`.
  - Ajout des classes `PiscinexaChloreTreatmentSensor`, `PiscinexaChloreStateSensor`, `PiscinexaPhStateSensor`, et `PiscinexaTemperatureStateSensor` pour compléter le fichier.
- **Mise à jour des tableaux de bord** :
  - Ajout des nouveaux capteurs `etat_chlore`, `etat_ph`, et `etat_temperature` dans `piscine_dashboard_custom_component.yaml` et `piscine_dashboard_multi.yaml`.
- **Amélioration des traductions** :
  - Ajout de la clé `platform_load_error` dans `fr.json` et `en.json` pour résoudre l'erreur de traduction manquante signalée dans `__init__.py`.
  - Ajout de la clé `volume_unavailable_message` dans `fr.json` et `en.json`, utilisée dans `PiscinexaPhPlusAjouterSensor` et `PiscinexaPhMinusAjouterSensor`.
  - Ajout des clés pour les capteurs d'état : `chlore_state_ok`, `chlore_state_adjust`, `ph_state_ok`, `ph_state_adjust`, `temperature_state_wait`, `temperature_state_good`, `temperature_state_relax`.

#### Notes
- Les utilisateurs doivent redémarrer Home Assistant après la mise à jour pour que les nouvelles traductions et corrections soient appliquées.
- Assurez-vous que les fichiers `fr.json` et `en.json` sont correctement placés dans `custom_components/piscinexa/translations/`.

---

### [1.0.13] - 2025-05-13

#### Added
- Added new sensors: `pH Difference`, `pH Treatment`, and `Chlorine Treatment` to provide detailed monitoring of pH and chlorine treatment requirements.
- Updated dashboard configurations (`piscine_dashboard_custom_component.yaml` and `piscine_dashboard_multi.yaml`) to include the new sensors.
- Added translations for new sensors in `translations/en.json` and `translations/fr.json`.

#### Fixed
- Fixed `TypeError: expected str, got NoneType` by removing `null` values in translation files.
- Fixed `KeyError: 'piscinexa'` in `config_flow.py` by removing dynamic translation access.

---

### [1.0.12] - 2025-04-15

#### Changed
- Improved performance of sensor updates.
- Updated documentation for better clarity.

---

### [1.0.11] - 2025-03-10

#### Fixed
- Resolved issue with power sensor initialization.
- Fixed SyntaxError in `sensor.py` caused by invalid string in `PiscinexaTempsFiltrationRecommandeSensor` icon definition.

---

### [1.0.10] - 2025-02-20

#### Changed
- Added unit of measurement `mg/L` to sensors `pH Actuel` and `pH Cible` as per user request.

---

### [1.0.9] - 2025-02-15

#### Fixed
- Fixed translation error causing `TypeError: expected str, got NoneType` by removing `unit_of_measurement: null` from sensors without units in `en.json` and `fr.json`.

---

### [1.0.8] - 2025-02-10

#### Fixed
- Corrected missing or inconsistent units of measurement (`h`, `m³`, `°C`, `mg/L`, `W`, etc.) for all sensors by using `native_unit_of_measurement` and updating translations.

---

### [1.0.7] - 2025-02-05

#### Added
- Added new sensor "Temps de filtration effectué" to track the cumulative time (in hours) when the power sensor exceeds 10 W, indicating active filtration.

---

### [1.0.6] - 2025-02-01

#### Changed
- Renamed "Temps de filtration" sensor to "Temps de filtration recommandé" to better reflect its purpose.

---

### [1.0.5] - 2025-01-28

#### Added
- Added state change subscriptions to dynamically update sensors (`PiscinexaTemperatureSensor`, `PiscinexaPhSensor`, `PiscinexaChloreSensor`, `PiscinexaPoolStateSensor`, etc.) when dependent sensors or inputs change.

---

### [1.0.4] - 2025-01-20

#### Added
- Added `PiscinexaPoolStateSensor` to evaluate the overall pool state (temperature, chlorine, pH, filtration time) and indicate if swimming is allowed.

---

### [1.0.3] - 2025-01-15

#### Added
- Added `issue_tracker` field in `manifest.json` to direct users to GitHub issues.
- Added `hacs` field in `hacs.json` to specify minimum HACS version.

#### Fixed
- Updated `sw_version` to `1.0.2` in entity `DeviceInfo` for consistency with `manifest.json`.

---

### [1.0.2] - 2025-01-10

#### Added
- Added MIT License (`LICENSE`) to clarify usage terms.

---

### [1.0.1] - 2025-01-05

#### Added
- Added English translations (`translations/en.json`) to support multilingual users.
- Added `CHANGELOG.md` to document versions and changes.

---

### [1.0.0] - 2025-04-01

#### Added
- Initial release of the Piscinexa integration for Home Assistant.
- Support for managing pool water quality (pH, chlorine, temperature, volume).
- Features include:
  - Calculation of water volume based on pool dimensions.
  - Recommended filtration time based on temperature.
  - Calculation of pH and chlorine amounts to add.
  - Integrated log sensor (`sensor.piscinexa_log`).
  - Adjustable input numbers via the UI.
  - Custom services: `piscinexa.test_calcul` and `piscinexa.reset_valeurs`.
  - Buttons integrated into the interface.
  - Example dashboard YAML files (`piscine_dashboard_custom_component.yaml` and `piscine_dashboard_multi.yaml`).
- Configuration flow to set up pool type, dimensions, and sensor or manual inputs for pH, chlorine, temperature, and power.
- French translations (`translations/fr.json`) for configuration and entities.
- Support for square and round pools.
- Integration with HACS via `hacs.json`.
