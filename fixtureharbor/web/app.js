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
  if (selected) { $("version").value = selected;  }
  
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
