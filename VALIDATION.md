# v3.25.0 验证记录

本版正常独立 pyz 入口通过真实 Chromium 159 验证；页面、旧及新增交互、独立 HTML 报告与审计/回执摘要均默认简体中文。使用外部合成文件与检出目录之外的工作目录，外部网络请求为 0。

Python 3.11（UTF-8 模式）与 3.14 累积 unittest 均通过。变更 Python 文件 Ruff 与 JavaScript 语法检查通过。两个解释器构建字节完全相同，SHA256：`76b3f329fc87c3fc754e3b06f273e4810b224fd6ac7f88f0c4c4985c28c4a82c`。

构建校验字段：same standalone SHA256 `76b3f329fc87c3fc754e3b06f273e4810b224fd6ac7f88f0c4c4985c28c4a82c`
