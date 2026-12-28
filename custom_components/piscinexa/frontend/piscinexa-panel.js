/**
 * Panneau latéral « Piscinexa » pour Home Assistant.
 * Vue d'ensemble des piscines, entités découvertes via piscinexa/pools.
 */
(() => {
  const DOMAIN = "piscinexa";
  const I18N = {
    en: {
      title: "Piscinexa",
      subtitle: "Pool dashboard",
      pickPool: "Pool",
      noPool: "No Piscinexa pool yet.",
      noPoolHint: "Add the Piscinexa integration, then reload this page.",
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
      filtration: "Recommended filtration",
      filtrationDone: "Filtration done",
      poolType: "Pool type",
      status: "Pool status",
      alerts: "Alerts and status",
      phState: "pH status",
      chlorineState: "Chlorine status",
      tempState: "Temperature status",
      phTreatment: "pH treatment",
      chlorineTreatment: "Chlorine treatment",
      power: "Pump power",
      test: "Recalculate",
      reset: "Reset values",
      apply: "Apply treatment",
      treatmentType: "Treatment type",
      treatmentForm: "Product form",
      quantity: "Quantity",
      unavailable: "Unavailable",
      error: "Action failed",
      loading: "Loading…",
      menu: "Menu",
      actions: "Actions",
      doses: "Dose advice",
      measures: "Measurements",
    },
    fr: {
      title: "Piscinexa",
      subtitle: "Tableau de bord piscine",
      pickPool: "Piscine",
      noPool: "Aucune piscine Piscinexa.",
      noPoolHint: "Ajoutez l'intégration Piscinexa, puis rechargez cette page.",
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
      filtration: "Filtration recommandée",
      filtrationDone: "Filtration effectuée",
      poolType: "Type de piscine",
      status: "État de la piscine",
      alerts: "Alertes et états",
      phState: "État pH",
      chlorineState: "État chlore",
      tempState: "État température",
      phTreatment: "Traitement pH",
      chlorineTreatment: "Traitement chlore",
      power: "Puissance pompe",
      test: "Recalculer",
      reset: "Réinitialiser",
      apply: "Appliquer le traitement",
      treatmentType: "Type de traitement",
      treatmentForm: "Forme du produit",
      quantity: "Quantité",
      unavailable: "Indisponible",
      error: "L'action a échoué",
      loading: "Chargement…",
      menu: "Menu",
      actions: "Actions",
      doses: "Conseils de dosage",
      measures: "Mesures",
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

  function entsNeed(pool, key) {
    return Boolean(pool && pool.entities && pool.entities[key]);
  }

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
  function icon(name) {
    return `<ha-icon icon="${esc(name)}"></ha-icon>`;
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
  function num(hass, entityId) {
    const value = Number(display(hass, entityId).raw);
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
  function poolsFromRegistry(hass) {
    const entities = (hass && hass.entities) || {};
    const byEntry = {};
    Object.keys(entities).forEach((entityId) => {
      const info = entities[entityId] || {};
      if (info.platform !== DOMAIN) return;
      const entryId = info.config_entry_id;
      const uniqueId = String(info.unique_id || "");
      if (!entryId || !uniqueId.startsWith(entryId)) return;
      if (!byEntry[entryId]) byEntry[entryId] = { entry_id: entryId, name: "", title: "", entities: {} };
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
      pool.name = friendly
        ? String(friendly).replace(/\s+État de la piscine$/i, "").replace(/\s+Pool state$/i, "")
        : pool.entry_id;
      pool.title = pool.name;
      return pool;
    });
  }
  async function loadPools(hass) {
    if (hass && hass.connection && typeof hass.connection.sendMessagePromise === "function") {
      try {
        const result = await hass.connection.sendMessagePromise({ type: "piscinexa/pools" });
        if (result && Array.isArray(result.pools)) return result.pools;
      } catch (_err) {
        /* repli registre frontend */
      }
    }
    return poolsFromRegistry(hass);
  }

  const PANEL_CSS = `
    :host { display: block; height: 100%; background: var(--primary-background-color); color: var(--primary-text-color); }
    .app { min-height: 100%; display: flex; flex-direction: column; }
    header {
      display: flex; align-items: center; gap: 12px; padding: 12px 16px;
      background: var(--app-header-background-color, var(--primary-color));
      color: var(--app-header-text-color, #fff);
    }
    header h1 { font-size: 20px; margin: 0; font-weight: 600; }
    header .sub { font-size: 12px; opacity: 0.85; }
    header button.menu {
      border: none; background: transparent; color: inherit; cursor: pointer; padding: 4px;
    }
    header select {
      margin-left: auto; font: inherit; border: none; border-radius: 8px; padding: 6px 10px;
      background: rgba(255,255,255,0.16); color: inherit;
    }
    main { padding: 16px; display: flex; flex-direction: column; gap: 16px; max-width: 1100px; width: 100%; box-sizing: border-box; margin: 0 auto; }
    .hero {
      border-radius: 16px; padding: 16px 18px; background: var(--card-background-color);
      box-shadow: var(--ha-card-box-shadow); border: 1px solid var(--divider-color);
    }
    .hero.alert { border-color: var(--error-color, #f44336); }
    .hero.ok { border-color: var(--success-color, #4caf50); }
    .hero .lbl { font-size: 12px; opacity: 0.7; }
    .hero .val { font-size: 18px; font-weight: 600; margin-top: 4px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }
    .tile {
      background: var(--card-background-color); border-radius: 16px; padding: 14px;
      box-shadow: var(--ha-card-box-shadow); border: 1px solid var(--divider-color);
    }
    .tile .lbl { font-size: 12px; opacity: 0.7; display: flex; align-items: center; gap: 6px; }
    .tile .val { font-size: 26px; font-weight: 700; margin-top: 6px; }
    .tile .unit { font-size: 13px; font-weight: 500; opacity: 0.7; margin-left: 4px; }
    .card {
      background: var(--card-background-color); border-radius: 16px; padding: 16px;
      box-shadow: var(--ha-card-box-shadow); border: 1px solid var(--divider-color);
    }
    .card h2 { margin: 0 0 10px; font-size: 15px; }
    .row { display: flex; justify-content: space-between; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--divider-color); font-size: 14px; }
    .row:last-child { border-bottom: none; }
    .actions { display: flex; flex-wrap: wrap; gap: 8px; }
    button.act {
      border: none; border-radius: 10px; padding: 10px 14px; cursor: pointer; font: inherit;
      background: var(--primary-color); color: var(--text-primary-color, #fff);
    }
    button.act.secondary { background: var(--secondary-background-color); color: var(--primary-text-color); }
    .form { display: grid; grid-template-columns: 1fr 1fr 110px auto; gap: 8px; margin-top: 12px; }
    .form select, .form input {
      font: inherit; border: 1px solid var(--divider-color); border-radius: 8px; padding: 8px;
      background: var(--card-background-color); color: var(--primary-text-color);
    }
    .empty { padding: 32px 8px; text-align: center; opacity: 0.75; }
    .err { color: var(--error-color, #f44336); }
    .two { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 800px) {
      .two, .form { grid-template-columns: 1fr; }
      header { flex-wrap: wrap; }
      header select { margin-left: 0; width: 100%; }
    }
  `;

  class PiscinexaPanel extends HTMLElement {
    constructor() {
      super();
      this._hass = null;
      this._narrow = false;
      this._panel = null;
      this._pools = [];
      this._entryId = "";
      this._error = "";
      this._busy = false;
      this._loaded = false;
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>${PANEL_CSS}</style><div class="app"></div>`;
      this._root = this.shadowRoot.querySelector(".app");
      this._root.addEventListener("click", (ev) => this._onClick(ev));
      this._root.addEventListener("change", (ev) => this._onChange(ev));
    }

    set hass(value) {
      this._hass = value;
      this._refreshPools();
      this._render();
    }
    set narrow(value) {
      this._narrow = Boolean(value);
      this._render();
    }
    set panel(value) {
      this._panel = value;
      this._render();
    }

    async _refreshPools() {
      if (!this._hass) return;
      const pools = await loadPools(this._hass);
      const key = JSON.stringify(pools.map((p) => [p.entry_id, p.name, p.entities]));
      if (key !== this._poolsKey) {
        this._pools = pools;
        this._poolsKey = key;
        if (!this._entryId && pools[0]) this._entryId = pools[0].entry_id;
        if (this._entryId && !pools.some((p) => p.entry_id === this._entryId) && pools[0]) {
          this._entryId = pools[0].entry_id;
        }
      }
      this._loaded = true;
      this._render();
    }

    _pool() {
      return this._pools.find((pool) => pool.entry_id === this._entryId) || this._pools[0] || null;
    }

    _onChange(ev) {
      if (ev.target && ev.target.dataset.pool === "1") {
        this._entryId = ev.target.value;
        this._render();
      }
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
      if (btn.dataset.action === "menu") {
        this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true }));
        return;
      }
      const pool = this._pool();
      if (!pool) return;
      if (btn.dataset.action === "test") this._call("test_calcul", { name: pool.name });
      if (btn.dataset.action === "reset") this._call("reset_valeurs", { name: pool.name });
      if (btn.dataset.action === "save-targets") {
        const phInput = this._root.querySelector("[data-ph-target]");
        const clInput = this._root.querySelector("[data-cl-target]");
        const ph = Number(phInput && phInput.value);
        const cl = Number(clInput && clInput.value);
        if (entsNeed(pool, "number_ph_target") && Number.isFinite(ph)) {
          this._setNumber(pool.entities.number_ph_target, ph);
        }
        if (entsNeed(pool, "number_chlore_target") && Number.isFinite(cl)) {
          this._setNumber(pool.entities.number_chlore_target, cl);
        }
        return;
      }
      if (btn.dataset.action === "apply") {
        const type = this._root.querySelector("[data-treat-type]");
        const form = this._root.querySelector("[data-treat-form]");
        const qty = this._root.querySelector("[data-treat-qty]");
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

    _tile(label, entityId, iconName) {
      const value = display(this._hass, entityId);
      return `<div class="tile"><div class="lbl">${icon(iconName)} ${esc(label)}</div><div class="val">${esc(value.text)}<span class="unit">${esc(value.unit)}</span></div></div>`;
    }
    _row(label, entityId) {
      const value = display(this._hass, entityId);
      const unit = value.unit ? ` ${value.unit}` : "";
      return `<div class="row"><span>${esc(label)}</span><strong>${esc(value.text)}${esc(unit)}</strong></div>`;
    }

    _render() {
      const hass = this._hass;
      const title = (this._panel && (this._panel.title || (this._panel.config && this._panel.config.title))) || t(hass, "title");
      const pool = this._pool();
      const menuBtn = this._narrow
        ? `<button type="button" class="menu" data-action="menu" aria-label="${esc(t(hass, "menu"))}">${icon("mdi:menu")}</button>`
        : "";
      const selector = this._pools.length > 1
        ? `<select data-pool="1" aria-label="${esc(t(hass, "pickPool"))}">${this._pools.map((item) => `<option value="${esc(item.entry_id)}"${item.entry_id === (pool && pool.entry_id) ? " selected" : ""}>${esc(item.name)}</option>`).join("")}</select>`
        : "";

      if (!hass || !this._loaded) {
        this._root.innerHTML = `<header>${menuBtn}<div><h1>${esc(title)}</h1><div class="sub">${esc(t(hass, "subtitle"))}</div></div></header><main><div class="empty">${esc(t(hass, "loading"))}</div></main>`;
        return;
      }
      if (!pool) {
        this._root.innerHTML = `<header>${menuBtn}<div><h1>${esc(title)}</h1><div class="sub">${esc(t(hass, "subtitle"))}</div></div></header><main><div class="empty">${esc(t(hass, "noPool"))}<br>${esc(t(hass, "noPoolHint"))}</div></main>`;
        return;
      }
      const ents = pool.entities || {};
      const status = overviewStatus(hass, ents);
      const alert = status.alert;
      const renderKey = JSON.stringify([
        title, pool.entry_id, this._narrow, langOf(hass), this._error, this._busy,
        this._pools.map((item) => item.entry_id),
        Object.keys(ents).map((key) => [key, display(hass, ents[key]).text, display(hass, ents[key]).unit]),
      ]);
      if (this._renderKey === renderKey && this._root.querySelector("main")) return;
      this._renderKey = renderKey;
      this._root.innerHTML = `
        <header>
          ${menuBtn}
          ${icon("mdi:pool")}
          <div><h1>${esc(title)}</h1><div class="sub">${esc(pool.name)} · ${esc(t(hass, "subtitle"))}</div></div>
          ${selector}
        </header>
        <main>
          <div class="hero ${alert ? "alert" : "ok"}">
            <div class="lbl">${esc(t(hass, "status"))}</div>
            <div class="val">${esc(status.text)}</div>
          </div>
          <div class="grid">
            ${this._tile(t(hass, "temperature"), ents.temperature, "mdi:thermometer")}
            ${this._tile(t(hass, "volume"), ents.volume, "mdi:cube-outline")}
            ${this._tile(t(hass, "ph"), ents.ph, "mdi:water")}
            ${this._tile(t(hass, "phTarget"), ents.ph_target, "mdi:target")}
            ${this._tile(t(hass, "chlorine"), ents.chlorine, "mdi:water-check")}
            ${this._tile(t(hass, "chlorineTarget"), ents.chlorine_target, "mdi:target")}
          </div>
          <div class="card">
            <h2>${esc(t(hass, "adjustTargets"))}</h2>
            <div class="form">
              <input data-ph-target type="number" min="6" max="8.5" step="0.1" value="${esc(display(hass, ents.number_ph_target || ents.ph_target).raw || "7.4")}" aria-label="${esc(t(hass, "phTarget"))}">
              <input data-cl-target type="number" min="0" max="10" step="0.1" value="${esc(display(hass, ents.number_chlore_target || ents.chlorine_target).raw || "2.0")}" aria-label="${esc(t(hass, "chlorineTarget"))}">
              <button type="button" class="act" data-action="save-targets">${esc(t(hass, "saveTargets"))}</button>
            </div>
          </div>
          <div class="two">
            <div class="card">
              <h2>${esc(t(hass, "doses"))}</h2>
              ${this._row(t(hass, "phPlus"), ents.ph_plus)}
              ${this._row(t(hass, "phMinus"), ents.ph_minus)}
              ${this._row(t(hass, "chlorineAdd"), ents.chlorine_add)}
              ${this._row(t(hass, "phTreatment"), ents.ph_treatment)}
              ${this._row(t(hass, "chlorineTreatment"), ents.chlorine_treatment)}
            </div>
            <div class="card">
              <h2>${esc(t(hass, "alerts"))}</h2>
              ${this._row(t(hass, "phState"), ents.ph_state)}
              ${this._row(t(hass, "chlorineState"), ents.chlorine_state)}
              ${this._row(t(hass, "tempState"), ents.temperature_state)}
              ${this._row(t(hass, "filtration"), ents.filtration_recommended)}
              ${this._row(t(hass, "filtrationDone"), ents.filtration_done)}
              ${this._row(t(hass, "poolType"), ents.pool_type)}
              ${ents.power ? this._row(t(hass, "power"), ents.power) : ""}
            </div>
          </div>
          <div class="card">
            <h2>${esc(t(hass, "actions"))}</h2>
            <div class="actions">
              <button type="button" class="act" data-action="test">${esc(t(hass, "test"))}</button>
              <button type="button" class="act secondary" data-action="reset">${esc(t(hass, "reset"))}</button>
            </div>
            <div class="form">
              <select data-treat-type aria-label="${esc(t(hass, "treatmentType"))}">
                <option value="pH+">pH+</option>
                <option value="pH-">pH-</option>
                <option value="Chlore">${esc(t(hass, "chlorine"))}</option>
              </select>
              <select data-treat-form aria-label="${esc(t(hass, "treatmentForm"))}">
                <option>Liquide</option>
                <option>Granulés</option>
                <option>Poudre</option>
                <option>Pastille lente</option>
                <option>Chlore choc (poudre)</option>
              </select>
              <input data-treat-qty type="number" min="0.1" step="0.1" value="1" aria-label="${esc(t(hass, "quantity"))}">
              <button type="button" class="act" data-action="apply">${esc(t(hass, "apply"))}</button>
            </div>
            ${this._error ? `<div class="err">${esc(this._error)}</div>` : ""}
          </div>
        </main>`;
    }
  }

  if (!customElements.get("piscinexa-panel")) customElements.define("piscinexa-panel", PiscinexaPanel);
})();
