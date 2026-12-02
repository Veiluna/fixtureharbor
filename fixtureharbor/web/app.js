"use strict";
const $ = id => document.getElementById(id);
const pretty = value => JSON.stringify(value, null, 2);

async function api(path, value) {
  const response = await fetch("/__fixtureharbor/" + path, value === undefined ? {} : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(value)
  });
  const data = await response.json();
  if (!response.ok) throw Error(data.error || response.statusText);
  return data;
}

function action(id, fn) {
  $(id).addEventListener("click", async () => {
    if ($(id).disabled) return;
    $(id).disabled = true;
    try {
      await fn();
      if ($("notice").className === "error") {
        $("notice").textContent = "Operation completed.";
        $("notice").className = "success";
      }
    } catch (error) {
      $("notice").textContent = error.message;
      $("notice").className = "error";
    } finally { $(id).disabled = false; }
  });
}

async function refresh(selected) {
  const versions = await api("versions");
  $("version").replaceChildren(...versions.map(version => {
    const option = document.createElement("option");
    option.value = version.version;
    option.textContent = version.name + " / " + version.version.slice(0, 12);
    return option;
  }));
  if (selected) { $("version").value = selected; reset(); }
  for (const id of ["before", "after"]) {
    $(id).replaceChildren(...[...$("version").options].map(option => option.cloneNode(true)));
  }
}

action("import", async () => {
  const result = await api("import", {source: $("scenario").value});
  await refresh(result.version);
  $("notice").textContent = "Validated and saved / " + result.version.slice(0, 12);
  $("notice").className = "success";
});
action("load", async () => {
  $("scenario").value = (await api("scenario", {version: $("version").value})).source;
  $("notice").textContent = "Loaded selected immutable version.";
});
refresh().then(() => { if ($("version").value) $("load").click(); })
  .catch(error => { $("notice").textContent = error.message; });

let cursor = 0, epoch = 0, running = false;
function reset() {
  epoch++; cursor = 0;
  $("results").replaceChildren();
  $("run-title").textContent = "No steps run";
  $("progress").textContent = "Case reset to initial state.";
}

function showStep(step) {
  const row = document.createElement("article");
  row.className = "result " + (step.passed ? "pass" : "fail");
  const head = document.createElement("div"); head.className = "result-head";
  const title = document.createElement("b");
  title.textContent = "Step " + step.index + " / " + step.request.method + " " + step.request.path;
  const pill = document.createElement("span"); pill.className = "pill" + (step.passed ? " ok" : "");
  pill.textContent = step.passed ? "PASS" : "ASSERTION FAILED";
  head.append(title, pill);
  const grid = document.createElement("div"); grid.className = "evidence";
  for (const [name, text] of [["Expected", step.expected_text], ["Actual", step.actual_text]]) {
    const box = document.createElement("div"), label = document.createElement("h3"), pre = document.createElement("pre");
    label.textContent = name; pre.textContent = text;
    box.append(label, pre); grid.append(box);
  }
  const state = document.createElement("div"); state.className = "state";
  state.textContent = "State " + step.actual.state_before + " → " + step.actual.state + " / Rule " + (step.actual.rule || "unmatched");
  row.append(head, grid, state);
  if (!step.passed) {
    const failures = document.createElement("pre"); failures.textContent = step.failures_text;
    row.append(failures);
  }
  $("results").append(row);
}

async function run(all) {
  if (running) return;
  running = true;
  try {
    if (all) reset();
    const stamp = epoch;
    const result = await api("run", {
      version: $("version").value, case_source: $("case").value,
      limit: all ? null : cursor + 1 , environment_source: $("environment").value
    });
    if (stamp !== epoch) return;
    const end = result.steps.length;
    for (let index = cursor; index < end; index++) showStep(result.steps[index]);
    cursor = end;
    $("coverage").textContent = result.coverage_text;
    $("run-title").textContent = result.passed ? "All assertions passed" : "Review the difference";
    $("progress").textContent = cursor + " / " + result.total_steps + " steps inspected";
  } finally { running = false; }
}
action("next", () => run(false));
action("run-all", () => run(true));
action("reset", async () => reset());
$("case").addEventListener("input", reset);
$("version").addEventListener("change", reset);
$("case").value = pretty({name: "Synthetic order contract", steps: [{
  request: {method: "POST", path: "/orders"},
  expect: {status: 200, body: {id: "order-demo", total: 40}}
}]});

$("environment").addEventListener("input", reset);

action("compare", async () => {
  $("comparison-result").textContent = (await api("compare", {before: $("before").value, after: $("after").value})).display_text;
});

action("export-report", async () => {
  const result = await api("report", {version: $("version").value, case_source: $("case").value, environment_source: $("environment").value});
  const url = URL.createObjectURL(new Blob([result.html], {type: "text/html"}));
  const link = document.createElement("a"); link.href = url; link.download = "fixtureharbor-report.html"; link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

action("use-pair", async () => { $("trace-versions").value = $("before").value + "\n" + $("after").value; });
action("trace", async () => {
  $("trace-result").textContent = (await api("trace", {
    versions: $("trace-versions").value.split(/\s+/).filter(Boolean),
    case_source: $("case").value, environment_source: $("environment").value
  })).display_text;
});
