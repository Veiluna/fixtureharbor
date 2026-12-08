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

const obsoleteRun = Symbol("obsolete run");

function action(id, fn) {
  $(id).addEventListener("click", async () => {
    if ($(id).disabled) return;
    $(id).disabled = true;
    try {
      if (await fn() === obsoleteRun) return;
      if ($("notice").className === "error") {
        $("notice").textContent = "操作已完成。";
        $("notice").className = "success";
      }
    } catch (error) {
      $("notice").textContent = zhError(error.message);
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
  invalidateComparison();
  for (const id of ["before", "after"]) {
    $(id).replaceChildren(...[...$("version").options].map(option => option.cloneNode(true)));
  }
}

action("import", async () => {
  const result = await api("import", {source: $("scenario").value});
  await refresh(result.version);
  $("notice").textContent = "已通过校验并保存 / " + result.version.slice(0, 12);
  $("notice").className = "success";
});
action("load", async () => {
  $("scenario").value = (await api("scenario", {version: $("version").value})).source;
  $("notice").textContent = "已载入所选不可变版本。";
});
refresh().then(() => { if ($("version").value) $("load").click(); })
  .catch(error => { $("notice").textContent = zhError(error.message); });

let cursor = 0, epoch = 0, running = false;
function reset() {
  epoch++; cursor = 0;
  $("results").replaceChildren();
  $("run-title").textContent = "尚未执行步骤";
  $("progress").textContent = "用例已重置到初始状态。";
}

function showStep(step) {
  const row = document.createElement("article");
  row.className = "result " + (step.passed ? "pass" : "fail");
  const head = document.createElement("div"); head.className = "result-head";
  const title = document.createElement("b");
  title.textContent = "步骤 " + step.index + " / " + step.request.method + " " + step.request.path;
  const pill = document.createElement("span"); pill.className = "pill" + (step.passed ? " ok" : "");
  pill.textContent = step.passed ? "通过" : "断言失败";
  head.append(title, pill);
  const grid = document.createElement("div"); grid.className = "evidence";
  for (const [name, text] of [["预期", step.expected_text], ["实际", step.actual_text]]) {
    const box = document.createElement("div"), label = document.createElement("h3"), pre = document.createElement("pre");
    label.textContent = name; pre.textContent = text;
    box.append(label, pre); grid.append(box);
  }
  const state = document.createElement("div"); state.className = "state";
  state.textContent = "状态 " + step.actual.state_before + " → " + step.actual.state + " / 规则 " + (step.actual.rule || "未匹配");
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
    const request = {
      version: $("version").value, case_source: $("case").value,
      limit: all ? null : cursor + 1 , environment_source: $("environment").value
    };
    let result;
    try {
      result = await api("run", request);
    } catch (error) {
      if (stamp !== epoch) return obsoleteRun;
      throw error;
    }
    if (stamp !== epoch) return obsoleteRun;
    ux.report = {...result, version: request.version, case_source: request.case_source,
        environment_source: request.environment_source};
    const end = result.steps.length;
    for (let index = cursor; index < end; index++) showStep(result.steps[index]);
    cursor = end;
    $("coverage").textContent = result.coverage_text;
    $("run-title").textContent = result.passed ? (end === result.total_steps ? "全部断言通过" : "已检查步骤的断言通过") : "请检查断言差异";
    $("progress").textContent = cursor + " / " + result.total_steps + " 个步骤已检查";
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

$("environment").addEventListener("input", () => {
    reset();
    $("coverage").textContent = "";
    uxRender();
});

let comparisonGeneration = 0;
function invalidateComparison() {
    comparisonGeneration++;
    $("comparison-result").textContent = "版本选择已更改，请重新比较。";
}
async function compareCurrent() {
    const generation = ++comparisonGeneration;
    const before = $("before").value, after = $("after").value;
    const stillCurrent = () => generation === comparisonGeneration &&
        $("before").value === before && $("after").value === after;
    const title = "前版本 " + before + " → 后版本 " + after + "\n";
    $("comparison-result").textContent = title + "正在重新计算…";
    try {
        const result = await api("compare", {before, after});
        if (stillCurrent()) $("comparison-result").textContent = title + result.display_text;
    } catch (error) {
        if (stillCurrent()) $("comparison-result").textContent = title + "比较失败：" + zhError(error.message);
    }
}
for (const selector of ["before","after"]) {
    $(selector).addEventListener("change", invalidateComparison);
}
action("compare", compareCurrent);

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

// v3.10.0 · Actionable rehearsal onboarding

const ux={report:null,filters:[],decorate:[],after:[],chosen:new Map()};
function el(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function uxButton(id,text,fn,box){const b=el("button",text);b.type="button";b.id=id;b.addEventListener("click",()=>Promise.resolve().then(fn).catch(e=>{$("notice").textContent=zhError(e.message);$("notice").className="error";}));box.append(b);return b;}
function uxDownload(name,text,type="application/json"){const url=URL.createObjectURL(new Blob([text],{type}));const a=el("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
const start=el("nav");start.id="getting-started";document.querySelector("header").after(start);for(const [id,text,target] of [["go-scenario","1 · 选择场景","scenario"],["go-case","2 · 载入用例","case"],["go-run","3 · 明确执行","run-all"],["go-results","4 · 检查实际结果","results"]])uxButton(id,text,()=>{$(target).scrollIntoView();$(target).focus();},start);
const uxTools=el("div");uxTools.id="result-tools";uxTools.className="actions";$("results").before(uxTools);const count=el("p");count.id="result-count";uxTools.after(count);
const originalReset=reset;reset=function(){originalReset();ux.report=null;$("result-count").textContent="尚无观测结果。请明确运行所选用例。";};
const originalRun = run;
run = async function(all) {
    const outcome = await originalRun(all);
    if (outcome === obsoleteRun) return obsoleteRun;
    uxRender();
};
const originalShowStep=showStep;
function uxRows(){return ux.report?ux.filters.reduce((rows,fn)=>fn(rows),ux.report.steps.slice()):[];}
function uxRender(){const rows=uxRows();$("results").replaceChildren();for(const s of rows){originalShowStep(s);const row=$("results").lastElementChild;row.id="result-step-"+s.index;row.tabIndex=-1;for(const fn of ux.decorate)fn(s,row);}$("result-count").textContent=ux.report?rows.length+" 项匹配 / "+ux.report.steps.length+" 个已观测步骤 / 实际版本 "+ux.report.version:"尚无观测结果。请明确运行所选用例。";for(const fn of ux.after)fn(rows);}

// v3.11.0 · Local scenario preview and explicit immutable import

let pendingScenario=null, scenarioRead=0;
const scenarioFile=el("input");scenarioFile.type="file";scenarioFile.accept=".json,application/json";scenarioFile.id="scenario-file";scenarioFile.setAttribute("aria-label","本地合成场景文件");$("scenario").before(scenarioFile);const scenarioPreview=el("pre");scenarioPreview.id="scenario-file-preview";scenarioFile.after(scenarioPreview);
scenarioFile.addEventListener("change",async()=>{const generation=++scenarioRead;pendingScenario=null;scenarioPreview.textContent="尚无已完成的场景预览。";const f=scenarioFile.files[0];if(!f)return;try{if(f.size>900000)throw Error("场景文件超过预览大小限制。");const source=await f.text();if(generation!==scenarioRead||scenarioFile.files[0]!==f)return;const data=JSON.parse(source);if(!data||typeof data!=="object"||Array.isArray(data))throw Error("场景必须为 JSON 对象。");pendingScenario=source;scenarioPreview.textContent=f.name+" · 仅预览，尚未存储\n"+source;}catch(e){if(generation===scenarioRead)scenarioPreview.textContent=zhError(e.message);}});
uxButton("confirm-scenario-file","校验并导入预览场景",()=>{if(pendingScenario===null)throw Error("请先预览场景文件。");$("scenario").value=pendingScenario;pendingScenario=null;scenarioPreview.textContent="已请求校验并不可变导入。";$("import").click();},scenarioPreview.parentElement);
uxButton("cancel-scenario-file","取消场景文件预览",()=>{scenarioRead++;pendingScenario=null;scenarioFile.value="";scenarioPreview.textContent="已取消，所选不可变版本保持不变。";},scenarioPreview.parentElement);

// v3.12.0 · Local case preview and load

let pendingCase=null,caseRead=0;const caseFile=el("input");caseFile.id="case-file";caseFile.type="file";caseFile.accept=".json,application/json";caseFile.setAttribute("aria-label","本地合成用例文件");$("case").before(caseFile);const casePreview=el("pre");casePreview.id="case-file-preview";caseFile.after(casePreview);caseFile.addEventListener("change",async()=>{const generation=++caseRead;pendingCase=null;casePreview.textContent="尚无已完成的用例预览。";try{const f=caseFile.files[0];if(!f)return;if(f.size>900000)throw Error("用例文件超过预览大小限制。");const text=await f.text();if(generation!==caseRead||caseFile.files[0]!==f)return;const data=JSON.parse(text);if(!data||!Array.isArray(data.steps))throw Error("请选择包含 steps 数组的单个用例对象。");pendingCase=text;casePreview.textContent=f.name+" · "+data.steps.length+" 个计划步骤，尚未执行\n"+text;}catch(e){if(generation===caseRead)casePreview.textContent=zhError(e.message);}});uxButton("load-case-file","载入预览用例",()=>{if(pendingCase===null)throw Error("请先预览用例文件。");$("case").value=pendingCase;pendingCase=null;reset();$("case").dispatchEvent(new Event("input"));casePreview.textContent="用例已载入，将使用所选不可变场景版本执行。";},casePreview.parentElement);uxButton("cancel-case-file","取消用例文件预览",()=>{caseRead++;pendingCase=null;caseFile.value="";casePreview.textContent="已取消。";},casePreview.parentElement);

// v3.13.0 · Downloadable synthetic scenario/case pair

const SYNTHETIC_SCENARIO={"name": "Synthetic order checkout", "rules": [{"id": "place-order", "when": {"method": "POST", "path": "/orders"}, "response": {"status": 201, "body": {"id": "order-demo", "total": 42, "currency": "SYN"}}, "state": "cart", "next": "placed"}, {"id": "pay-order", "state": "placed", "next": "paid", "when": {"method": "POST", "path": "/orders/order-demo/pay"}, "response": {"status": 200, "body": {"id": "order-demo", "status": "paid"}}}], "states": ["cart", "placed", "paid"], "initial": "cart"};
const SYNTHETIC_CASE={"name": "Synthetic order lifecycle", "steps": [{"request": {"method": "POST", "path": "/orders"}, "expect": {"status": 201, "body": {"id": "order-demo", "total": 42, "currency": "SYN"}}}, {"request": {"method": "POST", "path": "/orders/order-demo/pay"}, "expect": {"status": 200, "state": "paid"}}]};

uxButton("download-scenario","下载合成场景",()=>uxDownload("synthetic-scenario.json",pretty(SYNTHETIC_SCENARIO)),start);uxButton("download-case","下载配对合成用例",()=>uxDownload("synthetic-case.json",pretty(SYNTHETIC_CASE)),start);

// v3.14.0 · Live planned-step preview

const planBox=el("section");planBox.id="case-plan";$("case").after(planBox);function renderPlan(){planBox.replaceChildren(el("h3","计划步骤 · 仅预览"));try{const data=JSON.parse($("case").value);if(!Array.isArray(data.steps))throw Error("用例的 steps 字段必须为数组。");data.steps.forEach((s,i)=>planBox.append(el("p","步骤 "+(i+1)+" / "+(s.request?.method??"方法未知")+" "+(s.request?.path??"路径未知"))));}catch(e){planBox.append(el("p","计划暂不可用："+(e instanceof SyntaxError?"JSON 语法错误，请检查引号、逗号和括号。":zhError(e.message))));}}$("case").addEventListener("input",renderPlan);renderPlan();

// v3.15.0 · Read-only planned assertion inspection

// The case has already passed JSON.parse. Walk direct members without converting numeric lexemes.
function rawMember(source, key) {
    if (source === undefined) return undefined;
    const tokens = [...source.matchAll(/"(?:\\[\s\S]|[^"\\])*"|[{}\[\],:]|[^\s{}\[\],:]+/g)];
    const object = tokens[0]?.[0] === "{";
    let found, index = 1, slot = 0;
    while (index < tokens.length - 1) {
        const name = object ? JSON.parse(tokens[index][0]) : slot++;
        if (object) index += 2;
        const start = tokens[index].index;
        let depth = 0;
        do {
            const token = tokens[index++][0];
            if (token === "{" || token === "[") depth++;
            if (token === "}" || token === "]") depth--;
        } while (depth > 0);
        const last = tokens[index - 1];
        if (name === key) found = source.slice(start, last.index + last[0].length);
        index++; // Comma or the closing delimiter.
    }
    return found;
}
const plannedStep=el("select");plannedStep.id="planned-step";plannedStep.setAttribute("aria-label","计划步骤");const expectedPreview=el("pre");expectedPreview.id="expected-preview";planBox.before(plannedStep);plannedStep.after(expectedPreview);function previewExpected(){try{const source=$("case").value;JSON.parse(source);const step=rawMember(rawMember(source,"steps"),Number(plannedStep.value));expectedPreview.textContent=rawMember(step,"expect")??"{}";}catch(e){expectedPreview.textContent="尚无有效的预期断言。";}}function updatePlannedSteps(){const old=plannedStep.value;plannedStep.replaceChildren();try{JSON.parse($("case").value).steps.forEach((s,i)=>{const o=el("option","步骤 "+(i+1));o.value=String(i);plannedStep.append(o);});if([...plannedStep.options].some(o=>o.value===old))plannedStep.value=old;}catch{}previewExpected();}plannedStep.addEventListener("change",previewExpected);$("case").addEventListener("input",updatePlannedSteps);updatePlannedSteps();

// v3.16.0 · Failed-step filter

let failedOnly=false;const failedButton=uxButton("failed-only","只看失败：关闭",()=>{failedOnly=!failedOnly;failedButton.textContent="只看失败："+(failedOnly?"开启":"关闭");uxRender();},uxTools);ux.filters.push(rows=>failedOnly?rows.filter(s=>s.passed===false):rows);

// v3.17.0 · First-failure navigation

uxButton("first-failure","定位首个失败步骤",()=>{if(!ux.report)throw Error("请先运行用例。");const first=ux.report.steps.find(s=>s.passed===false);if(!first){$("notice").textContent="全部已观察断言均通过，没有失败步骤可定位。";return;}failedOnly=false;failedButton.textContent="只看失败：关闭";for(const id of ["transition-filter","rule-filter"]){if($(id))$(id).value="";}if(typeof unmatchedOnly!=="undefined"){unmatchedOnly=false;unmatchedButton.textContent="只看明确未匹配：关闭";}uxRender();const row=$("result-step-"+first.index);if(row){row.scrollIntoView();row.focus();}else $("notice").textContent="首个失败步骤在当前筛选之外，请清除结果筛选。";},uxTools);

// v3.18.0 · Collapsible expected/actual evidence

ux.decorate.push((step,row)=>{const evidence=row.querySelector(".evidence"),details=el("details"),summary=el("summary","预期 / 实际证据");details.open=true;details.append(summary,evidence);row.querySelector(".result-head").after(details);});

// v3.19.0 · Observed state transition filter

const transitionFilter=el("select");transitionFilter.id="transition-filter";transitionFilter.setAttribute("aria-label","已观察的状态转换");uxTools.append(transitionFilter);const transitionKey=s=>JSON.stringify([s.actual?.state_before??null,s.actual?.state??null]);ux.filters.push(rows=>transitionFilter.value?rows.filter(s=>transitionKey(s)===transitionFilter.value):rows);transitionFilter.addEventListener("change",uxRender);ux.after.push(()=>{const old=transitionFilter.value,values=[...new Set((ux.report?.steps||[]).map(transitionKey))];transitionFilter.replaceChildren(el("option","全部已观察转换"));transitionFilter.firstChild.value="";for(const key of values){const [a,b]=JSON.parse(key),o=el("option",(a??"unknown")+" → "+(b??"unknown"));o.value=key;transitionFilter.append(o);}if(values.includes(old))transitionFilter.value=old;});

// v3.20.0 · Matching-rule result filter

const ruleFilter=el("select");ruleFilter.id="rule-filter";ruleFilter.setAttribute("aria-label","已观察的匹配规则");uxTools.append(ruleFilter);ux.filters.push(rows=>ruleFilter.value?rows.filter(s=>s.actual?.rule===ruleFilter.value):rows);ruleFilter.addEventListener("change",uxRender);ux.after.push(()=>{const old=ruleFilter.value,values=[...new Set((ux.report?.steps||[]).map(s=>s.actual?.rule).filter(v=>typeof v==="string"))].sort();ruleFilter.replaceChildren(el("option","全部匹配规则"));ruleFilter.firstChild.value="";for(const value of values){const o=el("option",value);o.value=value;ruleFilter.append(o);}if(values.includes(old))ruleFilter.value=old;});

// v3.21.0 · Explicit unmatched request filter

let unmatchedOnly=false;const unmatchedButton=uxButton("未匹配-only","只看明确未匹配：关闭",()=>{unmatchedOnly=!unmatchedOnly;unmatchedButton.textContent="只看明确未匹配："+(unmatchedOnly?"开启":"关闭");uxRender();},uxTools);ux.filters.push(rows=>unmatchedOnly?rows.filter(s=>s.actual?.matched===false):rows);ux.decorate.push((s,row)=>row.append(el("p","匹配观测："+(s.actual?.matched===false?"明确未匹配":s.actual?.matched===true?"已匹配":"未知 / 缺少观测"))));

// v3.22.0 · Validated explicit synthetic environment editing

$("environment").readOnly=true;const environmentEditor=el("textarea");environmentEditor.id="environment-editor";environmentEditor.setAttribute("aria-label","拟应用的显式合成环境 JSON");environmentEditor.value=$("environment").value;$("environment").after(environmentEditor);const envPreview=el("p");envPreview.id="environment-preview";environmentEditor.after(envPreview);let environmentGeneration=0;environmentEditor.addEventListener("input",()=>{environmentGeneration++;envPreview.textContent="草稿已修改，尚未应用。";});
uxButton("apply-environment","校验并应用合成环境",async()=>{const generation=++environmentGeneration,source=environmentEditor.value;let result;try{result=await api("environment-preview",{environment_source:source});}catch(error){if(generation===environmentGeneration)throw error;return;}if(generation!==environmentGeneration||environmentEditor.value!==source)return;$("environment").value=source;$("environment").dispatchEvent(new Event("input"));envPreview.textContent="已应用显式合成键名："+(result.keys.join(", ")||"无");},environmentEditor.parentElement);

// v3.23.0 · Minimal executed-step locator export

function stepIdentity(s){return {version:ux.report.version,case:ux.report.name,step_index:s.index,passed:s.passed,matched:s.actual?.matched??null,rule:s.actual?.rule??null,state_before:s.actual?.state_before??null,state_after:s.actual?.state??null};}ux.decorate.push((s,row)=>uxButton("export-step-"+s.index,"导出步骤定位单",()=>uxDownload("fixture-step-"+s.index+".json",pretty(stepIdentity(s))),row));

// v3.24.0 · Session failure investigation list

const investigationBox=el("section");investigationBox.id="investigation-list";$("results").after(investigationBox);function showInvestigation(){investigationBox.replaceChildren(el("h3","会话失败调查清单 · "+ux.chosen.size));for(const [key,item] of ux.chosen){const p=el("p",item.version+" / "+item.case+" / 步骤 "+item.step_index);uxButton("remove-investigation-"+item.step_index,"移除",()=>{ux.chosen.delete(key);showInvestigation();},p);investigationBox.append(p);}}ux.decorate.push((s,row)=>{if(s.passed===false)uxButton("choose-step-"+s.index,"将失败项加入调查",()=>{const item=stepIdentity(s);ux.chosen.set(JSON.stringify([item.version,item.case,item.step_index,ux.report.case_source,ux.report.environment_source]),item);showInvestigation();},row);});uxButton("clear-investigation","清空调查清单",()=>{ux.chosen.clear();showInvestigation();},uxTools);showInvestigation();

// v3.25.0 · Body-free Markdown investigation export

function markdownText(value){return String(value).replace(/[\\`*_{}\[\]<>#|!]/g,c=>"\\"+c).replace(/\r?\n/g," ");}uxButton("export-investigation","导出调查 Markdown",()=>uxDownload("fixture-investigation.md","# 合成演练调查清单\n\n已省略请求与响应正文。\n\n"+[...ux.chosen.values()].map(s=>"- 版本 "+markdownText(s.version)+" / 用例 "+markdownText(s.case)+" / 步骤 "+s.step_index+" / 通过="+s.passed+" / 规则="+markdownText(s.rule??"未知")).join("\n"),"text/markdown"),uxTools);

// v3.26.0 · Immutable version search and full hash inspection

const versionSearch=el("input");versionSearch.id="version-search";versionSearch.placeholder="搜索不可变版本";versionSearch.setAttribute("aria-label","搜索不可变版本");$("version").before(versionSearch);const versionResults=el("div");versionResults.id="version-search-results";versionSearch.after(versionResults);let versionSearchEpoch=0;async function searchVersions(){const generation=++versionSearchEpoch,versions=await api("versions");if(generation!==versionSearchEpoch)return;const q=versionSearch.value.toLowerCase(),found=versions.filter(v=>(v.name+" "+v.version).toLowerCase().includes(q));versionResults.replaceChildren(el("p",found.length+" 个不可变版本匹配"));for(const v of found){const row=el("div");row.append(el("p",v.name+" / 完整 SHA256："+v.version));uxButton("inspect-version-"+v.version.slice(0,12),"检查规范化场景摘要",async()=>{const data=await api("scenario",{version:v.version});const parsed=JSON.parse(data.source),pre=el("pre",pretty({version:v.version,name:parsed.name,rules:parsed.rules.map(r=>({id:r.id,method:r.when?.method,path:r.when?.path,state:r.state??null,next:r.next??null}))}));row.append(pre);},row);versionResults.append(row);}}versionSearch.addEventListener("input",searchVersions);searchVersions().catch(e=>$("notice").textContent=zhError(e.message));

// v3.27.0 · Directional comparison swap and recompute

uxButton("swap-versions","交换前后版本并重新比较",()=>{
    const before=$("before").value;
    $("before").value=$("after").value;
    $("after").value=before;
    return compareCurrent();
},$("compare").parentElement);

// v3.28.0 · Explicit current/pair regression staging

uxButton("regression-current","构建当前版本回归入口",()=>{$("trace-versions").value=$("version").value;$("trace-versions").focus();$("notice").textContent="已填入当前不可变版本。请核对有序哈希，再明确点击定位首个偏差。";},$("trace").parentElement);uxButton("regression-pair","构建比较对回归入口",()=>{$("trace-versions").value=$("before").value+"\n"+$("after").value;$("trace-versions").focus();$("notice").textContent="已按前后顺序填入比较对。请核对有序哈希，再明确点击定位首个偏差。";},$("trace").parentElement);

// v3.29.0 · Printable synthetic rehearsal handoff

uxButton("prepare-handoff","准备可打印演练交接页",()=>{if(!ux.report)throw Error("请先运行用例，再准备该次实际证据。");const rows=uxRows(),report=el("section");report.id="print-summary";report.append(el("h2","合成演练交接页"),el("pre",pretty({synthetic:true,version:ux.report.version,case:ux.report.name,observed_steps:ux.report.steps.length,total_steps:ux.report.total_steps,matching_steps:rows.length,passed:ux.report.steps.filter(s=>s.passed===true).length,failed:ux.report.steps.filter(s=>s.passed===false).length,scope:{failed_only:failedOnly,transition:transitionFilter.value,rule:ruleFilter.value,explicitly_unmatched:unmatchedOnly},steps:rows.map(stepIdentity),limits:"仅记录本地原调度器的实际断言结果，未调用上游服务；已省略请求与响应正文。"})));uxButton("print-now","打印交接页",()=>window.print(),report);$("print-summary")?.remove();uxTools.after(report);},uxTools);

// 中文界面仅翻译产品文案，用户输入及机器字段保持原样。
function zhError(message){if(/[\u3400-\u9fff]/.test(message))return message;if(/environment must map/.test(message))return "环境必须使用合法的显式合成变量名并映射 JSON 值。";if(/JSON|Unexpected token|Unexpected end|Expecting|property name|position|line [0-9]/i.test(message))return "JSON 格式错误，请检查引号、逗号、括号与字段类型。";console.info("后端校验诊断",message);return "输入未通过校验，请检查文件结构、必填字段、数值范围和所选版本。";}
const untranslatedApi=api;api=async function(...args){try{return await untranslatedApi(...args);}catch(error){throw Error(zhError(error.message));}};

const draftActions = [];
const rehearsalDraft = {current: null, original: null, index: 0, origins: [], busy: false, revision: 0};
const draftPanel = el("section");
draftPanel.id = "draft-panel";
draftPanel.hidden = true;
draftPanel.append(el("h3", "合成用例草稿"));
draftPanel.append(el("p", "草稿独立于载入用例。只有明确运行时才执行步骤。"));
const draftControls = el("div");
draftControls.className = "draft-controls";
const draftEditors = el("div");
draftEditors.className = "draft-editors";
const draftNotice = el("p", "尚未打开草稿。");
draftNotice.id = "draft-message";
draftNotice.setAttribute("aria-live", "polite");
const draftPlan = el("section");
draftPlan.id = "draft-plan";
const draftCurrent = el("pre");
draftCurrent.id = "draft-current";
const draftStep = el("select");
draftStep.id = "draft-step";
const draftLabel = el("label", "查看草稿步骤");
draftLabel.append(draftStep);
draftPanel.append(draftNotice, draftLabel, draftPlan, draftCurrent, draftControls, draftEditors);
planBox.after(draftPanel);
const draftNavigation = el("div");
draftPanel.before(draftNavigation);
const openDraft = uxButton("draft-open", "以当前用例打开独立草稿", () => draftWork(async () => {
    const opened = await draftRequest("open", {}, $("case").value);
    rehearsalDraft.original = opened.source;
    resetDraftInputs();
    draftUpdate(opened, 0, JSON.parse(opened.source).steps.map((_, origin) => ({origin, copy: false})));
    draftPanel.hidden = false;
    draftNotice.textContent = "已打开独立草稿。";
}), draftNavigation);

function draftDoc() {
    return JSON.parse(rehearsalDraft.current.source);
}

async function draftRequest(operation, extra = {}, case_source = rehearsalDraft.current?.source) {
    const environmentSource = $("environment").value;
    const response = await api("draft", {operation, case_source, environment_source: environmentSource, ...extra});
    return {...response, environmentSource};
}

function draftUpdate(current, index, origins = rehearsalDraft.origins) {
    rehearsalDraft.current = current;
    rehearsalDraft.origins = origins;
    rehearsalDraft.index = index;
    rehearsalDraft.revision++;
}

async function draftWork(work) {
    if (rehearsalDraft.busy) return;
    rehearsalDraft.busy = true;
    draftPanel.setAttribute("aria-busy", "true");
    openDraft.disabled = true;
    draftStep.disabled = true;
    try {
        await work();
        draftRender();
    } catch (error) {
        draftNotice.textContent = "操作未通过校验，草稿保持上次内容。";
        draftPanel.hidden = false;
    } finally {
        rehearsalDraft.busy = false;
        openDraft.disabled = false;
        draftStep.disabled = !draftStep.options.length;
        draftPanel.removeAttribute("aria-busy");
        refreshDraftEligibility().catch(error => {
            draftNotice.textContent = zhError(error.message);
        });
    }
}

function draftButton(id, text, run, box = draftControls, disabled = false) {
    const button = uxButton("draft-" + id, text, () => draftWork(run), box);
    button.disabled = disabled;
    return button;
}

function draftRender() {
    if (!rehearsalDraft.current) return;
    const data = draftDoc();
    draftStep.replaceChildren();
    draftPlan.replaceChildren(el("h4", data.name + " · 执行次序"),
        el("p", draftEligibilityText()));
    data.steps.forEach((step, index) => {
        const option = el("option", "步骤 " + (index + 1));
        option.value = String(index);
        draftStep.append(option);
        draftPlan.append(el("p", (index + 1) + " / " + (step.request.method ?? "方法未填") +
            " " + (step.request.path ?? "路径未填")));
    });
    const index = rehearsalDraft.index;
    draftStep.value = String(index);
    const source = rawMember(rawMember(rehearsalDraft.current.source, "steps"), index);
    draftCurrent.textContent = source ?? "草稿没有所选步骤。";
    draftControls.replaceChildren();
    draftEditors.replaceChildren();
    for (const add of draftActions) add(data, index, source);
    syncDraftInputStatus();
}

draftStep.addEventListener("change", () => {
    if (rehearsalDraft.busy) return;
    rehearsalDraft.index = Number(draftStep.value);
    draftRender();
});

draftActions.push((data, index) => {
    draftButton("copy", "复制选中步骤", async () => {
        const updated = await draftRequest("copy", {index});
        const origins = rehearsalDraft.origins.slice();
        origins.splice(index + 1, 0, {...origins[index], copy: true});
        draftUpdate(updated, index + 1, origins);
        draftNotice.textContent = "已复制步骤 " + (index + 1) + "，副本位于第 " + (index + 2) + " 步。";
    }, draftControls, !data.steps.length);
});

let pendingDraftDelete = null;
let lastDraftDelete = null;
draftActions.push((data, index) => {
    const target = rehearsalDraft.origins[index];
    const revision = rehearsalDraft.revision;
    function selectionStillMatches(pending) {
        return pending?.revision === rehearsalDraft.revision &&
            pending.target === rehearsalDraft.origins[rehearsalDraft.index];
    }
    if (pendingDraftDelete && !selectionStillMatches(pendingDraftDelete)) {
        if (pendingDraftDelete.revision === revision) draftNotice.textContent = "已取消对原步骤的删除确认。";
        pendingDraftDelete = null;
    }
    draftButton("delete", "删除选中步骤", () => {
        pendingDraftDelete = {revision, target, index};
        draftNotice.textContent = "确认删除草稿第 " + (index + 1) + " 步。";
    }, draftControls, !data.steps.length);
    if (pendingDraftDelete) {
        draftButton("cancel-delete", "取消删除", () => {
            pendingDraftDelete = null;
            draftNotice.textContent = "已取消删除。";
        });
        draftButton("confirm-delete", "确认删除", async () => {
            const pending = pendingDraftDelete;
            if (!selectionStillMatches(pending)) return;
            const updated = await draftRequest("delete", {index: pending.index});
            const origins = rehearsalDraft.origins.slice();
            origins.splice(pending.index, 1);
            lastDraftDelete = {prior: rehearsalDraft.current, origins: rehearsalDraft.origins,
                index: pending.index, afterRevision: rehearsalDraft.revision + 1};
            pendingDraftDelete = null;
            draftUpdate(updated, Math.min(pending.index, origins.length - 1), origins);
            draftNotice.textContent = "已删除步骤。可立即恢复。";
        });
    }
    if (lastDraftDelete?.afterRevision === rehearsalDraft.revision) {
        draftButton("undo", "恢复刚删除的步骤", () => {
            draftUpdate(lastDraftDelete.prior, lastDraftDelete.index, lastDraftDelete.origins);
            lastDraftDelete = null;
            draftNotice.textContent = "已恢复刚删除的步骤。";
        });
    }
});

draftActions.push((data, index) => {
    for (const [id, caption, value] of [["up", "上移一步", -1], ["down", "下移一步", 1]]) {
        const target = index + value;
        draftButton(id, caption, async () => {
            const updated = await draftRequest("move", {index, value});
            const origins = rehearsalDraft.origins.slice();
            origins.splice(target, 0, origins.splice(index, 1)[0]);
            draftUpdate(updated, target, origins);
            draftNotice.textContent = "已移至草稿第 " + (target + 1) + " 步。";
        }, draftControls, !data.steps.length || target < 0 || target >= data.steps.length);
    }
});

const draftFields = [
    {id: "method", label: "请求方法", parent: "request", key: "method", literal: true},
];
let pendingDraftInputs = new WeakMap();
let draftNameIdentity = {};
const draftInputStatus = el("p");
draftInputStatus.id = "draft-input-status";
draftInputStatus.setAttribute("aria-live", "polite");
draftPlan.before(draftInputStatus);

function resetDraftInputs() {
    pendingDraftInputs = new WeakMap();
    draftNameIdentity = {};
}

function pendingDraftCount() {
    let count = 0;
    for (const identity of [...rehearsalDraft.origins, draftNameIdentity]) {
        for (const input of pendingDraftInputs.get(identity)?.values() ?? []) {
            if (input.text !== null && input.text !== input.baseline) count++;
        }
    }
    return count;
}

function syncDraftInputStatus() {
    const pending = pendingDraftCount();
    draftInputStatus.textContent = pending ? pending + " 项输入尚未保存。运行或下载前请保存或丢弃这些输入。" : "";
    for (const button of draftPanel.querySelectorAll("button[data-draft-ready]")) {
        button.disabled = pending > 0 || button.dataset.draftReady !== "true";
    }
}

function draftOutputButton(id, text, run, unavailable = false) {
    const button = draftButton(id, text, () => {
        if (!pendingDraftCount()) return run();
    });
    button.dataset.draftReady = String(!unavailable);
    return button;
}

function trackDraftInput(origin, field, editor, baseline) {
    let fields = pendingDraftInputs.get(origin);
    if (!fields) pendingDraftInputs.set(origin, fields = new Map());
    let input = fields.get(field);
    if (!input) {
        input = {text: null, baseline, generation: 0};
        fields.set(field, input);
    }
    input.baseline = baseline;
    editor.value = input.text ?? baseline;
    editor.addEventListener("input", () => {
        input.generation++;
        input.text = editor.value;
        syncDraftInputStatus();
    });
    return {
        async save(request) {
            const generation = input.generation;
            const response = await request;
            if (generation === input.generation) input.text = null;
            return response;
        },
        discard() { input.text = null; }
    };
}

draftActions.push((_data, index, source) => {
    if (!source) return;
    const origin = rehearsalDraft.origins[index];
    for (const field of draftFields) {
        const label = el("label", field.label);
        const fieldBox = el("div");
        const editor = el(field.literal ? "input" : "textarea");
        editor.id = "draft-value-" + field.id;
        const initial = rawMember(rawMember(source, field.parent), field.key);
        const baseline = initial === undefined ? "" : field.literal ? String(JSON.parse(initial)) : initial;
        const pending = trackDraftInput(origin, field.id, editor, baseline);
        label.append(editor);
        fieldBox.append(label);
        draftEditors.append(fieldBox);
        async function save(remove) {
            const value = {field: field.id, text: editor.value, remove};
            draftUpdate(await pending.save(draftRequest("field", {index, value})), index);
            draftNotice.textContent = "已保存。";
        }
        draftButton("set-" + field.id, "保存" + field.label, () => save(false), fieldBox);
        if (field.clear) draftButton("clear-" + field.id, "移除" + field.label, () => save(true), fieldBox);
        draftButton("discard-" + field.id, "丢弃" + field.label + "待保存输入", () => pending.discard(), fieldBox);
    }
});

draftFields.push({id: "path", label: "请求路径", parent: "request", key: "path", literal: true});

draftFields.push({id: "status", label: "预期状态码", parent: "expect", key: "status"});
const draftReport = el("section");
draftReport.id = "draft-report";
draftPanel.append(draftReport);
let lastDraftRun = null;

function draftContext() {
    return {version: $("version").value, environment_source: $("environment").value};
}

function draftEligibility() {
    const current = rehearsalDraft.current;
    return current?.environmentSource === $("environment").value ? current.status : "checking";
}

function draftEligibilityText() {
    const messages = {
        ready: "草稿步骤已通过当前合成环境下的结构校验。",
        incomplete: "草稿为空或存在未填写、未通过校验的步骤，暂不可运行。",
        environment: "当前合成环境缺值或变量无法展开，暂不可运行。",
        checking: "正在用当前合成环境校验草稿。"
    };
    return messages[draftEligibility()];
}

async function refreshDraftEligibility() {
    if (!rehearsalDraft.current || rehearsalDraft.busy || draftEligibility() !== "checking") return;
    const source = rehearsalDraft.current.source;
    const revision = rehearsalDraft.revision;
    const validated = await draftRequest("open", {}, source);
    if (rehearsalDraft.revision !== revision || validated.environmentSource !== $("environment").value) return;
    rehearsalDraft.current = validated;
    draftRender();
}

let showDraftStepState = null;
function draftReportText(target, heading, record) {
    const failed = record.steps.filter(step => !step.passed).length;
    target.append(el("h4", heading + "：" + (failed ? "断言失败 " + failed : "全部通过")),
        el("p", record.name + " / " + record.steps.length + " 个执行步骤"));
    for (const step of record.steps) {
        const row = el("p", "步骤 " + step.index + " / " + step.request.method + " " + step.request.path +
            " / " + (step.passed ? "通过" : "断言失败") + " / 状态码 " + step.actual.response.status +
            " / 规则 " + (step.actual.rule ?? "未匹配"));
        if (showDraftStepState) row.append(" / " + showDraftStepState(step));
        target.append(row);
        if (!step.passed) target.append(el("pre", step.failures_text));
    }
}

function draftRenderReport() {
    draftReport.replaceChildren();
    if (!lastDraftRun) {
        draftReport.append(el("p", "尚未运行草稿。"));
        return;
    }
    const context = draftContext();
    const stale = lastDraftRun.source !== rehearsalDraft.current?.source ||
        lastDraftRun.context.version !== context.version || lastDraftRun.context.environment_source !== context.environment_source;
    draftReport.append(el("p", "实际执行版本 " + lastDraftRun.context.version),
        el("p", stale ? "草稿已变更或场景环境已切换。以下为上一次实际运行。" : "以下为当前草稿的实际运行。"));
    draftReportText(draftReport, "草稿", lastDraftRun.report);
}

$("version").addEventListener("change", draftRenderReport);
$("environment").addEventListener("input", () => {
    draftRenderReport();
    if (!rehearsalDraft.busy) draftRender();
    refreshDraftEligibility().catch(error => {
        draftNotice.textContent = zhError(error.message);
    });
});
draftActions.push(() => {
    draftOutputButton("run", "明确运行当前草稿", async () => {
        const context = draftContext();
        const source = rehearsalDraft.current.source;
        const report = await api("run", {...context, case_source: source});
        lastDraftRun = {context, source, report};
        draftNotice.textContent = "草稿运行完成。";
    }, draftEligibility() !== "ready");
    draftRenderReport();
});

draftFields.push({id: "state", label: "预期状态", parent: "expect", key: "state", literal: true, clear: true});
showDraftStepState = step => {
    const asserted = Object.hasOwn(step.expected, "state");
    const failed = step.failures.some(failure => failure.field === "state");
    const outcome = asserted ? (failed ? "断言未命中" : "断言命中") : "未断言";
    return "已观察状态 " + (step.actual.state ?? "无状态") + "（" + outcome + "）";
};

draftFields.push({id: "matched", label: "预期匹配（true 或 false）", parent: "expect", key: "matched", clear: true});

draftFields.push({id: "rule", label: "预期规则 ID", parent: "expect", key: "rule", literal: true, clear: true});

draftFields.push({id: "expect-body", label: "预期正文 JSON", parent: "expect", key: "body", clear: true});

draftFields.push({id: "headers", label: "请求头映射 JSON", parent: "request", key: "headers", clear: true});

draftFields.push({id: "request-body", label: "请求正文 JSON", parent: "request", key: "body", clear: true});

draftActions.push((data, index) => {
    draftButton("insert", "在选中步骤后插入空白步骤", async () => {
        const position = data.steps.length ? index : -1;
        const updated = await draftRequest("insert", {index: position});
        const origins = rehearsalDraft.origins.slice();
        origins.splice(position + 1, 0, {origin: null, copy: false});
        draftUpdate(updated, position + 1, origins);
        draftNotice.textContent = "已插入空白步骤。请填写请求方法和路径。";
    });
});

draftActions.push(data => {
    const label = el("label", "草稿名称");
    const input = el("input");
    input.id = "draft-value-name";
    const pending = trackDraftInput(draftNameIdentity, "name", input, data.name);
    label.append(input);
    draftEditors.append(label);
    draftButton("set-name", "保存草稿名称", async () => {
        const value = input.value;
        draftUpdate(await pending.save(draftRequest("rename", {value})), rehearsalDraft.index);
        draftNotice.textContent = "已保存草稿名称。";
    }, draftEditors);
    draftButton("discard-name", "丢弃草稿名称待保存输入", () => pending.discard(), draftEditors);
});

draftActions.push(() => {
    draftOutputButton("export", "下载草稿用例 JSON", async () => {
        const result = await draftRequest("export");
        uxDownload("draft-case.json", result.download);
    }, draftEligibility() !== "ready");
});

let draftDiff = null;
const draftDiffBox = el("section");
draftDiffBox.id = "draft-diff-result";
draftPanel.append(draftDiffBox);
draftActions.push(data => {
    draftButton("diff", "对照载入原稿的步骤结构", async () => {
        const changed = await draftRequest("diff", {original_source: rehearsalDraft.original,
            value: rehearsalDraft.origins.map(item => item.origin)});
        draftDiff = {revision: rehearsalDraft.revision, changed: changed.changed};
    });
    draftDiffBox.replaceChildren();
    if (draftDiff?.revision !== rehearsalDraft.revision) return;
    const original = JSON.parse(rehearsalDraft.original);
    draftDiffBox.append(el("h4", "原稿 → 草稿的步骤结构"),
        el("p", original.name === data.name ? "名称一致。" : "名称： " + original.name + " → " + data.name));
    const present = new Set();
    for (const [position, item] of rehearsalDraft.origins.entries()) {
        if (item.origin !== null && !item.copy) present.add(item.origin);
        const source = item.origin === null ? "新增步骤" :
            (item.copy ? "复制自" : "") + "原第 " + (item.origin + 1) + " 步";
        const delta = draftDiff.changed[position] ? " · 字段有改动" : " · 字段一致";
        const row = el("div");
        row.append(el("p", source + " → 草稿第 " + (position + 1) + " 步" + delta));
        if (draftDiff.changed[position]) {
            const details = el("details");
            details.append(el("summary", "展开原稿与草稿结构"));
            if (item.origin !== null) {
                const before = rawMember(rawMember(rehearsalDraft.original, "steps"), item.origin);
                details.append(el("h5", "原稿"), el("pre", before));
            }
            const after = rawMember(rawMember(rehearsalDraft.current.source, "steps"), position);
            details.append(el("h5", "草稿"), el("pre", after));
            row.append(details);
        }
        draftDiffBox.append(row);
    }
    for (const [position] of original.steps.entries()) {
        if (!present.has(position)) draftDiffBox.append(el("p", "原第 " + (position + 1) + " 步 → 已删除"));
    }
});

let draftRestoreRevision = -1;
draftActions.push(() => {
    draftButton("restore", "恢复载入时原稿", () => {
        draftRestoreRevision = rehearsalDraft.revision;
        draftNotice.textContent = "确认后以载入时的原稿替换当前草稿。";
    });
    if (draftRestoreRevision !== rehearsalDraft.revision) return;
    draftButton("cancel-restore", "取消恢复", () => {
        draftRestoreRevision = -1;
        draftNotice.textContent = "已取消恢复。";
    });
    draftButton("confirm-restore", "确认恢复原稿", async () => {
        const restored = await draftRequest("restore", {original_source: rehearsalDraft.original});
        draftUpdate(restored, 0, JSON.parse(restored.source).steps.map((_, origin) => ({origin, copy: false})));
        resetDraftInputs();
        draftRestoreRevision = -1;
        draftNotice.textContent = "已恢复原稿的步骤与名称。";
    });
});

let prefixDraftIdentity = null;
let prefixEndIdentity = null;
draftActions.push(data => {
    if (prefixDraftIdentity !== draftNameIdentity) {
        prefixDraftIdentity = draftNameIdentity;
        prefixEndIdentity = null;
    }
    const label = el("label", "前缀用例截止步骤");
    const end = el("select");
    end.id = "draft-prefix-end";
    for (const [index] of data.steps.entries()) {
        const option = el("option", "第 " + (index + 1) + " 步");
        option.value = String(index + 1);
        end.append(option);
    }
    const position = rehearsalDraft.origins.indexOf(prefixEndIdentity);
    end.selectedIndex = position < 0 ? data.steps.length - 1 : position;
    if (prefixEndIdentity && position < 0) {
        prefixEndIdentity = rehearsalDraft.origins[end.selectedIndex] ?? null;
        draftNotice.textContent += data.steps.length ? " 截止步骤已删除，已选最后一步。" : " 截止步骤已删除，当前草稿为空。";
    }
    end.addEventListener("change", () => {
        prefixEndIdentity = rehearsalDraft.origins[end.selectedIndex] ?? null;
    });
    label.append(end);
    draftControls.append(label);
    draftOutputButton("prefix", "下载可重跑的前缀用例", async () => {
        const result = await draftRequest("prefix", {end: Number(end.value)});
        uxDownload("draft-prefix.json", result.download);
    }, !data.steps.length || draftEligibility() === "checking");
});

let lastDraftPair = null;
const draftPairResult = el("section");
draftPairResult.id = "draft-pair-result";
draftPanel.append(draftPairResult);

function renderDraftPair() {
    draftPairResult.replaceChildren();
    if (!lastDraftPair) return;
    const context = draftContext();
    const changed = lastDraftPair.original !== rehearsalDraft.original || lastDraftPair.source !== rehearsalDraft.current?.source ||
        lastDraftPair.context.version !== context.version || lastDraftPair.context.environment_source !== context.environment_source;
    draftPairResult.append(el("p", "两次隔离执行版本 " + lastDraftPair.context.version + (changed ? " / 上一次对照" : "")));
    draftReportText(draftPairResult, "原稿", lastDraftPair.before);
    draftReportText(draftPairResult, "草稿", lastDraftPair.after);
}

$("version").addEventListener("change", renderDraftPair);
$("environment").addEventListener("input", renderDraftPair);
draftActions.push(() => {
    draftOutputButton("compare", "隔离运行原稿与草稿", async () => {
        const context = draftContext();
        const {original, current: {source}} = rehearsalDraft;
        const [before, after] = await Promise.all([
            api("run", {...context, case_source: original}),
            api("run", {...context, case_source: source}),
        ]);
        lastDraftPair = {context, original, source, before, after};
        draftNotice.textContent = "原稿和草稿对照运行完成。";
    }, draftEligibility() !== "ready");
    renderDraftPair();
});

draftActions.push(() => {
    draftOutputButton("suite", "下载原稿与草稿用例组 JSON", async () => {
        const result = await draftRequest("suite", {original_source: rehearsalDraft.original});
        uxDownload("draft-suite.json", result.download);
    }, draftEligibility() !== "ready");
});
