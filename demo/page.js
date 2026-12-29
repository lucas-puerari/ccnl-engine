// Shared by every page of the demo: theme, Italian strings, formatters.
// A page starts it with startPage(); data-i18n markup is translated at load.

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
}

async function loadI18n() {
  const resp = await fetch("./i18n/it.json?build=WHEEL_BUILD");
  if (!resp.ok) throw new Error(`i18n/it.json: ${resp.status}`);
  _strings = await resp.json();
}

// ── Formatters ──────────────────────────────────────────────────────────────

function fmt(v, digits = 2) {
  return new Intl.NumberFormat("it-IT", {
    style: "currency", currency: "EUR",
    minimumFractionDigits: digits, maximumFractionDigits: digits,
    // Italian leaves 1658,59 ungrouped by default, beside 26.200,06.
    useGrouping: "always",
  }).format(v);
}

function fmtNumber(v) {
  return new Intl.NumberFormat("it-IT", { maximumFractionDigits: 2 }).format(v);
}

function fmtDate(iso) {
  return new Intl.DateTimeFormat("it-IT", { dateStyle: "medium", timeZone: "UTC" })
    .format(new Date(iso));
}

// The name of a month 1-12, capitalised as at the start of a cell.
function monthName(month) {
  const name = new Intl.DateTimeFormat("it-IT", { month: "long" })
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

async function startPage() {
  initTheme();
  document.getElementById("btn-theme").addEventListener("click", toggleTheme);
  try {
    await loadI18n();
  } catch (e) {
    console.warn("i18n load failed:", e);
  }
  applyTranslations();
}
