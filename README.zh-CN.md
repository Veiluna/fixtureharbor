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


[下载 v1.0.0 的 fixtureharbor.pyz](https://github.com/Veiluna/fixtureharbor/releases/download/v1.0.0/fixtureharbor.pyz) · [完整命令与格式](README.md)

FixtureHarbor 是用于合成 API 合约的本地排练工具，使用 Python 3.11+ 标准库，无需安装依赖。场景和示例订单均为虚构数据，不连接上游服务。

```sh
python fixtureharbor.pyz demo
python -m fixtureharbor run examples/orders.json examples/cases.json
```

当版能力：Cross-version regression tracing。累计提供前 20 项真实能力，详见英文首页。JSON 场景按 `method` 与 `path` 匹配声明式规则；校验错误会给出诊断，不会作为成功处理。

源码验证与打包：

```sh
python -m unittest discover -s tests -v
python build.py
```

打包结果固定文件顺序、时间和权限，不携带机器路径、字节码或本地数据库。发行附件可移至其他目录直接运行 `demo`。

启动本地服务与工作台：

```sh
python fixtureharbor.pyz serve examples/orders.json --port 8765
```

打开 http://127.0.0.1:8765/__fixtureharbor/ 。只绑定本机回环地址。浏览器导入 JSON 后选择内容哈希版本。

分步排练中粘贴一个 `{name,steps}` 用例。点击 **Run next step** 查看预期、实际、规则和状态；每次从初态重放用例前缀，独立于持久 HTTP 会话。示例默认故意使用错误预期，便于观察差异。**Reset case** 清空检查进度。

`run --junit results.xml` 可用于 CI，退出码 0 表示通过，1 表示断言失败，2 表示输入或操作无效。`--html report.html` 生成可离线打开的报告。场景、环境、用例均只使用明确传入的合成 JSON 值。

`freeze` 将场景、环境、用例和 SHA256 清单封装；`replay` 逐文件校验后在异目录复现。`trace` 对相同用例批次运行多个场景，定位首个响应或状态偏离。浏览器中选择两个版本后使用 **Use comparison pair** 和 **Locate first deviation**。

## 输入完整性

重复 JSON 键、非有限数和 `1e999` 等指数溢出均拒绝处理。程序入口也校验完整用例 JSON；输入无效时退出码为 2。

浏览器将场景、用例及环境原文交给统一 Python 解析器，保留重复键诊断、大整数以及 `0.0` 与 `0` 的区别。载入场景和结果面板使用服务端无损文本；分步切片也由服务端执行。

## 输出文件保护

CLI 报告及冻结包必须写入已有目录中的新文件。已有文件（含数据库、输入文件和软硬链接别名）、符号链接/重解析路径和输出之间的重名，均在写入前拒绝。所有报告先统一生成，再以不覆盖方式发布；失败时清理由本次操作创建的文件。输出文件系统须支持同目录硬链接，不支持时安全报错。每次运行使用新文件名。JUnit 对全部 XML 1.0 非法字符做可见转义。

冻结前会将场景、环境、用例及清单的完整未压缩总大小，按重放相同的 8 MiB 限制检查，超限时不创建输出。

JSON 文件使用 UTF-8。字符串和键可含中文及表情符号，未配对的 UTF-16 代理码位会触发校验错误。CLI 对非 ASCII 字符使用 JSON 转义，旧编码终端也能读取完整结果。

直接调用 Python 接口时，接受的类型为 `None`、布尔值、整数、有限浮点数、Unicode 字符串、列表和键为字符串的字典。每份文档最多嵌套 128 层容器。循环引用、元组、集合和内置类型的子类会触发 `Invalid`。同一列表或字典可以在多个位置重复使用。
