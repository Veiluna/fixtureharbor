# FixtureHarbor v3.49.0 · Export the original and draft as a runnable suite

[Download the standalone release](https://github.com/Veiluna/fixtureharbor/releases/download/v3.49.0/fixtureharbor.pyz) · [中文工作台](README.md)

Use the [orders scenario](examples/orders.json) and load the [single case](examples/case.json), then open an independent draft. For the version-specific steps and observed results, see the Chinese guide.

Run `python fixtureharbor.pyz run orders.json draft-suite.json` against the downloaded pair. The sample intentionally fails its draft case and exits with code 1. Add `--env variables.json` if your saved case uses explicit variables.

---

# FixtureHarbor v3.29.0 · Printable synthetic rehearsal handoff

[Download v3.29.0: fixtureharbor.pyz](https://github.com/Veiluna/fixtureharbor/releases/download/v3.29.0/fixtureharbor.pyz) · [Candidate file / 本地候选产物](fixtureharbor.pyz) · Python 3.11+ · MIT

**生成注明合成输入、实际断言和证据范围的可打印交接页**

Typical task / 典型任务：inspect local synthetic evidence using one standalone download / 用单个下载产物检查本地合成证据。

```sh
python -c "import zipfile,pathlib,json; z=zipfile.ZipFile('fixtureharbor.pyz'); pathlib.Path('synthetic-scenario.json').write_bytes(z.read('fixtureharbor/data/orders.json')); pathlib.Path('synthetic-case.json').write_text(json.dumps(json.loads(z.read('fixtureharbor/data/cases.json'))[0]),encoding='utf-8')"
python fixtureharbor.pyz serve synthetic-scenario.json --db rehearsal.sqlite3 --port 8765
# Open http://127.0.0.1:8765/__fixtureharbor/
```

Maintainer workflow guide / 维护人实发通用攻略: https://gist.github.com/Veiluna/1f0e3235d7e26d18eb5b4f601e8943e0

Select `synthetic-scenario.json` → preview → Validate & import previewed scenario. Select `synthetic-case.json` → preview → Load previewed case. Click Run all steps. Observe two passing steps, cart → placed → paid, under the selected full SHA256 version. To inspect a real assertion failure, edit the first expected status from 201 to 200, then run again: step 1 fails and step 2 passes. External scenario/case files must be explicit synthetic inputs; a case is one object, not an array.

选择 `synthetic-scenario.json` → 预览 → Validate & import previewed scenario。选择 `synthetic-case.json` → 预览 → Load previewed case。点击 Run all steps，可观察两个步骤通过，状态依次 cart → placed → paid，并显示实际使用的完整版本 SHA256。把首步预期 status 从 201 改为 200 后重跑，可看到第 1 步断言失败，第 2 步通过。外部场景与用例须为显式合成输入；用例是单个对象。

Current release demonstration / 本版可判定演示：Prepare printable rehearsal handoff after the intentional failure: failed=1, observed_steps=2, synthetic=true, full version and no bodies. / 故意失败运行后打印交接页显示失败 1、观测 2、合成标识、完整版本且不含正文。

Cumulative operations / 累积操作:
- v3.10.0: Actionable rehearsal onboarding / 选择场景、载入用例、执行与结果入门导航
- v3.11.0: Local scenario preview and explicit immutable import / 本地场景文件预览、取消和明确校验导入
- v3.12.0: Local case preview and load / 本地用例文件预览并加载
- v3.13.0: Downloadable synthetic scenario/case pair / 下载可修改的合成场景与配对用例
- v3.14.0: Live planned-step preview / 执行前实时查看计划步骤与摘要
- v3.15.0: Read-only planned assertion inspection / 选择计划步骤查看预期断言而不执行
- v3.16.0: Failed-step filter / 只看失败步骤并恢复全部
- v3.17.0: First-failure navigation / 一键定位首个失败步骤
- v3.18.0: Collapsible expected/actual evidence / 逐步折叠或展开实际报告的预期与实际证据
- v3.19.0: Observed state transition filter / 按已观察状态转换查看轨迹
- v3.20.0: Matching-rule result filter / 按实际匹配规则查看结果步骤
- v3.21.0: Explicit unmatched request filter / 只看明确未匹配步骤，缺失观测单独说明
- v3.22.0: Validated explicit synthetic environment editing / 校验显式合成环境键，错误保持上次有效状态
- v3.23.0: Minimal executed-step locator export / 导出含完整版本、用例与索引的步骤定位单
- v3.24.0: Session failure investigation list / 在会话内收集失败调查项并移除或清空
- v3.25.0: Body-free Markdown investigation export / 导出默认省略请求响应正文的 Markdown 清单
- v3.26.0: Immutable version search and full hash inspection / 搜索不可变版本并核查完整哈希与实际规则摘要
- v3.27.0: Directional comparison swap and recompute / 交换比较方向并实际重新计算
- v3.28.0: Explicit current/pair regression staging / 显式构建当前版本或比较对回归并由用户运行
- v3.29.0: Printable synthetic rehearsal handoff / 生成注明合成输入、实际断言和证据范围的可打印交接页

---

# FixtureHarbor v3.9.0 — Shareable rehearsal summaries / 可分享演练摘要

[Download standalone pyz / 下载独立程序](https://github.com/Veiluna/fixtureharbor/releases/download/v3.9.0/fixtureharbor.pyz) · Python 3.11+ · MIT

Single-file demo in an empty directory / 空目录只放一个 pyz：

```sh
python fixtureharbor.pyz receipt-demo --html report.html
```

Use your own local data / 使用自己的本地数据：

```sh
python fixtureharbor.pyz plan plan.json --scenario scenario.json --cases cases.json -o result.json --receipt receipt.json
```

Compare two saved artifacts without a running service or original database. / 无需运行服务或原数据库即可比较两份已保存产物。 The command also writes report.html with aggregate counts only. / 同时生成仅含聚合计数的 report.html。

Actual output, selected fields / 实际输出节选（[完整输出](docs/DEMO.json)）：

```json
{
  "format": "fixtureharbor-receipt-diff/1",
  "first_change": {
    "suite": "repeat-isolated",
    "case": "probe-case",
    "kind": "response",
    "comparable": true,
    "reason": null,
    "new_failure": true,
    "recovered": false,
    "step": 1,
    "rule_changed": false,
    "status_changed": {
      "before": 200,
      "after": 500
    },
    "state_changed": null,
    "assertion_changed": false,
    "policy_changed": false
  }
}
```

[Input schemas and end-to-end workflow / 输入格式与完整流程](docs/PORTABLE.md)

Compatibility / 兼容说明：v2 adds portable JSON plans while keeping all v1.20 commands and data formats. v3 keeps v2 plan inputs and adds checksummed receipts; no database migration is required. New selectors/checks require the release that introduced them. Receipt hashes detect accidental corruption, not authenticity. Incomparable inputs return 2 only when --gate is used; --gate returns 1 for new failures and 0 for no new failures. v2 has no receipt comparison or --gate command.

本工具只运行显式本地数据和合成演练，不访问上游，不发现凭据。演示不代表真实服务测量。结果文件拒绝覆盖输入和已有文件。收据排除原始属性、请求头和正文；名称/配置仍是用户数据，分享前请审查。身份散列只保证不含原文，不构成匿名化。分享 HTML 仅含计数。

# FixtureHarbor v1.20.0

**Synthetic scenario handoff / 合成场景交接摘要** — offline JSON diagnostics, Python 3.11+, standard library, MIT.

## Run this version / 立即运行本版

[Download v1.20.0: fixtureharbor.pyz](https://github.com/Veiluna/fixtureharbor/releases/download/v1.20.0/fixtureharbor.pyz) · [中文上手](README.zh-CN.md)

The file runs from an otherwise empty directory. 下载后在空目录运行，无需安装或账户。

```sh
python fixtureharbor.pyz analyze handoff
```

Bundled data is invented and synthetic; this is not a live service measurement. 实例为内置合成数据，不代表实机或线上测量。
5 routes and a reproducible SHA256; no body/header values. / 汇总5条路由与可复现SHA256，不含body和header值。

Verified output excerpt / 已验证输出片段：

```text
{"scenario_sha256":"f9c2e9a2a5e1a2862af16c59197e75dc1a97169de9f17f3655cf0fcb65d424c6","routes":[{"method":"GET","path":"/idle","rules":["idle"]},{"method":"GET","path":"/orders","rules":["inspect"]},{"method":"GET","path":"/probe","rules":["probe"]},{"method":"POST","path":"/orders","rules":["create","create-null"]},{"method":"POST","path":"/pay","rules":["pay"]}],"methods":[{"method":"GET","rules":3},{"method":"POST","rules":3}],"statuses":[{"status":200,"rules":3},{"status":201,"rules":1},{"status":202,"rules":1},{"status":204,"rules":1}],"reachability":{"initial":"ready","reachable":["done","placed","ready"],"unreachable":["isolated"],"meaning":"structural possibility only; ignores matching and priority"},"raw_bodies_included":false,"header_values_included":false,"source":"synthetic local scenario; not live service evidence"}
```

Second step / 第二步：

```sh
python fixtureharbor.pyz analyze handoff examples/orders.json
```

Explicit scenario files are strictly validated. Cases are required for case diagnostics; no environment variables are discovered. Structural state edges ignore request feasibility and priority and are not proof of execution. JSON types, omitted bodies and null remain distinct.

提供场景文件时严格验证；用例分析需要显式用例文件。无环境发现。结构状态边只代表可能性，不证明请求可匹配或实际执行。省略 body 与 null、布尔、整数严格区分。

## Cumulative analysis catalogue / 累计诊断目录

- `routes`: Route catalogue / 路由目录
- `methods`: Method distribution / 方法分布
- `statuses`: Response status distribution / 响应码分布
- `constraints`: Request constraint inventory / 请求约束目录
- `headers`: Required header names / 必需 header 名称
- `query-keys`: Query parameter names / query 参数名称
- `body-types`: Body constraint types / body 约束类型
- `route-clusters`: Multiple-rule route clusters / 多规则路由簇
- `priorities`: Priority layers / 优先级分层
- `tie-candidates`: Same-route priority candidates / 同路由同优先级候选
- `transitions`: Structural state edges / 结构状态边
- `reachable`: Structurally reachable states / 结构可达状态
- `terminal-states`: States without outgoing rules / 无出边状态
- `no-incoming`: Noninitial states without incoming edges / 无入边非初始状态
- `state-matrix`: Rule-state availability matrix / 规则状态可用矩阵
- `state-routes`: Available routes by state / 按状态列出可用路由
- `state-switches`: State-changing rule index / 状态切换规则索引
- `case-routes`: Synthetic case call inventory / 合成用例调用目录
- `case-coverage`: Observed synthetic coverage gaps / 实测合成用例覆盖差集
- `handoff`: Synthetic scenario handoff / 合成场景交接摘要


[Download v1.0.0: fixtureharbor.pyz](https://github.com/Veiluna/fixtureharbor/releases/download/v1.0.0/fixtureharbor.pyz) · [中文上手](README.zh-CN.md) · [MIT](LICENSE) · Python 3.11+

**A local rehearsal room for synthetic API contracts.** Define declarative JSON scenarios and inspect deterministic results without an upstream service. Pure Python standard library; no installation or account required.

```sh
python fixtureharbor.pyz demo
```

The standalone demo uses bundled, invented ecommerce data (currency `SYN`, order `order-demo`). It reads no process environment, credentials or customer records. Save the download anywhere and run with Python 3.11 or later.

## From source

```sh
python -m fixtureharbor run examples/orders.json examples/cases.json
python -m unittest discover -s tests -v
python build.py
```

`build.py` writes the root `fixtureharbor.pyz` release attachment using sorted members, fixed 2020 timestamps and fixed permissions. Two builds are byte-identical, including on Python 3.11 and newer versions. Source examples are under `examples/`.

## Available in v1.0.0

1. Declarative matching
2. Strict JSON values
3. Repeated query values
4. Case-insensitive headers
5. State machines
6. Case runner
7. Rule priorities
8. Content-addressed library
9. Durable sessions
10. Loopback mock server
11. Browser workbench
12. Browser step runner
13. Explicit environments
14. Data-driven cases
15. Version comparison
16. Coverage
17. JUnit and CI
18. Offline HTML reports
19. Frozen bundles
20. Cross-version regression tracing

## Scenario format

A scenario has a unique nonempty `name` and a nonempty `rules` array. Each rule has a unique `id`, a `when` request and a `response` (`status`, optional JSON `body`, optional string `headers`). Methods compare without case; paths are exact and start with `/`. Unknown schema fields and duplicate JSON keys fail validation. JSON input uses UTF-8. Strings and object keys must contain Unicode scalar values. An unpaired UTF-16 surrogate returns a validation error. CLI results use ASCII JSON escapes so names and diagnostics round-trip on legacy terminals. Response statuses are 200–599.

`when.body` is a full JSON equality constraint. Missing, `null`, `false`, `0`, `0.0`, strings, arrays and objects remain distinct; object key ordering does not matter. Omitting the constraint accepts any body.

`query` maps strings to ordered arrays of strings, e.g. `{"tag":["red","blue"],"blank":[""]}`. A present query constraint compares the entire query map, retaining duplicate values, blanks and ordering within each key.

Header names are case-insensitive; values compare exactly. Request header constraints are a subset of actual headers. Conflicting case variants are rejected. HTTP framing headers cannot be overridden by a fixture.

Optional `states` and `initial` define a state machine (default state `default`). A rule may specify `state` and `next`; omitting `state` makes it available in every state. A miss preserves state. Unknown transition destinations fail validation.

## Cases and evidence

`cases.json` is an array of `{name,steps}`. Each step has `request` and optional `expect`: `status`, `body`, `headers`, `state`, `rule`, `matched`. Assertions compare strict JSON values; `headers` in expectations compares the full response header object. Each case uses a fresh initial state. Failures include expected and actual values, presence, rule id and before/after state. Exit 0 means pass, 1 means assertion failure, 2 means invalid input or operation.

`priority` is an integer, default 0; the highest priority wins. Multiple matches at the same highest priority report an ambiguity before changing state. Rule array order never breaks a tie.

## Immutable library

```sh
python fixtureharbor.pyz import examples/orders.json --db rehearsal.sqlite3
python fixtureharbor.pyz versions --db rehearsal.sqlite3
```

Version ids are SHA256 over validated canonical UTF-8 JSON (sorted keys, compact separators; array order retained). Whitespace and object key ordering do not produce new versions; changing content does.

Durable `session VERSION SESSION --db rehearsal.sqlite3` pins a version and stores its state. Add `--request request.json --key unique-intent` to consume a request transactionally. Retrying the same key and request returns the original receipt; reusing it for different content fails. Sessions are isolated, survive process restarts and cannot silently switch versions.

## Local HTTP mock

```sh
python fixtureharbor.pyz serve examples/orders.json --port 8765
```

Only numeric IPv4 loopback binds are accepted. No proxy or upstream HTTP client exists. Use `X-Fixture-Session` to isolate state and `X-Fixture-Key` for retry receipts; absent session uses `default`, absent key represents a new intent. Host must exactly match `127.0.0.1:8765` (or the explicit loopback bind), Origin if supplied must be the same origin. Request bodies are limited to 1 MiB, parsed as UTF-8 JSON; duplicate headers and chunked requests are rejected. Use a separate database for separate rehearsals.

## Browser workbench

With the mock running, open [the local workbench](http://127.0.0.1:8765/__fixtureharbor/). Paste scenario JSON, select **Validate & import**, then choose immutable versions from the library. The UI is served from the zipapp itself and works when the attachment is moved away from the checkout. No CDN, analytics or account connection is used. The `/__fixtureharbor/` namespace is reserved for the workbench.

Paste one case object in **Step rehearsal**. **Run next step** runs the case prefix from a fresh initial state, showing only the newly inspected step. **Run all steps** resets and displays all evidence; this isolated runner does not mutate durable HTTP sessions. Changing case text or selected version resets the inspected prefix.

## Explicit synthetic environments

`${name}` is substituted only from an explicitly supplied JSON object, with `--env examples/environment.json` on validate, match, run or serve. A whole-value placeholder preserves JSON types; embedded placeholders require strings. Undefined names fail. `resolve DOCUMENT ENVIRONMENT` emits resolved JSON. Nothing reads operating-system environment variables or files mentioned inside values. Browser cases accept an explicit JSON environment.

A table case adds `rows:[{name:value},...]`; each row merges the explicit environment with its synthetic row values (row values take precedence), resolves placeholders and runs from an independent initial state, with a `[row N]` result name. Try `run examples/orders.json examples/table-cases.json`.

## Compare versions

`compare examples/orders.json examples/orders-changed.json` reports added/removed/changed rules, exact field values and missing-vs-present markers, including responses, priorities and state transitions. The browser **Version comparison** uses stored hashes.

Suite results include rule hit counts, unhit ids, unmatched request evidence and committed state transition counts. Coverage is derived from real engine results; an unmatched request is not a transition hit. Browser rehearsal shows the same summary.

## CI

`run examples/orders.json examples/cases.json --junit results.xml` writes JUnit XML with per-case failures. Exit codes: **0** all assertions passed; **1** valid cases failed assertions; **2** malformed input, ambiguity, missing files or invalid operation. Run `examples/failing-cases.json` for a deliberate failure.

`run examples/orders.json examples/failing-cases.json --html report.html` writes a standalone, offline HTML report (exit 1 expected). All user content is escaped; reports need no server or remote resources. The browser offers **Save offline report**.

## Freeze and reproduce

```sh
python fixtureharbor.pyz freeze examples/orders.json examples/cases.json rehearsal.fhb --env examples/environment.json
python fixtureharbor.pyz replay rehearsal.fhb
```

Copy only `fixtureharbor.pyz` and `rehearsal.fhb` into another directory for the same result. The frozen archive contains exactly scenario, environment, cases and a SHA256 manifest. Replay verifies member names, duplicates, total uncompressed size and every file hash before executing; no extraction occurs. Values are explicit synthetic data and are included in the bundle.

## Trace regressions

```sh
python fixtureharbor.pyz trace examples/cases.json examples/orders.json examples/orders-changed.json
```

The first scenario is the baseline. Every later scenario runs the same case batch independently; output identifies the first differing response or state and the first deviating version (exit 1 if any differs). In the browser select a comparison pair, choose **Use comparison pair**, then **Locate first deviation**. Rule-id changes alone do not count as response/state deviations.

![Real browser rehearsal with deliberate expected/actual difference](docs/workbench.png)

## Boundaries

This is a local, synthetic JSON mock and test tool. It supports exact declarative matching rather than arbitrary executable handlers, real authentication or payment integrations. HTTP sessions are local SQLite records; the browser is an isolated rehearsal view. Review your invented fixtures before exporting them.

## Architecture and contributing

`core.py` owns validation, matching and state transitions. Other modules call it rather than implementing alternate matching logic. `cli.py` is the command adapter; `build.py` is the only release builder. Tests are cumulative and use temporary databases plus real loopback sockets. See [AGENTS.md](AGENTS.md) for this repository’s autonomous independent review workflow.

## Input integrity

JSON parsing rejects duplicate keys, named non-finite constants and exponent overflow such as `1e999`. Programmatic case entry validates the complete JSON document before execution; invalid input returns exit 2.

The browser sends scenario/case/environment source text to the shared Python parser, retaining repeated-key diagnostics, integers beyond JavaScript's safe range and the `0.0`/`0` distinction. Loaded scenarios and result panels display lossless server-rendered text. The server owns case-prefix slicing.

## Artifact output safety

CLI report and bundle destinations must be **new files** in existing directories. Existing files (including databases and input aliases), symbolic/reparse paths and colliding output names are rejected before any target is written. All requested report contents are staged first, then published without replacement; a failed publication rolls back files created by that operation. Output filesystems must support same-directory hard links; unsupported filesystems fail safely. Choose fresh filenames for each run. JUnit display fields escape every XML 1.0-forbidden code point.

Freeze checks the complete uncompressed scenario/environment/cases/manifest total against the same 8 MiB replay limit before creating an output. Accepted bundles therefore satisfy replay size constraints.

Python callers supply plain JSON values: null (`None`), booleans, integers, finite floats, Unicode strings, lists and dictionaries with string keys. Each document supports at most 128 nested containers. Cycles, tuples, sets and Python subclasses raise `Invalid`. Repeated references to the same acyclic list or dictionary serialize as repeated JSON values.
