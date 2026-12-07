# FixtureHarbor v3.29.0：生成注明合成输入、实际断言和证据范围的可打印交接页

[下载本版独立程序](https://github.com/Veiluna/fixtureharbor/releases/download/v3.29.0/fixtureharbor.pyz) · [本地候选产物](fixtureharbor.pyz) · [English](README.en.md) · Python 3.11+ · MIT

页面默认简体中文。典型任务是用单个下载产物检查本地合成证据。下载配对样例后运行下面一条命令即可开始。

下载 [订单场景 JSON](examples/orders.json) 和 [单个用例 JSON](examples/case.json)，与独立程序放在同一目录。

```sh
python fixtureharbor.pyz serve orders.json --db rehearsal.sqlite3 --port 8765
# 打开 http://127.0.0.1:8765/__fixtureharbor/
```

维护人实发通用攻略：https://gist.github.com/Veiluna/1f0e3235d7e26d18eb5b4f601e8943e0

选择场景文件并预览，点击“校验并导入预览场景”才保存不可变版本。选择单个用例 JSON 对象，预览后点击“载入预览用例”。点击“运行全部步骤”，可看到 2 步通过，状态依次 cart → placed → paid；列表显示实际版本完整 SHA256。把首步预期 status 从 201 改为 200 后再运行，第 1 步失败、第 2 步通过。

本版可判定演示：**故意失败运行后打印交接页显示失败 1、观测 2、合成标识、完整版本且不含正文。**

所有输入示例均为显式合成数据。页面、预览和错误默认中文；机器字段名、命令、版本哈希和用户输入保持原样。缺失测量及缺少观测保持未知，不能推断为零、成功或已匹配。

仅绑定数字回环地址，不访问上游服务。所有操作通过正常工作台入口完成，导出与打印摘要均注明实际范围；生成清单不等于人工评审。

## 本轮累积操作

- v3.10.0：选择场景、载入用例、执行与结果入门导航
- v3.11.0：本地场景文件预览、取消和明确校验导入
- v3.12.0：本地用例文件预览并加载
- v3.13.0：下载可修改的合成场景与配对用例
- v3.14.0：执行前实时查看计划步骤与摘要
- v3.15.0：选择计划步骤查看预期断言而不执行
- v3.16.0：只看失败步骤并恢复全部
- v3.17.0：一键定位首个失败步骤
- v3.18.0：逐步折叠或展开实际报告的预期与实际证据
- v3.19.0：按已观察状态转换查看轨迹
- v3.20.0：按实际匹配规则查看结果步骤
- v3.21.0：只看明确未匹配步骤，缺失观测单独说明
- v3.22.0：校验显式合成环境键，错误保持上次有效状态
- v3.23.0：导出含完整版本、用例与索引的步骤定位单
- v3.24.0：在会话内收集失败调查项并移除或清空
- v3.25.0：导出默认省略请求响应正文的 Markdown 清单
- v3.26.0：搜索不可变版本并核查完整哈希与实际规则摘要
- v3.27.0：交换比较方向并实际重新计算
- v3.28.0：显式构建当前版本或比较对回归并由用户运行
- v3.29.0：生成注明合成输入、实际断言和证据范围的可打印交接页

## 其他既有入口

运行 `python fixtureharbor.pyz --help` 可查看完整命令。可迁移计划与回执对比见 [中文用法](docs/PORTABLE.md)，英文历史完整说明见 [English](README.en.md)。数据库保留在用户明确指定的本地路径。

## 验证与构建

`python -m unittest discover -s tests` 运行累积测试。Windows Python 3.11 使用 UTF-8 模式。`python build.py` 构建独立程序，固定时间戳、权限与排序；Python 3.11 和 3.14 生成相同字节。浏览器截图来自本版实际 pyz、数字回环地址及外部合成文件，见 [工作台截图](docs/workbench.png)。

<details>
<summary>高级说明：只有独立 pyz 时离线提取示例</summary>

在空目录运行；排他创建文件，不覆盖已有输入。

```sh
python -c "import zipfile,pathlib,json; z=zipfile.ZipFile('fixtureharbor.pyz'); open('synthetic-scenario.json','xb').write(z.read('fixtureharbor/data/orders.json')); open('synthetic-case.json','x',encoding='utf-8').write(json.dumps(json.loads(z.read('fixtureharbor/data/cases.json'))[0]))"
python fixtureharbor.pyz serve synthetic-scenario.json --db rehearsal.sqlite3 --port 8765
# 打开 http://127.0.0.1:8765/__fixtureharbor/
```

</details>
