/**
 * Carte Lovelace « Piscinexa » (custom:piscinexa-card).
 * Découvre les entités via piscinexa/pools (registre), sans entity_id personnel.
 */
const CARD_TAG = "piscinexa-card";
const EDITOR_TAG = "piscinexa-card-editor";
const DOMAIN = "piscinexa";

const I18N = {
  en: {
    title: "Piscinexa",
    pickPool: "Pool",
    noPool: "No Piscinexa pool yet.",
    temperature: "Water temperature",
    volume: "Volume",
    ph: "Current pH",
    phTarget: "Target pH",
    chlorine: "Current chlorine",
    chlorineTarget: "Target chlorine",
    adjustTargets: "Adjust targets",
    saveTargets: "Save targets",
    phPlus: "pH+ to add",
    phMinus: "pH- to add",
    chlorineAdd: "Chlorine to add",
    filtration: "Filtration",
    filtrationDone: "Filtration done",
    poolType: "Pool type",
    status: "Status",
    alerts: "Alerts",
    noAlert: "No alert",
    phState: "pH status",
    chlorineState: "Chlorine status",
    tempState: "Temperature status",
    phTreatment: "pH treatment",
    chlorineTreatment: "Chlorine treatment",
    power: "Power",
    test: "Recalculate",
    reset: "Reset values",
    apply: "Apply treatment",
    treatmentType: "Type",
    treatmentForm: "Form",
    quantity: "Quantity",
    unavailable: "Unavailable",
    editorTitle: "Title (optional)",
    editorPool: "Pool",
    editorAuto: "First available pool",
    editorActions: "Show action buttons",
    cardName: "Piscinexa",
    cardDesc: "Pool overview: pH, chlorine, temperature, doses and actions",
    error: "Action failed",
    loading: "Loading…",
  },
  fr: {
    title: "Piscinexa",
    pickPool: "Piscine",
    noPool: "Aucune piscine Piscinexa.",
    temperature: "Température de l'eau",
    volume: "Volume",
    ph: "pH actuel",
    phTarget: "pH cible",
    chlorine: "Chlore actuel",
    chlorineTarget: "Chlore cible",
    adjustTargets: "Ajuster les cibles",
    saveTargets: "Enregistrer les cibles",
    phPlus: "pH+ à ajouter",
    phMinus: "pH- à ajouter",
    chlorineAdd: "Chlore à ajouter",
    filtration: "Filtration",
    filtrationDone: "Filtration effectuée",
    poolType: "Type de piscine",
    status: "État",
    alerts: "Alertes",
    noAlert: "Aucune alerte",
    phState: "État pH",
    chlorineState: "État chlore",
    tempState: "État température",
    phTreatment: "Traitement pH",
    chlorineTreatment: "Traitement chlore",
    power: "Puissance",
    test: "Recalculer",
    reset: "Réinitialiser",
    apply: "Appliquer le traitement",
    treatmentType: "Type",
    treatmentForm: "Forme",
    quantity: "Quantité",
    unavailable: "Indisponible",
    editorTitle: "Titre (facultatif)",
    editorPool: "Piscine",
    editorAuto: "Première piscine disponible",
    editorActions: "Afficher les boutons d'action",
    cardName: "Piscinexa",
    cardDesc: "Vue piscine : pH, chlore, température, doses et actions",
    error: "L'action a échoué",
    loading: "Chargement…",
  },
};

const SUFFIXES = {
  volume: ["sensor", "_volume_eau"],
  filtration_recommended: ["sensor", "_temps_filtration_recommande"],
  filtration_done: ["sensor", "_temps_filtration_effectue"],
  temperature: ["sensor", "_temperature"],
  ph: ["sensor", "_ph"],
  ph_plus: ["sensor", "_ph_plus_ajouter"],
  ph_minus: ["sensor", "_ph_minus_ajouter"],
  ph_target: ["sensor", "_ph_target"],
  chlorine: ["sensor", "_chlore"],
  chlorine_target: ["sensor", "_chlore_target"],
  chlorine_add: ["sensor", "_chlore_a_ajouter"],
  pool_state: ["sensor", "_pool_state"],
  ph_treatment: ["sensor", "_ph_treatment"],
  chlorine_treatment: ["sensor", "_chlore_treatment"],
  chlorine_state: ["sensor", "_etat_chlore"],
  ph_state: ["sensor", "_etat_ph"],
  temperature_state: ["sensor", "_etat_temperature"],
  pool_type: ["sensor", "_pool_type"],
  power: ["sensor", "_conso_puissance"],
  number_ph_target: ["number", "_number_ph_target"],
  number_chlore_target: ["number", "_number_chlore_target"],
  ph_problem: ["binary_sensor", "_ph_problem"],
  chlore_problem: ["binary_sensor", "_chlore_problem"],
  filtration_problem: ["binary_sensor", "_filtration_problem"],
};

function langOf(hass) {
  const raw = (hass && (hass.language || (hass.locale && hass.locale.language))) || "en";
  const code = String(raw).toLowerCase().split(/[-_]/)[0];
  return code === "fr" ? "fr" : "en";
}

function t(hass, key) {
  const pack = I18N[langOf(hass)] || I18N.en;
  return pack[key] || I18N.en[key] || key;
}

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function stateOf(hass, entityId) {
  return hass && entityId && hass.states ? hass.states[entityId] || null : null;
}

function display(hass, entityId) {
  const st = stateOf(hass, entityId);
  if (!st || st.state === "unknown" || st.state === "unavailable") {
    return { text: t(hass, "unavailable"), unit: "", raw: "" };
  }
  const unit = (st.attributes && st.attributes.unit_of_measurement) || "";
  return { text: String(st.state), unit, raw: String(st.state) };
}

function poolsFromRegistry(hass) {
  const entities = (hass && hass.entities) || {};
  const byEntry = {};
  Object.keys(entities).forEach((entityId) => {
    const info = entities[entityId] || {};
    if (info.platform !== DOMAIN) return;
    const entryId = info.config_entry_id;
    const uniqueId = String(info.unique_id || "");
    if (!entryId || !uniqueId.startsWith(entryId)) return;
    if (!byEntry[entryId]) {
      byEntry[entryId] = { entry_id: entryId, name: "", title: "", entities: {} };
    }
    Object.keys(SUFFIXES).forEach((key) => {
      const [platform, suffix] = SUFFIXES[key];
      if (uniqueId === `${entryId}${suffix}` && entityId.startsWith(`${platform}.`)) {
        byEntry[entryId].entities[key] = entityId;
      }
    });
  });
  return Object.values(byEntry).map((pool) => {
    const stateEnt = pool.entities.pool_state && hass.states[pool.entities.pool_state];
    const friendly = stateEnt && stateEnt.attributes && stateEnt.attributes.friendly_name;
    pool.name = friendly ? String(friendly).replace(/\s+État de la piscine$/i, "").replace(/\s+Pool state$/i, "") : pool.entry_id;
    pool.title = pool.name;
    return pool;
  });
}

async function loadPools(hass) {
  if (hass && hass.connection && typeof hass.connection.sendMessagePromise === "function") {
    try {
      const result = await hass.connection.sendMessagePromise({ type: "piscinexa/pools" });
      if (result && Array.isArray(result.pools) && result.pools.length) return result.pools;
    } catch (_err) {
      /* repli registre frontend */
    }
  }
  return poolsFromRegistry(hass);
}

function pickPool(pools, entryId) {
  if (!pools.length) return null;
  if (entryId) {
    const found = pools.find((pool) => pool.entry_id === entryId);
    if (found) return found;
  }
  return pools[0];
}

function num(hass, entityId) {
  const raw = display(hass, entityId).raw;
  const value = Number(raw);
  return Number.isFinite(value) ? value : null;
}

function overviewStatus(hass, ents) {
  const issues = [];
  const temp = num(hass, ents.temperature);
  const ph = num(hass, ents.ph);
  const chlorine = num(hass, ents.chlorine);
  const fr = langOf(hass) === "fr";
  if (temp === null) issues.push(fr ? "Température indisponible" : "Temperature unavailable");
  else if (temp < 22) issues.push(fr ? "Température trop froide" : "Water too cold");
  else if (temp > 28) issues.push(fr ? "Température trop chaude" : "Water too hot");
  if (chlorine === null) issues.push(fr ? "Chlore indisponible" : "Chlorine unavailable");
  else if (chlorine < 1) issues.push(fr ? "Chlore trop bas" : "Chlorine too low");
  else if (chlorine > 3) issues.push(fr ? "Chlore trop élevé" : "Chlorine too high");
  if (ph === null) issues.push(fr ? "pH indisponible" : "pH unavailable");
  else if (ph < 7.2) issues.push(fr ? "pH trop bas" : "pH too low");
  else if (ph > 7.6) issues.push(fr ? "pH trop élevé" : "pH too high");
  if (!issues.length) return { text: fr ? "Baignade autorisée" : "Swimming allowed", alert: false };
  return { text: issues.join(", "), alert: true };
}

const CARD_CSS = `
  :host { display: block; }
  ha-card { padding: 16px; }
  .head { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
  .head ha-icon { color: var(--primary-color); --mdc-icon-size: 28px; }
  .title { font-size: 18px; font-weight: 600; }
  .sub { margin-left: auto; font-size: 12px; opacity: 0.7; }
  .status { border-radius: 12px; padding: 10px 12px; margin-bottom: 12px; background: var(--secondary-background-color); }
  .status.alert { background: color-mix(in srgb, var(--error-color, #f44336) 16%, var(--card-background-color)); }
  .status.ok { background: color-mix(in srgb, var(--success-color, #4caf50) 16%, var(--card-background-color)); }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 8px; }
  .tile { background: var(--secondary-background-color); border-radius: 12px; padding: 10px; }
  .tile .lbl { font-size: 11px; opacity: 0.7; }
  .tile .val { font-size: 20px; font-weight: 700; margin-top: 2px; }
  .tile .unit { font-size: 12px; font-weight: 500; opacity: 0.7; margin-left: 3px; }
  .section { margin-top: 12px; }
  .section h3 { margin: 0 0 8px; font-size: 13px; font-weight: 600; opacity: 0.8; }
  .row { display: flex; justify-content: space-between; gap: 8px; font-size: 13px; padding: 4px 0; }
  .actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
  button, select, input { font: inherit; }
  button {
    border: none; border-radius: 10px; padding: 8px 12px; cursor: pointer;
    background: var(--primary-color); color: var(--text-primary-color, #fff);
  }
  button.secondary { background: var(--secondary-background-color); color: var(--primary-text-color); }
  .form { display: grid; grid-template-columns: 1fr 1fr minmax(70px, 90px) auto; gap: 6px; margin-top: 8px; }
  .form button { white-space: nowrap; }
  .form select, .form input {
    border: 1px solid var(--divider-color); border-radius: 8px; padding: 6px 8px;
    background: var(--card-background-color); color: var(--primary-text-color);
  }
  .empty { opacity: 0.65; padding: 8px 0; }
  .err { color: var(--error-color, #f44336); font-size: 12px; margin-top: 8px; }
  @media (max-width: 520px) { .form { grid-template-columns: 1fr; } }
`;

class PiscinexaCard extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._config = {};
    this._pools = [];
    this._error = "";
    this._busy = false;
    this._loaded = false;
    this.attachShadow({ mode: "open" });
  }

  static getStubConfig() {
    return { type: `custom:${CARD_TAG}`, show_actions: true };
  }

  static async getConfigElement() {
    return document.createElement(EDITOR_TAG);
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    this._config = { show_actions: true, ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._refreshPools();
    this._render();
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, min_rows: 4 };
  }

  async _refreshPools() {
    if (!this._hass) return;
    const pools = await loadPools(this._hass);
    const key = JSON.stringify(pools.map((p) => [p.entry_id, p.name, p.entities]));
    if (key !== this._poolsKey) {
      this._pools = pools;
      this._poolsKey = key;
      this._loaded = true;
      this._render();
    } else {
      this._loaded = true;
    }
  }

  _pool() {
    return pickPool(this._pools, this._config.entry_id);
  }

  async _setNumber(entityId, value) {
    if (!this._hass || !entityId) return;
    this._busy = true;
    this._error = "";
    this._render();
    try {
      await this._hass.callService("number", "set_value", { entity_id: entityId, value });
    } catch (err) {
      this._error = (err && err.message) || t(this._hass, "error");
    }
    this._busy = false;
    this._render();
  }

  async _call(service, data) {
    if (!this._hass || this._busy) return;
    this._busy = true;
    this._error = "";
    this._render();
    try {
      await this._hass.callService(DOMAIN, service, data);
    } catch (err) {
      this._error = (err && err.message) || t(this._hass, "error");
    }
    this._busy = false;
    this._render();
  }

  _onClick(ev) {
    const btn = ev.target.closest("button");
    if (!btn) return;
    const pool = this._pool();
    if (!pool) return;
    if (btn.dataset.action === "test") this._call("test_calcul", { name: pool.name });
    if (btn.dataset.action === "reset") this._call("reset_valeurs", { name: pool.name });
    if (btn.dataset.action === "save-targets") {
      const pool = this._pool();
      if (!pool) return;
      const phInput = this.shadowRoot.querySelector("[data-ph-target]");
      const clInput = this.shadowRoot.querySelector("[data-cl-target]");
      const ph = Number(phInput && phInput.value);
      const cl = Number(clInput && clInput.value);
      if (pool.entities.number_ph_target && Number.isFinite(ph)) {
        this._setNumber(pool.entities.number_ph_target, ph);
      }
      if (pool.entities.number_chlore_target && Number.isFinite(cl)) {
        this._setNumber(pool.entities.number_chlore_target, cl);
      }
      return;
    }
    if (btn.dataset.action === "apply") {
      const type = this.shadowRoot.querySelector("[data-treat-type]");
      const form = this.shadowRoot.querySelector("[data-treat-form]");
      const qty = this.shadowRoot.querySelector("[data-treat-qty]");
      const quantity = Number(qty && qty.value);
      if (!Number.isFinite(quantity) || quantity <= 0) return;
      this._call("apply_treatment", {
        name: pool.name,
        treatment_type: type ? type.value : "Chlore",
        treatment_form: form ? form.value : "Liquide",
        quantity,
      });
    }
  }

  _tile(label, entityId) {
    const value = display(this._hass, entityId);
    return `<div class="tile"><div class="lbl">${esc(label)}</div><div class="val">${esc(value.text)}<span class="unit">${esc(value.unit)}</span></div></div>`;
  }

  _row(label, entityId) {
    const value = display(this._hass, entityId);
    const unit = value.unit ? ` ${value.unit}` : "";
    return `<div class="row"><span>${esc(label)}</span><strong>${esc(value.text)}${esc(unit)}</strong></div>`;
  }

  _render() {
    if (!this.shadowRoot) return;
    const hass = this._hass;
    const pool = this._pool();
    const title = this._config.title || (pool && pool.name) || t(hass, "title");
    if (!hass) {
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card><div class="empty">${esc(t(null, "loading"))}</div></ha-card>`;
      return;
    }
    if (!this._loaded) {
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card><div class="empty">${esc(t(hass, "loading"))}</div></ha-card>`;
      return;
    }
    if (!pool) {
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card>
        <div class="head"><ha-icon icon="mdi:pool"></ha-icon><div class="title">${esc(title)}</div></div>
        <div class="empty">${esc(t(hass, "noPool"))}</div>
      </ha-card>`;
      return;
    }
    const ents = pool.entities || {};
    const status = overviewStatus(hass, ents);
    const alert = status.alert;
    const showActions = this._config.show_actions !== false;
    const renderKey = JSON.stringify([
      title, pool.entry_id, langOf(hass), this._error, this._busy, showActions,
      Object.keys(ents).map((key) => [key, display(hass, ents[key]).text, display(hass, ents[key]).unit]),
    ]);
    if (this._renderKey === renderKey && this.shadowRoot.querySelector("ha-card")) return;
    this._renderKey = renderKey;
    this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card>
      <div class="head">
        <ha-icon icon="mdi:pool"></ha-icon>
        <div class="title">${esc(title)}</div>
        <div class="sub">${esc(pool.name)}</div>
      </div>
      <div class="status ${alert ? "alert" : "ok"}">${esc(status.text)}</div>
      <div class="grid">
        ${this._tile(t(hass, "temperature"), ents.temperature)}
        ${this._tile(t(hass, "volume"), ents.volume)}
        ${this._tile(t(hass, "ph"), ents.ph)}
        ${this._tile(t(hass, "phTarget"), ents.ph_target)}
        ${this._tile(t(hass, "chlorine"), ents.chlorine)}
        ${this._tile(t(hass, "chlorineTarget"), ents.chlorine_target)}
      </div>
      <div class="section">
        <h3>${esc(t(hass, "adjustTargets"))}</h3>
        <div class="form">
          <input data-ph-target type="number" min="6" max="8.5" step="0.1" value="${esc(display(hass, ents.number_ph_target || ents.ph_target).raw || "7.4")}" aria-label="${esc(t(hass, "phTarget"))}">
          <input data-cl-target type="number" min="0" max="10" step="0.1" value="${esc(display(hass, ents.number_chlore_target || ents.chlorine_target).raw || "2.0")}" aria-label="${esc(t(hass, "chlorineTarget"))}">
          <button type="button" data-action="save-targets">${esc(t(hass, "saveTargets"))}</button>
        </div>
      </div>
      <div class="section">
        <h3>${esc(t(hass, "alerts"))}</h3>
        ${this._row(t(hass, "phPlus"), ents.ph_plus)}
        ${this._row(t(hass, "phMinus"), ents.ph_minus)}
        ${this._row(t(hass, "chlorineAdd"), ents.chlorine_add)}
        ${this._row(t(hass, "phTreatment"), ents.ph_treatment)}
        ${this._row(t(hass, "chlorineTreatment"), ents.chlorine_treatment)}
        ${this._row(t(hass, "filtration"), ents.filtration_recommended)}
        ${this._row(t(hass, "filtrationDone"), ents.filtration_done)}
        ${this._row(t(hass, "poolType"), ents.pool_type)}
        ${this._row(t(hass, "phState"), ents.ph_state)}
        ${this._row(t(hass, "chlorineState"), ents.chlorine_state)}
        ${this._row(t(hass, "tempState"), ents.temperature_state)}
        ${ents.power ? this._row(t(hass, "power"), ents.power) : ""}
      </div>
      ${showActions ? `<div class="actions">
        <button type="button" data-action="test">${esc(t(hass, "test"))}</button>
        <button type="button" class="secondary" data-action="reset">${esc(t(hass, "reset"))}</button>
      </div>
      <div class="form">
        <select data-treat-type>
          <option value="pH+">pH+</option>
          <option value="pH-">pH-</option>
          <option value="Chlore">${esc(t(hass, "chlorine"))}</option>
        </select>
        <select data-treat-form>
          <option>Liquide</option>
          <option>Granulés</option>
          <option>Poudre</option>
          <option>Pastille lente</option>
          <option>Chlore choc (poudre)</option>
        </select>
        <input data-treat-qty type="number" min="0.1" step="0.1" value="1" aria-label="${esc(t(hass, "quantity"))}">
        <button type="button" data-action="apply">${esc(t(hass, "apply"))}</button>
      </div>` : ""}
      ${this._error ? `<div class="err">${esc(this._error)}</div>` : ""}
    </ha-card>`;
    this.shadowRoot.querySelector("ha-card").onclick = (ev) => this._onClick(ev);
  }
}

class PiscinexaCardEditor extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._config = {};
    this._pools = [];
    this.attachShadow({ mode: "open" });
  }

  set hass(hass) {
    this._hass = hass;
    this._load();
  }

  setConfig(config) {
    this._config = { show_actions: true, ...(config || {}) };
    this._render();
  }

  async _load() {
    if (!this._hass) return;
    this._pools = await loadPools(this._hass);
    this._render();
  }

  _emit() {
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
  }

  _render() {
    const hass = this._hass;
    const options = [`<option value="">${esc(t(hass, "editorAuto"))}</option>`]
      .concat(this._pools.map((pool) => {
        const selected = this._config.entry_id === pool.entry_id ? " selected" : "";
        return `<option value="${esc(pool.entry_id)}"${selected}>${esc(pool.name)}</option>`;
      }))
      .join("");
    this.shadowRoot.innerHTML = `
      <style>
        .editor { display: flex; flex-direction: column; gap: 12px; padding: 8px 0; }
        label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; }
        input, select { font: inherit; padding: 8px; border-radius: 8px; border: 1px solid var(--divider-color);
          background: var(--card-background-color); color: var(--primary-text-color); }
        .row { flex-direction: row; align-items: center; gap: 8px; }
      </style>
      <div class="editor">
        <label>${esc(t(hass, "editorTitle"))}
          <input data-field="title" type="text" value="${esc(this._config.title || "")}">
        </label>
        <label>${esc(t(hass, "editorPool"))}
          <select data-field="entry_id">${options}</select>
        </label>
        <label class="row">
          <input data-field="show_actions" type="checkbox" ${this._config.show_actions !== false ? "checked" : ""}>
          ${esc(t(hass, "editorActions"))}
        </label>
      </div>`;
    this.shadowRoot.querySelector("[data-field=title]").addEventListener("change", (ev) => {
      this._config = { ...this._config, title: ev.target.value };
      this._emit();
    });
    this.shadowRoot.querySelector("[data-field=entry_id]").addEventListener("change", (ev) => {
      const next = { ...this._config };
      if (ev.target.value) next.entry_id = ev.target.value;
      else delete next.entry_id;
      this._config = next;
      this._emit();
    });
    this.shadowRoot.querySelector("[data-field=show_actions]").addEventListener("change", (ev) => {
      this._config = { ...this._config, show_actions: ev.target.checked };
      this._emit();
    });
  }
}

if (!customElements.get(CARD_TAG)) customElements.define(CARD_TAG, PiscinexaCard);
if (!customElements.get(EDITOR_TAG)) customElements.define(EDITOR_TAG, PiscinexaCardEditor);
window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === CARD_TAG)) {
  window.customCards.push({
    type: CARD_TAG,
    name: "Piscinexa",
    description: "Pool overview: pH, chlorine, temperature, doses and actions",
    preview: true,
    documentationURL: "https://github.com/XAV59213/piscinexa",
  });
}
