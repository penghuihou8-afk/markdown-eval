# MarkProbe

[English](README.md) · [Agent 工作流](SKILL.md) · [分析口径](references/playbook.md) · [模拟样例](examples/)

## 通过率涨了，哪些文档反而变差了？

按任务配对两批文档，先找退步样本，再按交付要求审查内容。把结构规则、人工判断和待核实事实分开。

![10 篇模拟文档中总通过率提高了 20 个百分点，却有两篇原本正常的文档退步。另一个目录示例中总分不变，同时出现一篇修复和一篇退步。](docs/preview.svg)

10 篇模拟文档中总通过率提高了 20 个百分点，却有两篇原本正常的文档退步。另一个目录示例中总分不变，同时出现一篇修复和一篇退步。

## 无需 Python 即可体验

**浏览器使用** · [下载项目](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip) 解压后用浏览器打开 `lab.html`。粘贴评测 JSON 或已标注的前后结果，可搜索和筛选退步样本。原文批量解析由可选脚本完成。所有示例均为模拟数据。可用 Print report 另存为 PDF。

**用 Agent 调用** · 可选用 [Skills CLI](https://github.com/vercel-labs/skills) 或下方手动方式。

```sh
npx skills add penghuihou8-afk/markprobe
```

在 Codex 中试试下面的提示词。Claude Code 可用 `/markprobe` 加上相同的请求。

> $markprobe 请按任务要求对比两批报告，定位退步、缺失样本和待核实说法。格式缺陷和内容判断分开。

<details><summary>手动安装、更新与移除</summary>

将包含 SKILL.md 的解压目录整体复制到下列项目路径之一，按下表命名，保留脚本和参考资料。

| Client | Project folder |
| --- | --- |
| Codex | `.agents/skills/markprobe/` |
| Claude Code | `.claude/skills/markprobe/` |

开启新会话，查看技能列表并试用。更新前比对本地修改，卸载时将该目录移出技能路径。其他客户端请按其官方目录结构操作。

</details>

## 选择场景

| 任务 | 交付内容 |
| --- | --- |
| 单篇审查 | 根据任务约束、证据、数字和可用性给出修复建议。 |
| 批量检查 | 六项结构规则可区分阻断与提示。 |
| 上线评估 | 按相对路径配对，单列未匹配样本和新增问题。 |

## 复现分析

如需精确计算，在项目根目录用 Python 3.9 以上运行。输出路径需为新文件。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py --demo --html report.html --json report.json
python3 scripts/analyze.py examples/new --before examples/old --profile examples/profile.json --html audit.html --json cases.json
python3 scripts/analyze.py examples/new --require Summary --ignore heading-jump
python3 -B -m unittest -v
```

浏览器和脚本都在本地处理数据。简单场景可交给 Agent 直接在对话中分析。脚本单文件上限为 32 MB，交互页支持 2 MB 以内的文本，可重置示例。

## 适用范围与隐私

脚本覆盖标题跳级、空链接、表格列数、代码围栏、空文档和必需章节。事实核验需要证据，复杂嵌套需在目标渲染器复核。相对路径一致还需确认任务一致。

请使用脱敏输入。托管 Agent 可能按自身策略处理上下文。分享前检查报告。客户端安装路径提供给使用者自行验证。

[Evaluation cases](docs/evaluation.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md)
