// Load the demo in Pyodide as the browser does, before it is deployed:
// the wheel, app.py and one calculation of the hero example, then the
// payslip reader as payslip.js loads it, a reading, a text-less PDF, and
// the same calculation and its snippet again: the reader must leave the
// simulator unchanged.
// Usage: node demo/smoke.mjs <wheel> <app.py> <payslip.py> <payslip.js> <payslip text>
import { readFileSync } from "node:fs";
import { basename } from "node:path";
import { loadPyodide } from "pyodide";

const [wheel, app, payslipPy, payslipJs, payslipText] = process.argv.slice(2);
const pyodide = await loadPyodide();
await pyodide.loadPackage(["pydantic", "micropip"]);
const target = `/tmp/${basename(wheel)}`;
pyodide.FS.writeFile(target, readFileSync(wheel));
await pyodide.pyimport("micropip").install(`emfs:${target}`);
pyodide.runPython(readFileSync(app, "utf8"));
const contracts = JSON.parse(pyodide.runPython("list_ccnls()"));
if (contracts.length === 0) throw new Error("no CCNL listed");
const params = JSON.stringify({
  ccnl: "commercio-confcommercio", level: "4", contract: "permanent", headcount: 20,
});
const result = JSON.parse(pyodide.runPython(`compute_salary(${JSON.stringify(params)})`));
if (result.error) throw new Error(result.error);
if (!(result.annual_net > 0)) throw new Error("no net computed");

const loader = readFileSync(payslipJs, "utf8").match(/const LOAD_PAYSLIP = (\[[\s\S]*?\])\.join/);
if (!loader) throw new Error("payslip.js has no LOAD_PAYSLIP");
pyodide.globals.set("_payslip_source", readFileSync(payslipPy, "utf8"));
pyodide.runPython(JSON.parse(loader[1].replace(/,\s*\]$/, "]")).join("\n"));
// One word per row, as pdfWords of payslip.js gives them.
const words = readFileSync(payslipText, "utf8").split("\n").filter(line => line.trim())
  .map((line, row) => [1, row * 10, 0, line.length * 5, 8, line]);
const reading = JSON.parse(pyodide.runPython(
  `_payslip.read_payslip_json(${JSON.stringify(JSON.stringify(words))}, ${JSON.stringify(JSON.stringify(contracts))})`,
));
if (!reading.fields.net) throw new Error("the payslip reader found no net");
const blank = JSON.parse(pyodide.runPython(`_payslip.read_payslip_json("[]", "[]")`));
if (blank.fields.net) throw new Error("a blank text gave a net");
const again = JSON.parse(pyodide.runPython(`compute_salary(${JSON.stringify(params)})`));
if (again.error || again.annual_net !== result.annual_net) {
  throw new Error(`the simulator changed after the reader: ${again.error ?? again.annual_net}`);
}
const snippet = JSON.parse(pyodide.runPython(`scenario_snippet(${JSON.stringify(params)})`)).code;
if (!snippet.includes("PayrollEngine")) throw new Error("no snippet");
if (!snippet.includes('print("Lordo:"') || !snippet.includes('print("Costo datore:"')) {
  throw new Error("snippet labels are not Italian");
}
console.log(`demo ok: ${contracts.length} CCNLs, net ${result.annual_net}, reader and simulator together`);
