# FixtureHarbor 可迁移工作流

[English](PORTABLE.en.md)

将以下计划保存为 `plan.json`：

```json
{
  "name": "Local rehearsal",
  "suites": [
    {
      "name": "smoke"
    }
  ]
}
```

可选套件检查可组合使用：

- `cases`：非空、唯一且已存在的用例名列表。
- `require_rule`：套件内至少命中一次指定规则。
- `forbid_rule`：套件内不得命中指定规则。
- `require_status`：至少出现一次指定响应状态码。
- `min_steps`：所选用例实际执行步骤数下限。
- `max_unmatched`：明确未匹配步骤数上限。
- `final_state`：每个所选用例均须结束于该状态。
- `min_rules`：不同已匹配规则数下限。

## 显式合成输入

`scenario.json`：

```json
{
  "name": "Synthetic local API",
  "rules": [
    {
      "id": "probe",
      "when": {
        "method": "GET",
        "path": "/probe"
      },
      "response": {
        "status": 200
      }
    }
  ]
}
```

`cases.json`（CLI 套件为数组；工作台用例编辑器接收其中单个对象）：

```json
[
  {
    "name": "probe-case",
    "steps": [
      {
        "request": {
          "method": "GET",
          "path": "/probe"
        },
        "expect": {
          "status": 200
        }
      }
    ]
  }
]
```

```sh
python fixtureharbor.pyz plan plan.json --scenario scenario.json --cases cases.json -o result.json --receipt receipt.json
```

所有套件和用例均从场景初始状态开始。表格用例按原核心调度器展开。`final_state` 检查每个所选用例，不只看最后一个。名称须唯一。回执保存预期值哈希，不保存原始预期数据；套件策略行在回执差异中使用空用例名。

## 分离后的回执对比

改变显式本地输入后，使用新的 `--receipt after.json` 路径再次运行。将首份回执命名为 `before.json`，只复制独立程序和两份回执到另一目录：

```sh
python fixtureharbor.pyz receipt-diff before.json after.json -o changes.json --gate --html report.html
```

不需要原始输入或运行中的服务。不得覆盖、编辑回执。SHA256 仅验证内容完整性，不保证作者可信。相同入口也能直接读取 native v2 `-o` 结果：

```sh
python fixtureharbor.pyz receipt-diff before-result.json after-result.json -o native-changes.json --gate
```

native v2 报告没有完整性校验和或请求序列身份，读取时保留实际套件计数。步骤身份缺失时输出 `comparable: false`、`new_failure: null`、`recovered: null`；v3.8 起，此类比较的门禁退出 2。

native v3 结果包含校验和、截至各步骤的完整请求前缀 SHA256 及断言身份。请求前缀、断言或套件配置变化时，响应步骤不可比。策略行按套件和检查名匹配，包含 `kind: policy` 及 `check`；新增和移除分别为 `policy_added`、`policy_removed`。判定对比使用所选用例及该项检查配置，策略行省略 HTTP 响应字段。身份哈希不包含原始正文和请求头，但不构成匿名化。
