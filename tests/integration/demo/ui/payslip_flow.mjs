// Drive demo/payslip.js with a stand-in page, Python and network, and
// print what each scenario sent and showed, as JSON, for test_payslip_flow.py.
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
  const posts = [];
  const pending = [];
  let caseNumber = 0;
  const context = {
    console,
    URLSearchParams,
    Blob: class { constructor(parts) { this.text = parts.join(""); } },
    URL: { createObjectURL: blob => `blob:${blob.text}`, revokeObjectURL() {} },
    document: {
      getElementById: element,
      createElement: () => new Element("a"),
    },
    show: (id, visible) => { element(id).hidden = !visible; },
    t: (key, values = {}) => `${key}${values.id ? `:${values.id}` : ""}${values.detail ? `:${values.detail}` : ""}`,
    esc: text => String(text),
    fmt: number => String(number),
    fmtNumber: number => String(number),
    _lists: { ccnls: [], regioni: [] },
    // The fields of the review: the part-time share decides whether the
    // engine accepts the case.
    py: (call, ...args) => {
      if (call === "_payslip.payload_json") {
        caseNumber += 1;
        const fields = JSON.parse(args[0]);
        return { schema: "1", case_id: `case-${caseNumber}`, part_time: fields.part_time ?? "" };
      }
      if (call === "_payslip.compare_payslip") {
        const sent = JSON.parse(args[0]);
        // As demo/payslip.py: a refusal of the engine is an answer, a
        // missing fact leaves nothing to compare; "x" stands for a failure.
        const assumptions = [{ field: "headcount", value: "15", source: "assumed" }];
        if (sent.part_time === "0") return { error: "InvalidInputError", detail: "weekly hours must be positive", assumptions };
        if (sent.part_time === "") return { error: "missing_facts" };
        if (sent.part_time === "x") throw new Error("PythonError: broken");
        return { totals: [], blockers: [], assumptions };
      }
      if (call === "_payslip.read_payslip_json") {
        const ccnl = JSON.parse(args[0])[0].at(-1)[0];
        return { fields: { ccnl }, sources: {}, elements: [], discarded: [], missing: [] };
      }
      if (call === "load_ccnl_levels") {
        return { A: [{ code: "ALV" }], B: [{ code: "BLV" }] }[args[0]] ?? [];
      }
      throw new Error(`unexpected call ${call}`);
    },
    fetch: (url, options) => new Promise(resolve => {
      posts.push(new URLSearchParams(options.body).get("entry.1"));
      pending.push(resolve);
    }),
  };
  vm.createContext(context);
  const source = readFileSync(script, "utf8").replace(
    /const PAYSLIP_FORM = \{[^}]*\};/,
    'const PAYSLIP_FORM = { action: "https://form.test/formResponse", entry: "entry.1", notice: "" };',
  );
  vm.runInContext(source, context);
  vm.runInContext("_reading = { fields: {}, sources: {}, elements: [], discarded: [], missing: [] };", context);
  vm.runInContext("wirePayslip();", context);
  return { context, element, posts, pending };
}

async function compare(page, partTime) {
  page.element("ps-part_time").value = partTime;
  vm.runInContext("comparePayslip();", page.context);
}

async function consent(page) {
  const box = page.element("ps-consent");
  box.checked = true;
  await box.fire("change");
}

const send = page => vm.runInContext("sendCase()", page.context);

const results = {};

// A case consented to, then a field made invalid: nothing can be sent.
{
  const page = scenario();
  await compare(page, "1");
  await consent(page);
  const ready = !page.element("ps-send-btn").disabled;
  await page.element("ps-fields").fire("input", page.element("ps-part_time"));
  await compare(page, "0");
  await send(page);
  results.invalid_after_consent = {
    ready,
    consent: page.element("ps-consent").checked,
    button_disabled: page.element("ps-send-btn").disabled,
    shown: page.element("ps-case-json").textContent,
    posts: page.posts.length,
  };
}

// A slow send, another case compared meanwhile: the confirmation names
// the case sent, and a double click sends once.
{
  const page = scenario();
  await compare(page, "1");
  await consent(page);
  const shown = page.element("ps-case-json").textContent;
  const first = send(page);
  const second = send(page);
  await compare(page, "0.5");
  page.pending.forEach(resolve => resolve({}));
  await Promise.all([first, second]);
  results.slow_send = {
    posts: page.posts,
    sent_is_shown: page.posts[0] === shown,
    status: page.element("ps-send-status").textContent,
  };
}

// A new file withdraws the consent given to the case before it.
{
  const page = scenario();
  await compare(page, "1");
  await consent(page);
  vm.runInContext("pdfWords = async () => []; payslipModule = async () => {};", page.context);
  await vm.runInContext("readPayslip({ arrayBuffer: async () => new ArrayBuffer(0) })", page.context);
  await send(page);
  results.new_file = {
    consent: page.element("ps-consent").checked,
    button_disabled: page.element("ps-send-btn").disabled,
    posts: page.posts.length,
  };
}

// The example payslip is compared, and there is nothing to consent to.
{
  const page = scenario();
  vm.runInContext("payslipModule = async () => {}; pdfWords = async () => [['A'.padEnd(200, ' x')]];", page.context);
  page.context.fetch = async () => ({ ok: true, arrayBuffer: async () => new ArrayBuffer(0) });
  await vm.runInContext("readSample()", page.context);
  await compare(page, "1");
  await consent(page);
  await send(page);
  results.sample = {
    compare_shown: !page.element("ps-compare").hidden,
    note_shown: !page.element("ps-sample-note").hidden,
    send_shown: !page.element("ps-send").hidden,
    button_disabled: page.element("ps-send-btn").disabled,
    case_shown: page.element("ps-case-json").textContent !== "",
    posts: page.posts.length,
  };
}

// Another language redraws the texts: the fields, the case and the consent
// given to it stay.
{
  const page = scenario();
  await compare(page, "1");
  await consent(page);
  const fields = page.element("ps-fields");
  fields.innerHTML = "corrected";
  const shown = page.element("ps-case-json").textContent;
  vm.runInContext("redrawPayslip();", page.context);
  results.language = {
    fields_kept: fields.innerHTML === "corrected",
    case_kept: page.element("ps-case-json").textContent === shown && shown !== "",
    consent: page.element("ps-consent").checked,
    button_enabled: !page.element("ps-send-btn").disabled,
  };
}

// The download is the text on the page.
{
  const page = scenario();
  await compare(page, "1");
  const links = [];
  page.context.document.createElement = () => {
    const link = new Element("a");
    links.push(link);
    return link;
  };
  vm.runInContext("downloadCase();", page.context);
  results.download = links[0].href === `blob:${page.element("ps-case-json").textContent}`;
}

// A reading that finishes after a later file was chosen changes nothing:
// the fields, the case, its download and the consent stay those of B.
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
  await consent(page);
  const shown = page.element("ps-case-json").textContent;
  const fields = page.element("ps-fields").innerHTML;
  if (outcome === "success") texts.get("A").resolve([["A".padEnd(200, " x")]]);
  else if (outcome === "error") texts.get("A").reject(new Error("broken PDF"));
  else texts.get("A").resolve([]);
  await first;
  const links = [];
  page.context.document.createElement = () => {
    const link = new Element("a");
    links.push(link);
    return link;
  };
  vm.runInContext("downloadCase();", page.context);
  results[`late_${outcome}`] = {
    fields_kept: page.element("ps-fields").innerHTML === fields,
    fields_of_b: fields.includes("BLV") && !fields.includes("ALV"),
    case_kept: page.element("ps-case-json").textContent === shown && shown !== "",
    download_is_case: links[0]?.href === `blob:${shown}`,
    consent: page.element("ps-consent").checked,
    button_enabled: !page.element("ps-send-btn").disabled,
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
  page.element("ps-ccnl").value = "A";
  await page.element("ps-ccnl").fire("change");
  results.levels = {
    new_reading: levels.includes("BLV") && !levels.includes("ALV"),
    manual_change: page.element("ps-level").outerHTML.includes("ALV"),
  };
}

// Each way a comparison ends, after consent on a compared case: refused by
// the engine (shown, sendable), incomplete and failed (nothing to send).
// The consent given before is withdrawn every time.
for (const [outcome, partTime] of [["refused", "0"], ["incomplete", ""], ["failed", "x"]]) {
  const page = scenario();
  await compare(page, "1");
  await consent(page);
  await compare(page, partTime);
  results[`outcome_${outcome}`] = {
    consent: page.element("ps-consent").checked,
    compare_shown: !page.element("ps-compare").hidden,
    send_shown: !page.element("ps-send").hidden,
    case_shown: page.element("ps-case-json").textContent !== "",
    assumptions: page.element("ps-compare-assumptions").innerHTML.includes("payslip.assumption.headcount"),
  };
}

console.log(JSON.stringify(results));
