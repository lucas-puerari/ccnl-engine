// Read a payslip PDF in the browser, show what was found and compare it with
// the engine.  Nothing leaves the page: neither the PDF, nor its text, nor
// the fields.  Any change (a field, a new file, an error) clears the
// comparison.  Relies on page.js and engine.js.

const PDFJS = "./vendor/pdfjs/pdf.min.mjs?build=WHEEL_BUILD";
const PDFJS_WORKER = "./vendor/pdfjs/pdf.worker.min.mjs?build=WHEEL_BUILD";
// An invented payslip, for a visitor who has none at hand.
const SAMPLE = "./sample-payslip.pdf?build=WHEEL_BUILD";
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

// Clear the comparison on the page.
function clearComparison() {
  _compared = null;
  document.getElementById("ps-compare-failed").textContent = "";
  document.getElementById("ps-compare-assumptions").innerHTML = "";
  show("ps-compare", false);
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

// The line a field was read from, shown on the mark beside its name.
function sourceMark(source) {
  if (!source) return "";
  return `<span class="tip" tabindex="0" role="note" aria-label="${esc(source)}" data-tip="${esc(source)}">i</span>`;
}

function renderReading() {
  const fields = _reading.fields;
  const names = ["ccnl", "level", "category", "contract", "competence", "region", ...NUMBER_FIELDS];
  document.getElementById("ps-fields").innerHTML = names.map(name =>
    `<div${name === "ccnl" ? ' class="full"' : ""}><div class="label-row">` +
    `<label for="ps-${name}" data-i18n="payslip.field.${name}">${esc(t(`payslip.field.${name}`))}</label>` +
    `${sourceMark(_reading.sources[name])}</div>${payslipInput(name, fields[name], fields.ccnl)}</div>`).join("");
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

// Compared, refused by the engine or incomplete: the page says which.  Failed
// (an exception): only the status says why.
function comparePayslip() {
  clearComparison();
  let result;
  try {
    const fields = confirmedFields();
    const facts = py("_payslip.typed_facts_json", JSON.stringify(fields), JSON.stringify(closedLists(fields)));
    result = py("_payslip.compare_payslip", JSON.stringify(facts));
  } catch (err) {
    document.getElementById("ps-compare-failed").textContent = t("payslip.compare.failed", { detail: String(err) });
    return;
  }
  _compared = result;
  renderComparison(result);
  show("ps-compare", true);
  document.getElementById("ps-compare").scrollIntoView({ behavior: "smooth", block: "start" });
  show("ps-sample-note", Boolean(_reading.sample));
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

// ``file`` is a File, or anything with its arrayBuffer().
async function readPayslip(file, sample = false) {
  const id = ++_readId;
  const current = () => id === _readId;
  clearComparison();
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

// Redraw what this script wrote; the fields keep what the visitor corrected.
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
  // Any edit of a field clears the comparison made before it.
  for (const kind of ["input", "change"]) {
    document.getElementById("ps-fields").addEventListener(kind, clearComparison);
  }
}
