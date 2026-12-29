// The engine in the browser: Pyodide, the wheel and app.py.  Only the pages
// that calculate load it; the home does not.  Relies on page.js.
//
// The page stays readable while the engine loads: its controls sit in
// <fieldset class="tool" disabled>, enabled once the engine answers.

let _pyodide = null;
// The lists of the forms, as app.py::lists() returns them.
let _lists = null;

function py(call, ...args) {
  const encoded = args.map(a => JSON.stringify(a)).join(", ");
  return JSON.parse(_pyodide.runPython(`${call}(${encoded})`));
}

function setProgress(pct, key) {
  document.getElementById("engine-progress").value = pct;
  document.getElementById("engine-msg").textContent = t(key);
}

async function loadEngine() {
  setProgress(5, "loading.runtime");
  const pyodide = await loadPyodide();
  setProgress(30, "loading.deps");
  await pyodide.loadPackage(["pydantic", "micropip"]);
  setProgress(60, "loading.engine");
  const micropip = pyodide.pyimport("micropip");
  // WHEEL_VERSION and WHEEL_BUILD are replaced by scripts/distribution/site/build.py;
  // WHEEL_BUILD names the deploy, so a cached wheel is never reused.
  const wheelUrl = new URL("./wheels/WHEEL_BUILD/italian_payroll_engine-WHEEL_VERSION-py3-none-any.whl", window.location.href).href;
  await micropip.install(wheelUrl);
  setProgress(80, "loading.app");
  const resp = await fetch("./app.py?build=WHEEL_BUILD");
  if (!resp.ok) throw new Error(`app.py: ${resp.status}`);
  pyodide.runPython(await resp.text());
  _pyodide = pyodide;
}

// The build writes the lists in lists.json: listing the CCNLs in the browser
// reads the whole bundle and takes seconds.  Python makes them when the file
// is missing, or older than the year the engine now computes.
async function loadLists() {
  let served = null;
  try {
    const resp = await fetch("./lists.json?build=WHEEL_BUILD");
    if (resp.ok) served = await resp.json();
  } catch (e) {
    console.warn("lists.json load failed:", e);
  }
  _lists = served?.year === py("default_year") ? served : py("lists");
}

// The public form for a wrong amount, filled in with what the calculation
// used.  Nothing read in a payslip goes there but its contract, level and month.
function linkReport(facts) {
  const { ccnl, level, period, details } = facts;
  const name = _lists.ccnls.find(c => c.id === ccnl)?.name ?? ccnl ?? "";
  const query = new URLSearchParams({ template: "wrong-amount.yml", ccnl: name, level: level ?? "", period: String(period ?? ""), details: [...details.filter(Boolean), "engine WHEEL_VERSION"].join(", ") });
  document.getElementById("report-link").href = `https://github.com/lucas-puerari/italian-payroll-engine/issues/new?${query}`;
}

// Let the browser paint before a long synchronous run.
function painted() {
  return new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve, 0)));
}

// Start a page that calculates: prepare() before the engine is there but with
// the strings loaded, since t() gives a bare key without them; ready() once
// the engine answers.
async function startTool({ prepare = () => {}, ready }) {
  await startPage();
  prepare();
  document.getElementById("engine-retry").addEventListener("click", () => location.reload());
  try {
    await loadEngine();
    await loadLists();
    await ready();
    for (const el of document.querySelectorAll("fieldset.tool")) el.disabled = false;
    show("engine-status", false);
  } catch (err) {
    console.error(err);
    document.getElementById("engine-msg").textContent = t("loading.error");
    document.getElementById("engine-error").textContent = String(err);
    show("engine-progress", false);
    show("engine-failed", true);
  }
}
