# v3.49.0 · 导出可直接运行的用例组

基于 v3.48.0。FixtureHarbor 默认以简体中文显示。

本版操作为 **支付移到第一步 → 隔离运行 → 下载原稿与草稿用例组 JSON**。使用随包链接中的本地合成样例，实测 **已有 run 命令以相同顺序给出通过和失败。**

完整步骤及独立程序入口见 [README.md](README.md)。

`python fixtureharbor.pyz run orders.json draft-suite.json` 可原序复跑两份用例。示例故意失败时退出码为 `1`。有显式变量时附加 `--env variables.json`。
