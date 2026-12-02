# FixtureHarbor 中文上手

[下载 v0.10.0 的 fixtureharbor.pyz](https://github.com/Veiluna/fixtureharbor/releases/download/v0.10.0/fixtureharbor.pyz) · [完整命令与格式](README.md)

FixtureHarbor 是用于合成 API 合约的本地排练工具，使用 Python 3.11+ 标准库，无需安装依赖。场景和示例订单均为虚构数据，不连接上游服务。

```sh
python fixtureharbor.pyz demo
python -m fixtureharbor run examples/orders.json examples/cases.json
```

当版能力：Loopback mock server。累计提供前 10 项真实能力，详见英文首页。JSON 场景按 `method` 与 `path` 匹配声明式规则；校验错误会给出诊断，不会作为成功处理。

源码验证与打包：

```sh
python -m unittest discover -s tests -v
python build.py
```

打包结果固定文件顺序、时间和权限，不携带机器路径、字节码或本地数据库。发行附件可移至其他目录直接运行 `demo`。

## 输入完整性

重复 JSON 键、非有限数和 `1e999` 等指数溢出均拒绝处理。程序入口也校验完整用例 JSON；输入无效时退出码为 2。

JSON 文件使用 UTF-8。字符串和键可含中文及表情符号，未配对的 UTF-16 代理码位会触发校验错误。CLI 对非 ASCII 字符使用 JSON 转义，旧编码终端也能读取完整结果。

本版在本地运行声明式规则和匹配测试。HTTP 测试通过真实回环套接字验证，SQLite 保存会话及回执。
