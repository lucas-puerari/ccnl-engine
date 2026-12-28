// Drive demo/payslip.js with a stand-in page and Python, and
// print what each scenario showed, as JSON, for test_payslip_flow.py.
// Usage: node payslip_flow.mjs <path to demo/payslip.js>
import { readFileSync } from "node:fs";
import vm from "node:vm";

const [script] = process.argv.slice(2);

class Element {
  constructor(id) {
    this.id = id;
    this.value = "";
    this.checked = false;
    this.disabled = false;
    this.hidden = false;
    this.textContent = "";
    this.innerHTML = "";
    this.outerHTML = "";
    this.href = "";
    this.listeners = {};
  }
  addEventListener(kind, handler) {
    (this.listeners[kind] ??= []).push(handler);
  }
  async fire(kind, target = this) {
    for (const handler of this.listeners[kind] ?? []) await handler({ target });
  }
  click() {}
  scrollIntoView() {}
}

function scenario() {
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, new Element(id));
    return elements.get(id);
  };
  const context = {
    console,
    document: {
      getElementById: element,
      createElement: () => new Element("a"),
    },
    show: (id, visible) => { element(id).hidden = !visible; },
    t: (key, values = {}) => `${key}${values.detail ? `:${values.detail}` : ""}`,
    esc: text => String(text),
    fmt: number => String(number),
    fmtNumber: number => String(number),
    _lists: { ccnls: [], regioni: [] },
    // The fields of the review: the part-time share decides whether the
    // engine accepts the facts.
    py: (call, ...args) => {
      if (call === "_payslip.typed_facts_json") {
        return { part_time: JSON.parse(args[0]).part_time ?? "" };
      }
      if (call === "_payslip.compare_payslip") {
        const facts = JSON.parse(args[0]);
        // As demo/payslip.py: a refusal of the engine is an answer, a
        // missing fact leaves nothing to compare; "x" stands for a failure.
        const assumptions = [{ field: "headcount", value: "15", source: "assumed" }];
        if (facts.part_time === "0") return { error: "InvalidInputError", detail: "weekly hours must be positive", assumptions };
        if (facts.part_time === "") return { error: "missing_facts" };
        if (facts.part_time === "x") throw new Error("PythonError: broken");
        return { totals: [], blockers: [], assumptions };
      }
      if (call === "_payslip.read_payslip_json") {
        const ccnl = JSON.parse(args[0])[0].at(-1)[0];
        return { fields: { ccnl }, sources: { ccnl: `CCNL: ${ccnl}` }, elements: [], discarded: [], missing: [] };
      }
      if (call === "load_ccnl_levels") {
        return { A: [{ code: "ALV" }], B: [{ code: "BLV" }] }[args[0]] ?? [];
      }
      throw new Error(`unexpected call ${call}`);
    },
  };
  vm.createContext(context);
  vm.runInContext(readFileSync(script, "utf8"), context);
  vm.runInContext("_reading = { fields: {}, sources: {}, elements: [], discarded: [], missing: [] };", context);
  vm.runInContext("wirePayslip();", context);
  return { context, element };
}

async function compare(page, partTime) {
  page.element("ps-part_time").value = partTime;
  vm.runInContext("comparePayslip();", page.context);
}

const results = {};

const shown = page => !page.element("ps-compare").hidden;

// A field changed after a comparison clears it.
{
  const page = scenario();
  await compare(page, "1");
  const before = shown(page);
  await page.element("ps-fields").fire("input", page.element("ps-part_time"));
  results.field_changed = { before, after: shown(page) };
}

// A new file clears the comparison of the one before it.
{
  const page = scenario();
  await compare(page, "1");
  vm.runInContext("pdfWords = async () => []; payslipModule = async () => {};", page.context);
  await vm.runInContext("readPayslip({ arrayBuffer: async () => new ArrayBuffer(0) })", page.context);
  results.new_file = { shown: shown(page), status: page.element("ps-status").textContent };
}

// The example payslip is compared like any other, and named as an example.
{
  const page = scenario();
  vm.runInContext("payslipModule = async () => {}; pdfWords = async () => [['A'.padEnd(200, ' x')]];", page.context);
  page.context.fetch = async () => ({ ok: true, arrayBuffer: async () => new ArrayBuffer(0) });
  await vm.runInContext("readSample()", page.context);
  await compare(page, "1");
  results.sample = { shown: shown(page), note_shown: !page.element("ps-sample-note").hidden };
}

// Another language redraws the texts: the fields and the comparison stay.
{
  const page = scenario();
  await compare(page, "1");
  const fields = page.element("ps-fields");
  fields.innerHTML = "corrected";
  vm.runInContext("redrawPayslip();", page.context);
  results.language = { fields_kept: fields.innerHTML === "corrected", shown: shown(page) };
}

// A reading that finishes after a later file was chosen changes nothing:
// the fields and the comparison stay those of B.
for (const outcome of ["success", "error", "scan"]) {
  const page = scenario();
  const texts = new Map();
  vm.runInContext("payslipModule = async () => {};", page.context);
  page.context.pdfWordsFor = buffer => new Promise((resolve, reject) => {
    texts.set(buffer.name, { resolve, reject });
  });
  vm.runInContext("pdfWords = buffer => pdfWordsFor(buffer);", page.context);
  const file = name => ({ arrayBuffer: async () => ({ name }) });
  const first = vm.runInContext("readPayslip", page.context)(file("A"));
  const second = vm.runInContext("readPayslip", page.context)(file("B"));
  await new Promise(resolve => setImmediate(resolve));
  texts.get("B").resolve([["B".padEnd(200, " x")]]);
  await second;
  await compare(page, "1");
  const fields = page.element("ps-fields").innerHTML;
  if (outcome === "success") texts.get("A").resolve([["A".padEnd(200, " x")]]);
  else if (outcome === "error") texts.get("A").reject(new Error("broken PDF"));
  else texts.get("A").resolve([]);
  await first;
  results[`late_${outcome}`] = {
    fields_kept: page.element("ps-fields").innerHTML === fields,
    fields_of_b: fields.includes("BLV") && !fields.includes("ALV"),
    shown: shown(page),
    status: page.element("ps-status").textContent,
  };
}

// The levels of a new reading are those of its contract, whatever the
// contract of the selector left by the previous document; a manual change
// of contract then lists the levels of the one chosen.
{
  const page = scenario();
  vm.runInContext("payslipModule = async () => {}; pdfWords = async buffer => [[buffer.name.padEnd(200, ' x')]];", page.context);
  const read = vm.runInContext("readPayslip", page.context);
  await read({ arrayBuffer: async () => ({ name: "A" }) });
  page.element("ps-ccnl").value = "A";
  await read({ arrayBuffer: async () => ({ name: "B" }) });
  const levels = page.element("ps-fields").innerHTML;
  results.sources = { marks: levels.split('class="tip"').length - 1, text: levels.includes('data-tip="CCNL: B"') };
  page.element("ps-ccnl").value = "A";
  await page.element("ps-ccnl").fire("change");
  results.levels = {
    new_reading: levels.includes("BLV") && !levels.includes("ALV"),
    manual_change: page.element("ps-level").outerHTML.includes("ALV"),
  };
}

// Each way a comparison ends: refused by the engine and incomplete are shown,
// failed is not.
for (const [outcome, partTime] of [["refused", "0"], ["incomplete", ""], ["failed", "x"]]) {
  const page = scenario();
  await compare(page, "1");
  await compare(page, partTime);
  results[`outcome_${outcome}`] = {
    shown: shown(page),
    assumptions: page.element("ps-compare-assumptions").innerHTML.includes("payslip.assumption.headcount"),
  };
}

console.log(JSON.stringify(results));
