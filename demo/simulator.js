// The simulator: a scenario, a whole year computed, and its explanation.
// ?example=<key> opens one of EXAMPLES already computed.  Relies on page.js
// and engine.js.

// ── Combobox ────────────────────────────────────────────────────────────────

const _combos = {};

// Searchable input over a hidden <select>; placeholderKey is an i18n key.
function makeCombobox(wrapId, selectId, placeholderKey) {
  const wrap = document.getElementById(wrapId);
  const sel  = document.getElementById(selectId);
  const input = document.createElement("input");
  input.type = "text";
  input.className = "combobox-input";
  input.autocomplete = "off";
  input.id = `${selectId}-input`;
  input.setAttribute("role", "combobox");
  input.setAttribute("aria-expanded", "false");
  input.disabled = sel.disabled;
  const dropdown = document.createElement("div");
  dropdown.className = "combobox-dropdown";
  dropdown.setAttribute("role", "listbox");
  wrap.insertBefore(input, sel);
  wrap.appendChild(dropdown);
  // The visible input is what a <label for=selectId> must point to.
  document.querySelector(`label[for="${selectId}"]`)?.setAttribute("for", input.id);

  let isOpen = false;
  let active = -1;
  const options = () => Array.from(sel.options).filter(o => o.value);
  const labelOf = val => options().find(o => o.value === val)?.textContent ?? "";

  function render(filter) {
    const q = (filter || "").toLowerCase();
    const matched = options().filter(o => o.textContent.toLowerCase().includes(q));
    dropdown.innerHTML = "";
    active = -1;
    if (matched.length === 0) {
      dropdown.innerHTML = `<div class="combobox-empty">${esc(t("form.noresult"))}</div>`;
      return;
    }
    for (const opt of matched.slice(0, 200)) {
      const div = document.createElement("div");
      div.className = "combobox-option" + (opt.value === sel.value ? " selected" : "");
      div.textContent = opt.textContent;
      div.dataset.value = opt.value;
      div.setAttribute("role", "option");
      div.addEventListener("mousedown", e => { e.preventDefault(); choose(opt.value); close(); });
      dropdown.appendChild(div);
    }
  }
  function choose(val) {
    sel.value = val;
    input.value = input.title = labelOf(val);
    sel.dispatchEvent(new Event("change"));
  }
  function open() {
    if (input.disabled || isOpen) return;
    isOpen = true;
    input.value = "";
    dropdown.classList.add("open");
    input.setAttribute("aria-expanded", "true");
    render("");
  }
  function close() {
    isOpen = false;
    dropdown.classList.remove("open");
    input.setAttribute("aria-expanded", "false");
    input.value = labelOf(sel.value);
  }
  function move(step) {
    const items = Array.from(dropdown.querySelectorAll(".combobox-option"));
    if (!items.length) return;
    items.forEach(el => el.classList.remove("active"));
    active = Math.max(0, Math.min(active + step, items.length - 1));
    items[active].classList.add("active");
    items[active].scrollIntoView({ block: "nearest" });
  }
  input.addEventListener("focus", open);
  input.addEventListener("input", () => { if (!isOpen) open(); render(input.value); });
  input.addEventListener("keydown", e => {
    if (e.key === "ArrowDown") { e.preventDefault(); open(); move(1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); open(); move(-1); }
    else if (e.key === "Enter") {
      e.preventDefault();
      const item = dropdown.querySelectorAll(".combobox-option")[active];
      if (item) choose(item.dataset.value);
      close();
    } else if (e.key === "Escape" || e.key === "Tab") close();
  });
  input.addEventListener("blur", () => setTimeout(close, 100));

  const combo = {
    enable() { input.disabled = false; input.value = labelOf(sel.value); },
    // Set the value without a change event, keeping the visible text in sync.
    set(val) { sel.value = options().some(o => o.value === val) ? val : ""; input.value = input.title = labelOf(sel.value); },
    refresh() { input.placeholder = t(placeholderKey); if (!isOpen) input.value = labelOf(sel.value); },
  };
  _combos[selectId] = combo;
  combo.refresh();
  return combo;
}

// ── Examples: each shows a different capability of the engine ───────────────

const EXAMPLES = [
  {
    key: "full_time",
    params: {
      ccnl: "metalmeccanico-federmeccanica", level: "C1", contract: "permanent", category: "operaio",
      part_time_pct: 100, seniority_months: 0, headcount: 200,
      regione: "IT-25", comune: "F205",
    },
  },
  {
    key: "part_time",
    params: {
      ccnl: "commercio-confcommercio", level: "4", contract: "permanent",
      part_time_pct: 60, seniority_months: 72, headcount: 50,
      regione: "IT-62", comune: "H501",
    },
  },
  {
    key: "apprentice",
    params: {
      ccnl: "metalmeccanico-federmeccanica", level: "C1", contract: "apprentice",
      apprentice_months: 12, track: "professionalizzante_36",
      part_time_pct: 100, seniority_months: 12, headcount: 200,
      regione: "IT-25", comune: "F205",
    },
  },
  {
    key: "domestic",
    params: {
      ccnl: "lavoro-domestico-non-convivente", level: "B", contract: "permanent",
      part_time_pct: 62.5, seniority_months: 0, headcount: 1,
    },
  },
];

// The worker and the employer in the form are those of an example, not of
// the visitor: they go away with its CCNL.
let _exampleFacts = false;

function runExample(ex) {
  fillForm(ex.params);
  _exampleFacts = true;
  compute(ex);
}

// The example the address names, or null: the home links here with it.
function linkedExample() {
  const key = new URLSearchParams(window.location.search).get("example");
  return EXAMPLES.find(ex => ex.key === key) ?? null;
}

// Keep the address on the example shown, so that it can be shared; a
// scenario of the visitor is never written in the address.
function nameExample(example) {
  const query = example ? `?example=${example.key}` : "";
  history.replaceState(null, "", window.location.pathname + query);
}

// Leave blank what an example said of its worker and employer.
function dropExampleFacts() {
  if (!_exampleFacts) return;
  _exampleFacts = false;
  document.getElementById("sel-contract").value = "permanent";
  setPartTime(100);
  for (const id of ["inp-apprentice-months", "inp-seniority", "inp-employees", "sel-work-province"]) {
    document.getElementById(id).value = "";
  }
  document.getElementById("chk-ivs").checked = false;
  _combos["sel-regione"].set("");
  _combos["sel-comune"].set("");
}

// From an example to an empty form, for the case of the visitor.
function startOwnCase() {
  dropExampleFacts();
  _combos["sel-ccnl"].set("");
  refreshLevels(document.getElementById("sel-level"), "");
  refreshCcnl("");
  updateApprentice("");
  _lastResult = _lastParams = _lastExample = null;
  nameExample(null);
  document.getElementById("calc-btn").disabled = true;
  for (const id of ["results", "stale-banner", "btn-own", "error-box", "err-form"]) show(id, false);
  show("results-empty", true);
  document.getElementById("sel-ccnl-input").focus();
}

// Put every parameter of a scenario in the form, so that what the form shows
// is what the calculation uses.
function fillForm(p) {
  _combos["sel-ccnl"].set(p.ccnl);
  refreshCcnl(p.ccnl);
  const levelSel = document.getElementById("sel-level");
  refreshLevels(levelSel, p.ccnl);
  levelSel.value = p.level;
  // A programmatic value fires no change event: the fields that hang on the
  // level follow the example, never the choice of the case before it.
  document.getElementById("sel-category").value = p.category ?? "";
  refreshSubsectors(levelSel.value);
  refreshCategory(levelSel.value);
  if (p.subsector !== undefined) document.getElementById("sel-subsector").value = p.subsector;
  document.getElementById("sel-contract").value = p.contract;
  setPartTime(p.part_time_pct ?? 100);
  document.getElementById("inp-apprentice-months").value = String(p.apprentice_months ?? "");
  document.getElementById("inp-seniority").value =
    p.seniority_months === null || p.seniority_months === undefined ? "" : String(p.seniority_months);
  document.getElementById("inp-employees").value = String(p.headcount ?? "");
  if (p.full_time_hours) document.getElementById("inp-fulltime").value = String(p.full_time_hours);
  document.getElementById("chk-ivs").checked = Boolean(p.first_enrolled_after_1995);
  _combos["sel-regione"].set(p.regione || "");
  _combos["sel-comune"].set(p.comune || "");
  document.getElementById("sel-work-province").value = p.work_province || "";
  updateApprentice(p.track || "");
  document.getElementById("calc-btn").disabled = false;
}

// ── Form ────────────────────────────────────────────────────────────────────

// The independent comparisons of each CCNL (demo/validation.json), or null
// when the file could not be read.
let _checks = null;

function selectedCcnl() { return document.getElementById("sel-ccnl").value; }

// A percentage with one decimal: 62.5% of 40 hours is 25.
function setPartTime(pct) {
  const v = Math.min(100, Math.max(1, Math.round((parseFloat(pct) || 100) * 10) / 10));
  document.getElementById("inp-parttime").value = String(v);
  document.getElementById("inp-parttime-pct").value = String(v);
  refreshFullTime();
}

// What the CCNL chosen asks, as load_ccnl_form tells it.
let _form = { household: false, full_time_hours: 40 };

// The fields that hang on the CCNL.  A family has no size, no INPS category
// and withholds no tax, so its form asks none of them, nor the residence.
function refreshCcnl(ccnlId) {
  if (ccnlId) _form = py("load_ccnl_form", ccnlId);
  for (const id of ["div-category", "div-employees", "div-regione", "div-comune"]) show(id, !_form.household);
  document.getElementById("inp-fulltime").value = String(_form.full_time_hours);
  refreshFullTime();
  refreshWorkProvince(ccnlId);
  renderTier();
}

// The full time changes the pay of a part-timer, and of every domestic
// worker, who is paid by the hour; otherwise it is that of the CCNL.
function refreshFullTime() {
  const pct = parseFloat(document.getElementById("inp-parttime-pct").value);
  show("div-fulltime", _form.household || pct < 100);
}

// The readiness of the CCNL chosen, or what the symbols of the list mean.
function renderTier() {
  const chosen = _lists?.ccnls.find(c => c.id === selectedCcnl());
  const present = new Set(_lists?.ccnls.map(c => c.readiness));
  const tiers = chosen ? [chosen.readiness] : Object.keys(TIER_SYMBOL).filter(r => present.has(r));
  document.getElementById("ccnl-tier").textContent = tiers.map(r => t(`form.tier.${r}`)).join(" · ");
}

// Level descriptions come from the CCNL data, often in English: the Italian
// interface shows the level code only.
function levelLabel(level) {
  const label = _lang === "it" ? t("form.level.option", { code: level.code })
    : `${level.code}: ${level.description}`;
  return level.months ? `${label} ${t("form.level.partial", { months: monthNames(level.months) })}` : label;
}

function monthNames(months) {
  return months.map(m => monthName(m).toLowerCase()).join(", ");
}

// An empty choice that follows the language of the page.
function placeholderOption(key) {
  return `<option value="" data-i18n="${key}">${esc(t(key))}</option>`;
}

// The levels of the CCNL chosen, as load_ccnl_levels lists them.
let _levels = [];

function relabelLevels() {
  const options = document.getElementById("sel-level").options;
  _levels.forEach((level, i) => { options[i + 1].textContent = levelLabel(level); });
}

function refreshLevels(levelSel, ccnlId) {
  const current = levelSel.value;
  levelSel.innerHTML = placeholderOption("form.level.placeholder");
  levelSel.disabled = !ccnlId;
  _levels = ccnlId ? py("load_ccnl_levels", ccnlId) : [];
  _levelSubsectors = {};
  _levelCategory = {};
  for (const level of _levels) {
    const opt = document.createElement("option");
    opt.value = level.code;
    opt.textContent = levelLabel(level);
    levelSel.appendChild(opt);
    _levelSubsectors[level.code] = level.subsectors || [];
    _levelCategory[level.code] = level.category || "";
  }
  if (Array.from(levelSel.options).some(o => o.value === current)) levelSel.value = current;
  refreshSubsectors(levelSel.value);
  refreshCategory(levelSel.value);
}

// The category a level fixes is shown and not offered: another one would
// contradict the CCNL.  An open level keeps the choice.
let _levelCategory = {};

function refreshCategory(levelCode) {
  const sel = document.getElementById("sel-category");
  const fixed = _levelCategory[levelCode] || "";
  if (fixed) sel.value = fixed;
  else if (sel.disabled) sel.value = "";
  sel.disabled = Boolean(fixed);
  // "From the level" is true only until a level that fixes none is chosen.
  const key = levelCode && !fixed ? "form.category.not_stated" : "form.category.from_level";
  sel.options[0].dataset.i18n = key;
  sel.options[0].textContent = t(key);
}

// Sub-sectors a level is reserved to, by level code, for the chosen CCNL.
let _levelSubsectors = {};

// A level reserved to some sub-sectors asks which one: the request and the
// snippet carry it in EmployerProfile.subsector.
function refreshSubsectors(levelCode) {
  const options = _levelSubsectors[levelCode] || [];
  const sel = document.getElementById("sel-subsector");
  // Several sub-sectors: none is chosen for the visitor, the first included.
  const neutral = options.length > 1 ? placeholderOption("form.subsector.placeholder") : "";
  sel.innerHTML = neutral + options.map(s => `<option value="${esc(s)}">${esc(s.replaceAll("_", " "))}</option>`).join("");
  show("subsector-field", options.length > 0);
}

function updateApprentice(track) {
  const isApprentice = document.getElementById("sel-contract").value === "apprentice";
  show("div-apprentice", isApprentice);
  const ccnl = selectedCcnl();
  const level = document.getElementById("sel-level").value;
  const subsector = readForm().subsector;
  const tracks = isApprentice && ccnl && level ? py("load_level_tracks", ccnl, level, subsector) : [];
  const trackSel = document.getElementById("sel-apprentice-track");
  trackSel.innerHTML = placeholderOption("form.apprentice.track_auto");
  for (const { name } of tracks) {
    const opt = document.createElement("option");
    opt.value = name;
    opt.textContent = name;
    trackSel.appendChild(opt);
  }
  trackSel.value = tracks.some(t => t.name === track) ? track : "";
  // A track the engine follows only when named is asked for, even alone:
  // choosing it states a fact of the worker the page must not assume.
  show("div-apprentice-track", tracks.length > 1 || tracks.some(t => t.named));
}

// The size the engine is given when the visitor states none: it needs one
// for the INPS rates, and the result says it is assumed.
const ASSUMED_HEADCOUNT = 50;

function numberOrNull(id) {
  const text = document.getElementById(id).value.trim();
  return text === "" ? null : parseInt(text, 10);
}

function readForm() {
  const headcount = numberOrNull("inp-employees");
  return {
    ccnl: selectedCcnl(),
    level: document.getElementById("sel-level").value,
    contract: document.getElementById("sel-contract").value,
    category: _form.household ? "" : document.getElementById("sel-category").value,
    part_time_pct: parseFloat(document.getElementById("inp-parttime-pct").value),
    apprentice_months: numberOrNull("inp-apprentice-months"),
    track: document.getElementById("sel-apprentice-track").value,
    seniority_months: numberOrNull("inp-seniority"),
    headcount: _form.household ? 1 : headcount ?? ASSUMED_HEADCOUNT,
    headcount_assumed: !_form.household && headcount === null,
    full_time_hours: parseInt(document.getElementById("inp-fulltime").value, 10) || _form.full_time_hours,
    first_enrolled_after_1995: document.getElementById("chk-ivs").checked,
    regione: _form.household ? "" : document.getElementById("sel-regione").value,
    comune: _form.household ? "" : document.getElementById("sel-comune").value,
    work_province: document.getElementById("sel-work-province").value,
    subsector: document.getElementById("subsector-field").hidden
      ? ""
      : document.getElementById("sel-subsector").value,
  };
}

function formError(params) {
  if (!params.ccnl || !params.level) return t("form.error.level");
  if (!document.getElementById("subsector-field").hidden && !params.subsector) {
    return t("form.error.subsector");
  }
  if (params.contract === "apprentice" && !(params.apprentice_months >= 0 && params.apprentice_months !== null)) {
    return t("form.error.apprentice_months");
  }
  if (!(params.headcount >= 1)) return t("form.error.headcount");
  if (params.seniority_months !== null && !(params.seniority_months >= 0)) return t("form.error.seniority");
  return "";
}

// ── Compute ─────────────────────────────────────────────────────────────────

let _lastResult = null;
let _lastParams = null;
let _lastExample = null;

function showError(msg) {
  const box = document.getElementById("error-box");
  box.textContent = msg;
  box.hidden = false;
}

function doCompute(params) {
  try {
    return py("compute_salary", JSON.stringify(params));
  } catch (e) {
    return { error: String(e.message || e) };
  }
}

// What to tell the visitor of a refused scenario, or "".  The messages of
// the engine are in English: those a visitor meets by using the form have
// words of their own.
function failureText(r, params) {
  if (r.error_code) return t(`error.${r.error_code}`, { contract: params.contract });
  if (!r.error) return "";
  if (r.level_months_out_of_force) {
    return t("error.level_months", { level: params.level, months: monthNames(r.level_months_out_of_force) });
  }
  if (!params.track && !document.getElementById("div-apprentice-track").hidden
      && !document.getElementById("div-apprentice").hidden) return t("form.error.track");
  return t("results.error", { msg: r.error });
}

function compute(example) {
  document.getElementById("error-box").hidden = true;
  const params = readForm();
  const invalid = formError(params);
  const errEl = document.getElementById("err-form");
  errEl.textContent = invalid;
  errEl.hidden = !invalid;
  if (invalid) return;

  const r = doCompute(params);
  const failure = failureText(r, params);
  if (failure) { showError(failure); return; }
  _lastResult = r;
  _lastParams = params;
  _lastExample = example || null;
  renderResult(r, _lastExample);
  show("btn-own", _exampleFacts);
  nameExample(_lastExample);
  show("results-empty", false);
  show("results", true);
  show("stale-banner", false);
  // After layout, so that the long synchronous run does not cancel the scroll.
  requestAnimationFrame(() => requestAnimationFrame(revealResults));
}

// On a wide screen the result is beside the form: scroll only when its
// start is out of sight.
function revealResults() {
  const results = document.getElementById("results");
  const top = results.getBoundingClientRect().top;
  if (top < 0 || top > window.innerHeight / 2) results.scrollIntoView({ behavior: "smooth", block: "start" });
}

// ── Result ──────────────────────────────────────────────────────────────────

function renderResult(r, example) {
  document.getElementById("scenario-title").textContent =
    example ? t(`example.${example.key}.title`) : t("results.custom");
  const why = document.getElementById("scenario-why");
  why.textContent = example ? t(`example.${example.key}.why`) : "";
  why.hidden = !example;
  renderScenario(r);

  const partial = r.months_not_computed;
  document.getElementById("partial-banner").textContent =
    t("results.partial", { months: monthNames(partial), runs: r.runs });
  show("partial-banner", partial.length > 0);

  // The three figures are of the whole year, so that each can be taken off
  // the other; the average divides by the same payments.
  document.getElementById("kpi-gross").textContent = fmt(r.annual_gross, 0);
  document.getElementById("kpi-gross-sub").textContent =
    t("kpi.gross_sub", { average: fmt(r.annual_gross / r.runs), runs: r.runs });
  document.getElementById("kpi-net").textContent = fmt(r.annual_net, 0);
  document.getElementById("kpi-net-sub").textContent =
    t("kpi.net_sub", { average: fmt(r.net_average), runs: r.runs });
  document.getElementById("kpi-cost").textContent = fmt(r.annual_employer_cost, 0);
  document.getElementById("kpi-cost-sub").textContent = t(leavesOutInail(r) ? "kpi.cost_sub_inail" : "kpi.cost_sub");
  document.getElementById("kpi-explain").textContent = t(
    r.withholding_agent ? "kpi.explain" : "kpi.explain_domestic",
    { year: r.year, runs: r.runs },
  );

  renderTrust(r);
  renderMonths(r);
  renderTrace(r);
  renderSources(r);
  renderBreakdown(r);
  document.getElementById("engine-versions").textContent =
    t("results.engine", { engine: r.engine_version, bundle: r.bundle_version });
  document.getElementById("snippet-code").textContent =
    py("scenario_snippet", JSON.stringify(_lastParams)).code;
}

function leavesOutInail(r) {
  return r.blockers.some(b => b.feature === "inail");
}

function renderScenario(r) {
  const pt = r.part_time_pct < 100
    ? t("results.part_time", { pct: fmtNumber(r.part_time_pct), hours: fmtNumber(r.weekly_hours) }) : "";
  const items = [
    r.ccnl_name,
    t("form.level.option", { code: r.level_code }),
    t(`contract.${r.contract}`) + pt,
    t("results.year", { year: r.year }),
  ];
  if (_lastParams.headcount_assumed) items.push(t("results.headcount_assumed", { n: ASSUMED_HEADCOUNT }));
  document.getElementById("scenario-strip").innerHTML =
    items.map(v => `<span class="s-chip"><span class="val">${esc(v)}</span></span>`).join("");
}

function totalNames(totals) {
  return totals.map(k => t(`trust.total.${k}`)).join(", ");
}

// The words of what the engine does not know: the first test that holds for
// a blocker names it, null hides one the breakdown already explains.
const GAPS = [
  [b => b.detail === "deferred_to_installments" || b.code === "run_not_computed", null],
  [b => b.feature === "inail", "inail"],
  [b => b.feature === "family_deductions", "family"],
  [b => b.code === "requirement_unresolved" && b.feature?.startsWith("addizionale"), "residence"],
  [b => b.feature?.startsWith("addizionale"), "municipal_rates"],
  [b => b.detail === "tfr_treasury_fund", "treasury"],
  [b => ["tfr_fund", "pension_fund"].includes(b.detail), "funds"],
  [b => ["opening_state", "other_employers", "current_year", "employment_income"].includes(b.detail), "income"],
  [b => b.detail === "category", "category"],
  [b => ["seniority", "apprenticeship_months"].includes(b.detail), "seniority"],
  [b => b.detail === "roles", "role"],
  [b => ["work_province", "provincial_pay_element"].includes(b.detail), "place"],
  // Limits of the engine, not facts of the visitor.
  [b => ["open_limitation", "missing_rule", "calculation_issue", "rule_source_weak"].includes(b.code), "rules"],
];

function gapsOf(blockers) {
  const named = blockers.map(b => {
    const rule = GAPS.find(([holds]) => holds(b));
    return rule ? rule[1] : "other";
  });
  const order = [...new Set(GAPS.map(([, gap]) => gap)), "other"];
  return order.filter(gap => gap && named.includes(gap));
}

function renderTrust(r) {
  document.getElementById("trust").classList.toggle("trust-payable", r.payability === "payable");
  document.getElementById("trust-payability").textContent = t(
    r.payability === "payable" ? "trust.payable"
      : r.net_payable ? "trust.net_payable" : "trust.not_payable",
  );
  document.getElementById("trust-gaps").innerHTML =
    gapsOf(r.blockers).map(gap => `<li>${esc(t(`trust.gap.${gap}`))}</li>`).join("");
  show("trust-blockers", r.blockers.length > 0);
  document.getElementById("trust-blocker-list").innerHTML = r.blockers.map(b =>
    `<li><code>${esc(b.code)}</code>: ${esc(b.detail)}</li>`,
  ).join("");
  document.getElementById("trust-readiness").textContent = t("trust.readiness", {
    tier: t(`trust.tier.${r.ruleset.readiness || "untracked"}`),
  });
  const entry = _checks?.ccnl?.[r.ccnl_id];
  document.getElementById("trust-comparisons").textContent = !_checks
    ? t("trust.unavailable")
    : entry?.covered?.length
      ? t("trust.compared", {
        compared: totalNames(entry.covered),
        notCompared: totalNames(entry.uncovered) || t("trust.none"),
      })
      : t("trust.no_comparison");
}

async function loadChecks() {
  try {
    const resp = await fetch("./validation.json?build=WHEEL_BUILD");
    if (resp.ok) _checks = await resp.json();
  } catch (e) {
    console.warn("validation.json load failed:", e);
  }
}

function renderMonths(r) {
  document.getElementById("months-body").innerHTML = r.months.map(m =>
    `<tr><td>${esc(t(`months.kind.${m.kind}`, { month: monthName(m.month) }))}</td>` +
    `<td>${fmt(m.gross)}</td><td>${fmt(m.net)}</td><td>${fmt(m.employer_cost)}</td></tr>`,
  ).join("");
}

function renderTrace(r) {
  document.getElementById("trace-note").textContent = t("trace.note", { year: r.year });
  const body = document.getElementById("trace-body");
  body.innerHTML = "";
  for (const step of r.trace) {
    const isGross = step.category === "gross";
    const div = document.createElement("div");
    div.className = "trace-step" + (isGross ? " is-gross" : "");
    const detail = step.code ? `<div class="trace-detail">${esc(step.code.replaceAll("_", " "))}</div>` : "";
    div.innerHTML = `
      <div class="trace-info">
        <div class="trace-label">${esc(t(`trace.label.${step.category}`))}</div>${detail}
      </div>
      <div class="trace-amount">${fmt(step.amount)}</div>`;
    body.appendChild(div);
  }
}

function renderSources(r) {
  const list = document.getElementById("source-list");
  if (!r.sources.length) {
    list.innerHTML = `<p class="section-note">${esc(t("sources.none"))}</p>`;
    return;
  }
  list.innerHTML = r.sources.map(s => {
    const title = s.url
      ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a>`
      : `${esc(s.title)} <span class="no-cite">(${esc(t("sources.unavailable"))})</span>`;
    // "Other" says nothing of a document.
    const kind = s.kind === "altro" ? "" : t(`sources.kind.${s.kind}`);
    const meta = [kind, s.date && fmtDate(s.date)].filter(Boolean).map(esc).join(" · ");
    return `<div class="source-item"><div class="source-title">${title}</div>` +
      `<div class="source-meta">${meta}</div></div>`;
  }).join("");
}

function row(label, amount, cls = "") {
  return `<tr class="${cls}"><td>${esc(label)}</td>` +
    `<td>${amount === null ? "" : fmt(amount)}</td></tr>`;
}

function renderBreakdown(r) {
  const a = r.accounts;
  const rows = [row(t("breakdown.head.pay"), null, "section-head"),
    row(t("breakdown.gross", { runs: r.runs }), r.annual_gross, "total-row"),
    row(t("breakdown.head.employee"), null, "section-head"),
    row(t("breakdown.inps_employee"), -a.employee_contributions)];
  if (a.bilateral_fund_employee) rows.push(row(t("breakdown.bilateral_employee"), -a.bilateral_fund_employee));
  if (a.pension_fund_employee) rows.push(row(t("breakdown.pension_employee"), -a.pension_fund_employee));
  if (r.withholding_agent) {
    if (r.irpef.taxable_income !== undefined) {
      rows.push(row(t("breakdown.taxable"), r.irpef.taxable_income, "sub-row"));
      rows.push(row(t("breakdown.irpef_gross"), r.irpef.irpef_gross, "sub-row"));
      rows.push(row(t("breakdown.work_deduction"), -r.irpef.work_deduction, "sub-row"));
      if (r.irpef.ulteriore_detrazione)
        rows.push(row(t("breakdown.ulteriore"), -r.irpef.ulteriore_detrazione, "sub-row"));
    }
    rows.push(row(t("breakdown.irpef"), -a.ordinary_tax));
    if (a.surtax) rows.push(row(t("breakdown.surtax"), -a.surtax));
    if (a.credits) rows.push(row(t("breakdown.credits"), a.credits));
  }
  rows.push(row(t("breakdown.net"), r.annual_net, "total-row"));
  rows.push(row(t("breakdown.head.employer"), null, "section-head"));
  rows.push(row(t("breakdown.gross", { runs: r.runs }), r.annual_gross));
  rows.push(row(t("breakdown.inps_employer"), a.employer_contributions));
  if (a.bilateral_fund_employer) rows.push(row(t("breakdown.bilateral_employer"), a.bilateral_fund_employer));
  if (a.non_cash_benefits) rows.push(row(t("breakdown.welfare_employer"), a.non_cash_benefits));
  if (a.pension_fund_employer) rows.push(row(t("breakdown.pension_employer"), a.pension_fund_employer));
  rows.push(row(t("breakdown.tfr"), a.tfr_accrual));
  rows.push(row(t("breakdown.cost"), r.annual_employer_cost, "total-row"));
  const { regional, municipal } = r.surtax_due;
  const years = { year: r.year, next: r.year + 1, previous: r.year - 1 };
  if (regional !== null || municipal !== null) {
    rows.push(row(t("breakdown.head.next_year", years), null, "section-head"));
    if (regional !== null) rows.push(row(t("breakdown.regional_due"), regional));
    if (municipal !== null) rows.push(row(t("breakdown.municipal_due"), municipal));
  }
  document.getElementById("breakdown-body").innerHTML = rows.join("");

  const notes = [];
  if (!r.withholding_agent) notes.push(t("breakdown.note.domestic"));
  else {
    notes.push(t("breakdown.note.surtax", years));
    if (regional === null || municipal === null) notes.push(t("breakdown.note.residence"));
  }
  if (leavesOutInail(r)) notes.push(t("breakdown.note.inail"));
  document.getElementById("breakdown-note").textContent = notes.join(" ");
}

// ── Download / copy ─────────────────────────────────────────────────────────

function downloadResult() {
  if (!_lastResult) return;
  const blob = new Blob(
    [JSON.stringify({ params: _lastParams, result: _lastResult }, null, 2)],
    { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ccnl-engine-${_lastResult.ccnl_id}-${_lastResult.year}.json`;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 1000);
}

async function copySnippet() {
  const btn = document.getElementById("btn-copy");
  try {
    await navigator.clipboard.writeText(document.getElementById("snippet-code").textContent);
    btn.textContent = t("integrate.copied");
  } catch (e) {
    btn.textContent = t("integrate.copy_failed");
  }
  setTimeout(() => { btn.textContent = t("integrate.copy"); }, 1500);
}

// ── Start ───────────────────────────────────────────────────────────────────

// Same symbols as the documentation catalogue.
const TIER_SYMBOL = { human_verified: "🧑", ai_verified: "🤖", draft: "📝" };

// Region of each comune in the year of the demo: the domicilio fiscale is
// one place, so a comune proposes its region and a region drops a comune
// outside it.
const _comuneRegion = {};
let _provinces = [];

function syncRegionToComune() {
  const region = _comuneRegion[document.getElementById("sel-comune").value];
  if (region) _combos["sel-regione"].set(region);
}

function dropComuneOutsideRegion() {
  const comune = document.getElementById("sel-comune").value;
  const region = document.getElementById("sel-regione").value;
  if (comune && region && _comuneRegion[comune] && _comuneRegion[comune] !== region) {
    _combos["sel-comune"].set("");
  }
}

// The province of work matters for a CCNL with provincial tables: the form
// asks it and names the provinces the bundled tables cover.
function refreshWorkProvince(ccnlId) {
  const box = document.getElementById("div-work-province");
  const sel = document.getElementById("sel-work-province");
  const territory = ccnlId ? py("load_ccnl_territory", ccnlId) : { family: null };
  box.hidden = !territory.family;
  if (!territory.family) { sel.value = ""; return; }
  const current = sel.value;
  sel.innerHTML = placeholderOption("form.work_province.unknown") +
    _provinces.map(p => `<option value="${esc(p.code)}">${esc(p.name)}</option>`).join("");
  sel.value = _provinces.some(p => p.code === current) ? current : "";
  document.getElementById("work-province-hint").textContent =
    t("form.work_province.hint", { provinces: territory.provinces.map(p => p.slice(3)).join(", ") });
}

function populate(selectId, items, label) {
  const sel = document.getElementById(selectId);
  sel.innerHTML = `<option value=""></option>`;
  for (const item of items) {
    const opt = document.createElement("option");
    opt.value = item.code ?? item.id;
    opt.textContent = label(item);
    sel.appendChild(opt);
  }
  sel.disabled = false;
  _combos[selectId].enable();
}

function wireForm() {
  const slider = document.getElementById("inp-parttime");
  slider.addEventListener("input", () => setPartTime(slider.value));
  document.getElementById("inp-parttime-pct").addEventListener("change", e => setPartTime(e.target.value));
  document.getElementById("sel-ccnl").addEventListener("change", () => {
    dropExampleFacts();
    refreshLevels(document.getElementById("sel-level"), selectedCcnl());
    refreshCcnl(selectedCcnl());
    document.getElementById("calc-btn").disabled = !document.getElementById("sel-level").value;
    updateApprentice("");
  });
  document.getElementById("sel-comune").addEventListener("change", syncRegionToComune);
  document.getElementById("sel-regione").addEventListener("change", dropComuneOutsideRegion);
  document.getElementById("sel-level").addEventListener("change", e => {
    document.getElementById("calc-btn").disabled = !e.target.value;
    refreshSubsectors(e.target.value);
    refreshCategory(e.target.value);
    updateApprentice("");
  });
  document.getElementById("sel-subsector").addEventListener("change", () => updateApprentice(""));
  document.getElementById("sel-contract").addEventListener("change", () => updateApprentice(""));
  document.getElementById("calc-btn").addEventListener("click", () => compute(null));
  document.getElementById("btn-own").addEventListener("click", startOwnCase);
  // The links open the page again: with the engine ready there is no need to.
  for (const card of document.querySelectorAll("a[data-example]")) {
    card.addEventListener("click", e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      runExample(EXAMPLES.find(ex => ex.key === card.dataset.example));
    });
  }
  document.getElementById("btn-download").addEventListener("click", downloadResult);
  document.getElementById("btn-copy").addEventListener("click", copySnippet);
  // A change after a calculation makes the shown result stale.
  for (const el of document.querySelectorAll("#form-card input, #form-card select")) {
    el.addEventListener("change", () => { if (_lastResult) show("stale-banner", true); });
  }
}

function prepareSimulator() {
  makeCombobox("combo-ccnl-wrap", "sel-ccnl", "form.ccnl.placeholder");
  makeCombobox("combo-regione-wrap", "sel-regione", "form.regione.placeholder");
  makeCombobox("combo-comune-wrap", "sel-comune", "form.comune.placeholder");
}

// Redraw what this script wrote, without touching what the visitor chose.
function redrawSimulator() {
  for (const combo of Object.values(_combos)) combo.refresh();
  relabelLevels();
  renderTier();
  if (_pyodide) refreshWorkProvince(selectedCcnl());
  if (_lastResult) renderResult(_lastResult, _lastExample);
}

async function readySimulator() {
  populate("sel-ccnl", _lists.ccnls, c => `${c.name} ${TIER_SYMBOL[c.readiness] ?? ""}`.trim());
  populate("sel-regione", _lists.regioni, r => r.name);
  const comuni = _lists.comuni;
  for (const c of comuni) _comuneRegion[c.code] = c.region;
  populate("sel-comune", comuni, c => `${c.name} (${c.code})`);
  _provinces = _lists.provinces;
  wireForm();
  refreshCcnl("");
  await loadChecks();
  const example = linkedExample();
  if (!example) return;
  setProgress(90, "loading.example");
  await painted();
  runExample(example);
}
