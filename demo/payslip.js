// Read a payslip PDF in the browser, show what was found, compare it with
// the engine and, on explicit consent, send the typed case to the project
// form.  The PDF and its text never leave the page; only the case built by
// payslip.py::payload (numbers, a year-month, codes) is sent, with no
// cookie and no referrer.  Relies on ui.js: py(), t(), esc(), _pyodide.

const PDFJS = "./vendor/pdfjs/pdf.min.mjs?build=WHEEL_BUILD";
const PDFJS_WORKER = "./vendor/pdfjs/pdf.worker.min.mjs?build=WHEEL_BUILD";
// The form the cases go to: its action URL, the entry id of its single
// question, and its page, which holds the full privacy notice.  Empty
// values hide the send button.
const PAYSLIP_FORM = {
  action: "https://docs.google.com/forms/d/e/1FAIpQLSeD96lpPcGn9E09PFR1sX5Fi5CBG8J0ZfQFqwAptKyuti3NuQ/formResponse",
  entry: "entry.1002228569",
  notice: "https://docs.google.com/forms/d/e/1FAIpQLSeD96lpPcGn9E09PFR1sX5Fi5CBG8J0ZfQFqwAptKyuti3NuQ/viewform",
};

let _payslipReady = false;
let _reading = null;
let _case = null;

async function payslipModule() {
  if (_payslipReady) return;
  const resp = await fetch("./payslip.py?build=WHEEL_BUILD");
  if (!resp.ok) throw new Error(`payslip.py: ${resp.status}`);
  _pyodide.runPython(await resp.text());
  _payslipReady = true;
}

// The text of a PDF, one line per row of glyphs, page after page.
async function pdfText(buffer) {
  const pdfjs = await import(PDFJS);
  pdfjs.GlobalWorkerOptions.workerSrc = PDFJS_WORKER;
  const doc = await pdfjs.getDocument({ data: buffer, isEvalSupported: false }).promise;
  const lines = [];
  for (let n = 1; n <= doc.numPages; n++) {
    const content = await (await doc.getPage(n)).getTextContent();
    const rows = new Map();
    for (const item of content.items) {
      if (!("str" in item) || !item.str.trim()) continue;
      const y = Math.round(item.transform[5]);
      if (!rows.has(y)) rows.set(y, []);
      rows.get(y).push([item.transform[4], item.str]);
    }
    for (const y of [...rows.keys()].sort((a, b) => b - a)) {
      lines.push(rows.get(y).sort((a, b) => a[0] - b[0]).map(r => r[1]).join("  "));
    }
  }
  return lines.join("\n");
}

const NUMBER_FIELDS = [
  "gross", "inps_base", "employee_contributions", "irpef_taxable", "irpef",
  "regional_surtax", "municipal_surtax", "net", "tfr", "part_time",
  "seniority_months", "days_worked", "hours_worked",
];

function payslipInput(name, value) {
  const id = `ps-${name}`;
  if (name === "competence") {
    return `<input type="month" id="${id}" class="input input-bordered input-sm" value="${esc(value ?? "")}">`;
  }
  if (["ccnl", "level", "region", "category", "contract"].includes(name)) {
    const options = payslipOptions(name);
    const opts = options.map(o =>
      `<option value="${esc(o.code)}"${o.code === value ? " selected" : ""}>${esc(o.label)}</option>`).join("");
    return `<select id="${id}" class="select select-bordered select-sm"><option value=""></option>${opts}</select>`;
  }
  return `<input type="number" step="0.01" id="${id}" class="input input-bordered input-sm" value="${esc(value ?? "")}">`;
}

function payslipOptions(name) {
  if (name === "ccnl") return py("list_ccnls").map(c => ({ code: c.id, label: c.name }));
  if (name === "region") return py("list_regioni").map(r => ({ code: r.code, label: r.name }));
  if (name === "level") {
    const ccnl = document.getElementById("ps-ccnl")?.value || _reading?.fields.ccnl;
    if (!ccnl) return [];
    return py("load_ccnl_levels", ccnl).map(l => ({ code: l.code, label: l.code }));
  }
  if (name === "category") return ["operaio", "impiegato", "quadro"].map(c => ({ code: c, label: t(`form.category.${c}`) }));
  return ["permanent", "fixed_term", "apprentice"].map(c => ({ code: c, label: t(`contract.${c}`) }));
}

function renderReading() {
  const fields = _reading.fields;
  const names = ["ccnl", "level", "category", "contract", "competence", "region", ...NUMBER_FIELDS];
  const rows = names.map(name => {
    const source = _reading.sources[name];
    return `<tr><th>${esc(t(`payslip.field.${name}`))}</th><td>${payslipInput(name, fields[name])}</td>` +
      `<td class="ps-source">${source ? esc(source) : ""}</td></tr>`;
  }).join("");
  document.getElementById("ps-fields").innerHTML = rows;
  document.getElementById("ps-elements").textContent =
    _reading.elements.map(e => `${t(`payslip.element.${e.code}`)} ${fmt(Number(e.amount))}`).join(" · ") || t("payslip.none");
  document.getElementById("ps-discarded").textContent =
    _reading.discarded.map(k => t(`payslip.discarded.${k}`)).join(", ") || t("payslip.none");
  document.getElementById("ps-missing").textContent =
    _reading.missing.map(k => t(`payslip.field.${k}`)).join(", ") || t("payslip.none");
  const ccnl = document.getElementById("ps-ccnl");
  ccnl.addEventListener("change", () => {
    document.getElementById("ps-level").outerHTML = payslipInput("level", "");
  });
  show("ps-review", true);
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
    ccnl: py("list_ccnls").map(c => c.id),
    level: levels,
    region: py("list_regioni").map(r => r.code),
  };
}

function comparePayslip() {
  const fields = confirmedFields();
  _case = py("payload_json", JSON.stringify(fields), JSON.stringify(closedLists(fields)));
  const result = py("compare_payslip", JSON.stringify(_case));
  const body = document.getElementById("ps-compare-body");
  if (result.error) {
    body.innerHTML = `<tr><td colspan="4">${esc(t(`payslip.error.${result.error}`, { detail: result.detail ?? "" }))}</td></tr>`;
  } else {
    body.innerHTML = result.totals.map(r =>
      `<tr><td>${esc(t(`trust.total.${r.total}`))}</td><td>${fmt(Number(r.payslip))}</td>` +
      `<td>${fmt(Number(r.engine))}</td><td>${fmt(Number(r.delta))}</td></tr>`).join("");
  }
  document.getElementById("ps-compare-blockers").textContent =
    result.blockers?.length ? t("payslip.compare.blockers", { n: result.blockers.length }) : "";
  show("ps-compare", true);
  show("ps-send", true);
  document.getElementById("ps-case-json").textContent = JSON.stringify(_case, null, 2);
  const configured = PAYSLIP_FORM.action && PAYSLIP_FORM.entry;
  show("ps-send-form", Boolean(configured));
  if (PAYSLIP_FORM.notice) document.getElementById("ps-notice-link").href = PAYSLIP_FORM.notice;
}

async function sendCase() {
  const status = document.getElementById("ps-send-status");
  const body = new URLSearchParams({ [PAYSLIP_FORM.entry]: JSON.stringify(_case) });
  try {
    // An opaque reply: the page cannot tell a success from a failure.
    await fetch(PAYSLIP_FORM.action, {
      method: "POST", mode: "no-cors", credentials: "omit",
      referrerPolicy: "no-referrer", body,
    });
    status.textContent = t("payslip.send.done", { id: _case.case_id });
  } catch (err) {
    status.textContent = t("payslip.send.failed");
  }
  document.getElementById("ps-consent").checked = false;
  document.getElementById("ps-send-btn").disabled = true;
}

function downloadCase() {
  const blob = new Blob([JSON.stringify(_case, null, 2)], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `payslip-case-${_case.case_id.slice(0, 8)}.json`;
  link.click();
  URL.revokeObjectURL(link.href);
}

async function readPayslip(file) {
  const status = document.getElementById("ps-status");
  show("ps-review", false); show("ps-compare", false); show("ps-send", false);
  status.textContent = t("payslip.reading");
  try {
    await payslipModule();
    const text = await pdfText(await file.arrayBuffer());
    if (text.replace(/\s/g, "").length < 40) {
      status.textContent = t("payslip.scan");
      return;
    }
    _reading = py("read_payslip_json", text, JSON.stringify(py("list_ccnls")));
    status.textContent = t("payslip.read");
    renderReading();
  } catch (err) {
    status.textContent = t("payslip.failed", { detail: String(err) });
  }
}

function wirePayslip() {
  document.getElementById("ps-file").addEventListener("change", e => {
    const file = e.target.files[0];
    if (file) readPayslip(file);
  });
  document.getElementById("ps-compare-btn").addEventListener("click", comparePayslip);
  document.getElementById("ps-consent").addEventListener("change", e => {
    document.getElementById("ps-send-btn").disabled = !e.target.checked;
  });
  document.getElementById("ps-send-btn").addEventListener("click", sendCase);
  document.getElementById("ps-download-btn").addEventListener("click", downloadCase);
  document.getElementById("ps-file").disabled = false;
}
