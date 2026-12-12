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
    // The fields of the review: the part-time share decides whether the
    // engine accepts the case.
    py: (call, ...args) => {
      if (call === "_payslip.payload_json") {
        caseNumber += 1;
        const fields = JSON.parse(args[0]);
        return { schema: "1", case_id: `case-${caseNumber}`, part_time: fields.part_time ?? "1" };
      }
      if (call === "_payslip.compare_payslip") {
        const sent = JSON.parse(args[0]);
        if (sent.part_time === "0") throw new Error("InvalidInputError: weekly hours must be positive");
        return { totals: [], blockers: [] };
      }
      if (call === "load_ccnl_levels" || call === "list_ccnls" || call === "list_regioni") return [];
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
  vm.runInContext("pdfText = async () => ''; payslipModule = async () => {};", page.context);
  await vm.runInContext("readPayslip({ arrayBuffer: async () => new ArrayBuffer(0) })", page.context);
  await send(page);
  results.new_file = {
    consent: page.element("ps-consent").checked,
    button_disabled: page.element("ps-send-btn").disabled,
    posts: page.posts.length,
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

console.log(JSON.stringify(results));
