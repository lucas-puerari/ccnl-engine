// Shared by every page of the demo: theme, language, formatters.  A page
// starts it with startPage(), and passes what it must redraw when the
// language changes; markup with a data-i18n attribute translates itself.

// ── Theme ────────────────────────────────────────────────────────────────────

function initTheme() {
  let saved = null;
  try { saved = localStorage.getItem("ccnl_theme"); } catch (e) { /* storage blocked */ }
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (prefersDark ? "ccnl-dark" : "ccnl-light"));
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute("data-theme") || "ccnl-light";
  const next = cur === "ccnl-dark" ? "ccnl-light" : "ccnl-dark";
  try { localStorage.setItem("ccnl_theme", next); } catch (e) { /* storage blocked */ }
  applyTheme(next);
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  const btn = document.getElementById("btn-theme");
  btn.querySelector(".icon-sun").style.display  = theme === "ccnl-dark"  ? "" : "none";
  btn.querySelector(".icon-moon").style.display = theme === "ccnl-light" ? "" : "none";
}

// ── Language ────────────────────────────────────────────────────────────────

let _strings = {};
let _lang = "it";
let _onLanguage = () => {};

function detectLang() {
  let saved = null;
  try { saved = sessionStorage.getItem("ccnl_lang"); } catch (e) { /* storage blocked */ }
  if (saved === "it" || saved === "en") return saved;
  return (navigator.language || "it").toLowerCase().startsWith("en") ? "en" : "it";
}

// Translate key, substituting {var} placeholders from vars.
function t(key, vars) {
  let s = _strings[key] ?? key;
  for (const [k, v] of Object.entries(vars || {})) s = s.replaceAll(`{${k}}`, v);
  return s;
}

function applyTranslations() {
  for (const el of document.querySelectorAll("[data-i18n]")) {
    const val = _strings[el.dataset.i18n];
    if (val !== undefined) el.textContent = val;
  }
  for (const el of document.querySelectorAll("[data-i18n-tip]")) {
    const val = _strings[el.dataset.i18nTip];
    if (val !== undefined) el.dataset.tip = val;
  }
  for (const el of document.querySelectorAll("[data-i18n-placeholder]")) {
    const val = _strings[el.dataset.i18nPlaceholder];
    if (val !== undefined) el.placeholder = val;
  }
  for (const el of document.querySelectorAll("[data-i18n-aria]")) {
    const val = _strings[el.dataset.i18nAria];
    if (val !== undefined) el.setAttribute("aria-label", val);
  }
  document.getElementById("btn-it").setAttribute("aria-pressed", String(_lang === "it"));
  document.getElementById("btn-en").setAttribute("aria-pressed", String(_lang === "en"));
  document.documentElement.lang = _lang;
}

async function loadI18n(lang) {
  const resp = await fetch(`./i18n/${lang}.json?build=WHEEL_BUILD`);
  if (!resp.ok) throw new Error(`i18n/${lang}.json: ${resp.status}`);
  _strings = await resp.json();
  _lang = lang;
}

async function setLang(lang) {
  try { sessionStorage.setItem("ccnl_lang", lang); } catch (e) { /* storage blocked */ }
  await loadI18n(lang);
  applyTranslations();
  _onLanguage();
}

// ── Formatters ──────────────────────────────────────────────────────────────

function fmt(v, digits = 2) {
  return new Intl.NumberFormat(_lang === "en" ? "en-GB" : "it-IT", {
    style: "currency", currency: "EUR",
    minimumFractionDigits: digits, maximumFractionDigits: digits,
    // Italian leaves 1658,59 ungrouped by default, beside 26.200,06.
    useGrouping: "always",
  }).format(v);
}

function fmtNumber(v) {
  return new Intl.NumberFormat(_lang === "en" ? "en-GB" : "it-IT", { maximumFractionDigits: 2 }).format(v);
}

function fmtDate(iso) {
  return new Intl.DateTimeFormat(_lang === "en" ? "en-GB" : "it-IT", { dateStyle: "medium", timeZone: "UTC" })
    .format(new Date(iso));
}

// The name of a month 1-12, capitalised as at the start of a cell.
function monthName(month) {
  const name = new Intl.DateTimeFormat(_lang === "en" ? "en-GB" : "it-IT", { month: "long" })
    .format(new Date(2026, month - 1, 1));
  return name.charAt(0).toUpperCase() + name.slice(1);
}

function esc(s) {
  return String(s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function show(id, visible) { document.getElementById(id).hidden = !visible; }

// ── Start ───────────────────────────────────────────────────────────────────

// onLanguage redraws what the scripts of the page wrote themselves; it can
// run before the engine is ready.
async function startPage(onLanguage = () => {}) {
  _onLanguage = onLanguage;
  initTheme();
  document.getElementById("btn-it").addEventListener("click", () => setLang("it"));
  document.getElementById("btn-en").addEventListener("click", () => setLang("en"));
  document.getElementById("btn-theme").addEventListener("click", toggleTheme);
  try {
    await loadI18n(detectLang());
  } catch (e) {
    console.warn("i18n load failed:", e);
  }
  applyTranslations();
  _onLanguage();
}
