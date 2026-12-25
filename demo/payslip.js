// Read a payslip PDF in the browser, show what was found, compare it with
// the engine and, on explicit consent, send the typed case to the project
// form.  The PDF and its text never leave the page; only the case built by
// payslip.py::payload (numbers, a year-month, codes) is sent, with no
// cookie and no referrer.  Relies on page.js and engine.js.
//
// What is sent is what is shown: a case becomes sendable only once its
// JSON is on the page, the send, the download and the confirmation use
// that same text and its id, and any change (a field, a new file, an
// error) withdraws it with the consent.  The example payslip of the page is
// read and compared like any other and never becomes sendable.

const PDFJS = "./vendor/pdfjs/pdf.min.mjs?build=WHEEL_BUILD";
const PDFJS_WORKER = "./vendor/pdfjs/pdf.worker.min.mjs?build=WHEEL_BUILD";
// An invented payslip, for a visitor who has none at hand.
const SAMPLE = "./sample-payslip.pdf?build=WHEEL_BUILD";
// The form the cases go to: its action URL, the entry id of its single
// question, and its page, which holds the full privacy notice.  Empty
// values hide the send button.
const PAYSLIP_FORM = {
  action: "https://docs.google.com/forms/d/e/1FAIpQLSeD96lpPcGn9E09PFR1sX5Fi5CBG8J0ZfQFqwAptKyuti3NuQ/formResponse",
  entry: "entry.1002228569",
  notice: "https://docs.google.com/forms/d/e/1FAIpQLSeD96lpPcGn9E09PFR1sX5Fi5CBG8J0ZfQFqwAptKyuti3NuQ/viewform",
};

// payslip.py runs as its own module, so its helpers never replace those
// of app.py in the globals the simulator uses.
const LOAD_PAYSLIP = [
  "import sys, types",
  "_payslip = types.ModuleType('payslip')",
  "sys.modules['payslip'] = _payslip",
  "exec(_payslip_source, _payslip.__dict__)",
  "del _payslip_source",
].join("\n");

let _payslipReady = false;
let _reading = null;
// The last comparison shown, to redraw it in another language.
let _compared = null;
// The last message of the reader: { key, vars }.
let _status = null;
// The case on the page: { text, id }, null when none may be sent.
let _shown = null;
let _sending = false;
// Each file chosen gets the next number; a reading that finishes after a
// later one started is discarded, its fields, errors and scans alike.
let _readId = 0;

async function payslipModule() {
  if (_payslipReady) return;
  const resp = await fetch("./payslip.py?build=WHEEL_BUILD");
  if (!resp.ok) throw new Error(`payslip.py: ${resp.status}`);
  _pyodide.globals.set("_payslip_source", await resp.text());
  _pyodide.runPython(LOAD_PAYSLIP);
  _payslipReady = true;
}

// Withdraw the case on the page and the consent given to it.
function withdrawCase() {
  _shown = null;
  _compared = null;
  document.getElementById("ps-compare-failed").textContent = "";
  document.getElementById("ps-consent").checked = false;
  document.getElementById("ps-send-btn").disabled = true;
  document.getElementById("ps-case-json").textContent = "";
  document.getElementById("ps-compare-assumptions").innerHTML = "";
  show("ps-compare", false);
  show("ps-send", false);
}

function setStatus(key, vars) {
  _status = { key, vars };
  document.getElementById("ps-status").textContent = t(key, vars);
}

// The words of a PDF with their place: page, distance from its top, left
// and right ends, height and text.  payslip.py makes rows and columns of them.
async function pdfWords(buffer) {
  const pdfjs = await import(PDFJS);
  pdfjs.GlobalWorkerOptions.workerSrc = PDFJS_WORKER;
  const doc = await pdfjs.getDocument({ data: buffer, isEvalSupported: false }).promise;
  const words = [];
  for (let n = 1; n <= doc.numPages; n++) {
    const page = await doc.getPage(n);
    const upright = page.getViewport({ scale: 1 }).transform;
    for (const item of (await page.getTextContent()).items) {
      if (!("str" in item) || !item.str.trim()) continue;
      const [along, across, , , x, y] = pdfjs.Util.transform(upright, item.transform);
      // Text turned on its side is a margin note or a watermark.
      if (Math.abs(across) > Math.abs(along)) continue;
      words.push([n, y, x, x + item.width, item.height, item.str]);
    }
  }
  return words;
}

const NUMBER_FIELDS = [
  "gross", "inps_base", "employee_contributions", "irpef_taxable", "irpef",
  "regional_surtax", "municipal_surtax", "net", "tfr", "part_time",
  "seniority_months", "days_worked", "hours_worked",
];

// ``ccnl`` names the contract whose levels the level list offers: the one of
// the reading when the fields are first built, the one selected after.
function payslipInput(name, value, ccnl) {
  const id = `ps-${name}`;
  if (name === "competence") {
    return `<input type="month" id="${id}" class="input input-bordered input-sm" value="${esc(value ?? "")}">`;
  }
  if (["ccnl", "level", "region", "category", "contract"].includes(name)) {
    const options = payslipOptions(name, ccnl);
    const opts = options.map(o =>
      `<option value="${esc(o.code)}"${o.code === value ? " selected" : ""}` +
      `${o.key ? ` data-i18n="${o.key}"` : ""}>${esc(o.key ? t(o.key) : o.label)}</option>`).join("");
    return `<select id="${id}" class="select select-bordered select-sm"><option value=""></option>${opts}</select>`;
  }
  // A part-time share keeps four places (62.50% is 0.625), an amount two.
  const step = name === "part_time" ? "0.0001" : "0.01";
  return `<input type="number" step="${step}" id="${id}" class="input input-bordered input-sm" value="${esc(value ?? "")}">`;
}

function payslipOptions(name, ccnl) {
  if (name === "ccnl") return _lists.ccnls.map(c => ({ code: c.id, label: c.name }));
  if (name === "region") return _lists.regioni.map(r => ({ code: r.code, label: r.name }));
  if (name === "level") {
    if (!ccnl) return [];
    return py("load_ccnl_levels", ccnl).map(l => ({ code: l.code, label: l.code }));
  }
  if (name === "category") return ["operaio", "impiegato", "quadro"].map(c => ({ code: c, key: `form.category.${c}` }));
  return ["permanent", "fixed_term", "apprentice"].map(c => ({ code: c, key: `contract.${c}` }));
}

// Give the level the code its CCNL uses.  One the CCNL does not have cannot be
// selected: it is asked for, beside the row it was read from.
function nameLevel(reading) {
  const { ccnl, level } = reading.fields;
  if (!level) return;
  reading.level_read = level;
  const codes = ccnl ? payslipOptions("level", ccnl).map(o => o.code) : [];
  const code = py("_payslip.match_level_json", level, JSON.stringify(codes));
  if (code) reading.fields.level = code;
  else {
    delete reading.fields.level;
    if (!reading.missing.includes("level")) reading.missing.push("level");
  }
}

// The level found stays with the visitor who picks the CCNL by hand.
function levelOf(ccnl) {
  if (!_reading.level_read || !ccnl) return "";
  const codes = payslipOptions("level", ccnl).map(o => o.code);
  return py("_payslip.match_level_json", _reading.level_read, JSON.stringify(codes)) ?? "";
}

function renderReading() {
  const fields = _reading.fields;
  const names = ["ccnl", "level", "category", "contract", "competence", "region", ...NUMBER_FIELDS];
  const rows = names.map(name => {
    const source = _reading.sources[name];
    return `<tr><th><label for="ps-${name}" data-i18n="payslip.field.${name}">${esc(t(`payslip.field.${name}`))}</label></th><td>${payslipInput(name, fields[name], fields.ccnl)}</td>` +
      `<td class="ps-source">${source ? esc(source) : ""}</td></tr>`;
  }).join("");
  document.getElementById("ps-fields").innerHTML = rows;
  renderReadingNotes();
  const ccnl = document.getElementById("ps-ccnl");
  ccnl.addEventListener("change", () => {
    document.getElementById("ps-level").outerHTML = payslipInput("level", levelOf(ccnl.value), ccnl.value);
  });
  show("ps-review", true);
}

function renderReadingNotes() {
  document.getElementById("ps-elements").textContent =
    _reading.elements.map(e => `${t(`payslip.element.${e.code}`)} ${fmt(Number(e.amount))}`).join(" · ") || t("payslip.none");
  document.getElementById("ps-discarded").textContent =
    _reading.discarded.map(k => t(`payslip.discarded.${k}`)).join(", ") || t("payslip.none");
  document.getElementById("ps-missing").textContent =
    _reading.missing.map(k => t(`payslip.field.${k}`)).join(", ") || t("payslip.none");
}

function confirmedFields() {
  const fields = {};
  for (const name of ["ccnl", "level", "category", "contract", "competence", "region", ...NUMBER_FIELDS]) {
    const value = document.getElementById(`ps-${name}`).value.trim();
    if (value !== "") fields[name] = value;
  }
  fields.elements = _reading.elements;
  return fields;
}

function closedLists(fields) {
  const levels = fields.ccnl ? py("load_ccnl_levels", fields.ccnl).map(l => l.code) : [];
  return {
    ccnl: _lists.ccnls.map(c => c.id),
    level: levels,
    region: _lists.regioni.map(r => r.code),
  };
}

// A comparison ends one of four ways.  Compared, or refused by the engine
// (an answer worth collecting): the case is shown and can be sent.
// Incomplete (no CCNL, level, month or totals): the reason is shown, there
// is nothing to send.  Failed (an exception): only the status says why.
// The example payslip is compared the same way, with nothing to send.
// Each starts by withdrawing the consent given to the case before it.
const UNSENDABLE = new Set(["missing_facts", "no_totals"]);

// The value of a fact as a person writes it: the engine names a contract by
// its code, a full time as 1.0000.
function assumptionText(fact) {
  if (fact.field === "contract") return t(`contract.${fact.value}`);
  if (fact.field === "part_time") return `${fmtNumber(Number(fact.value) * 100)}%`;
  return fmtNumber(Number(fact.value));
}

function showAssumptions(assumptions) {
  document.getElementById("ps-compare-assumptions").innerHTML = assumptions.map(a =>
    `<li>${esc(t(`payslip.assumption.${a.field}`, { value: assumptionText(a) }))}` +
    ` <em>${esc(t(`payslip.assumption.source.${a.source}`))}</em></li>`).join("");
}

function comparePayslip() {
  withdrawCase();
  let candidate, result;
  try {
    const fields = confirmedFields();
    candidate = py("_payslip.payload_json", JSON.stringify(fields), JSON.stringify(closedLists(fields)));
    result = py("_payslip.compare_payslip", JSON.stringify(candidate));
  } catch (err) {
    document.getElementById("ps-compare-failed").textContent = t("payslip.compare.failed", { detail: String(err) });
    return;
  }
  _compared = result;
  renderComparison(result);
  show("ps-compare", true);
  document.getElementById("ps-compare").scrollIntoView({ behavior: "smooth", block: "start" });
  show("ps-sample-note", Boolean(_reading.sample));
  if (_reading.sample || UNSENDABLE.has(result.error)) return;
  const text = JSON.stringify(candidate, null, 2);
  document.getElementById("ps-case-json").textContent = text;
  _shown = { text, id: candidate.case_id };
  show("ps-send", true);
  const configured = PAYSLIP_FORM.action && PAYSLIP_FORM.entry;
  show("ps-send-form", Boolean(configured));
  if (PAYSLIP_FORM.notice) document.getElementById("ps-notice-link").href = PAYSLIP_FORM.notice;
}

// The label shows on a narrow screen, where the table has no header.
function amountCell(key, amount, cls = "") {
  return `<td class="${cls}" data-label="${esc(t(key))}">${fmt(Number(amount))}</td>`;
}

function renderComparison(result) {
  const body = document.getElementById("ps-compare-body");
  if (result.error) {
    body.innerHTML = `<tr><td colspan="4">${esc(t(`payslip.error.${result.error}`, { detail: result.detail ?? "" }))}</td></tr>`;
  } else {
    body.innerHTML = result.totals.map(r =>
      `<tr><td>${esc(t(`trust.total.${r.total}`))}</td>` +
      amountCell("payslip.compare.payslip", r.payslip) + amountCell("payslip.compare.engine", r.engine) +
      amountCell("payslip.compare.delta", r.delta, Number(r.delta) === 0 ? "is-equal" : "is-different") +
      "</tr>").join("");
  }
  document.getElementById("ps-compare-blockers").textContent =
    result.blockers?.length ? t("payslip.compare.blockers", { n: result.blockers.length }) : "";
  showAssumptions(result.assumptions ?? []);
}

async function sendCase() {
  const sending = _shown;
  if (!sending || _sending || !document.getElementById("ps-consent").checked) return;
  _sending = true;
  const button = document.getElementById("ps-send-btn");
  button.disabled = true;
  const status = document.getElementById("ps-send-status");
  const body = new URLSearchParams({ [PAYSLIP_FORM.entry]: sending.text });
  try {
    // An opaque reply: the page cannot tell a success from a failure.
    await fetch(PAYSLIP_FORM.action, {
      method: "POST", mode: "no-cors", credentials: "omit",
      referrerPolicy: "no-referrer", body,
    });
    status.textContent = t("payslip.send.done", { id: sending.id });
  } catch (err) {
    status.textContent = t("payslip.send.failed");
  }
  _sending = false;
  document.getElementById("ps-consent").checked = false;
  button.disabled = true;
}

function downloadCase() {
  if (!_shown) return;
  const blob = new Blob([_shown.text], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `payslip-case-${_shown.id.slice(0, 8)}.json`;
  link.click();
  URL.revokeObjectURL(link.href);
}

// ``file`` is a File, or anything with its arrayBuffer().
async function readPayslip(file, sample = false) {
  const id = ++_readId;
  const current = () => id === _readId;
  withdrawCase();
  show("ps-review", false);
  setStatus("payslip.reading");
  try {
    await payslipModule();
    const words = await pdfWords(await file.arrayBuffer());
    if (!current()) return;
    if (words.map(word => word.at(-1)).join("").replace(/\s/g, "").length < 40) {
      setStatus("payslip.scan");
      return;
    }
    _reading = py("_payslip.read_payslip_json", JSON.stringify(words), JSON.stringify(_lists.ccnls));
    nameLevel(_reading);
    _reading.sample = sample;
    setStatus(sample ? "payslip.read_sample" : "payslip.read");
    renderReading();
  } catch (err) {
    if (current()) setStatus("payslip.failed", { detail: String(err) });
  }
}

function readSample() {
  document.getElementById("ps-file").value = "";
  return readPayslip({
    arrayBuffer: async () => {
      const resp = await fetch(SAMPLE);
      if (!resp.ok) throw new Error(`sample-payslip.pdf: ${resp.status}`);
      return resp.arrayBuffer();
    },
  }, true);
}

// Redraw what this script wrote; the fields keep what the visitor corrected
// and the case keeps its consent.
function redrawPayslip() {
  if (_status) setStatus(_status.key, _status.vars);
  if (_reading) renderReadingNotes();
  if (_compared) renderComparison(_compared);
}

function wirePayslip() {
  document.getElementById("ps-file").addEventListener("change", e => {
    const file = e.target.files[0];
    if (file) readPayslip(file);
  });
  document.getElementById("ps-sample-btn").addEventListener("click", readSample);
  document.getElementById("ps-compare-btn").addEventListener("click", comparePayslip);
  // Any edit of a field withdraws the case compared before it.
  for (const kind of ["input", "change"]) {
    document.getElementById("ps-fields").addEventListener(kind, withdrawCase);
  }
  document.getElementById("ps-consent").addEventListener("change", e => {
    document.getElementById("ps-send-btn").disabled = !(e.target.checked && _shown && !_sending);
  });
  document.getElementById("ps-send-btn").addEventListener("click", sendCase);
  document.getElementById("ps-download-btn").addEventListener("click", downloadCase);
}
