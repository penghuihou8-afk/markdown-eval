# Markdown Eval

[English](README.md) · [下载示例报告](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) · [评分规则](references/dimensions.md) · [SKILL.md](SKILL.md)

Markdown Eval 是一个评估 Markdown 产物的 Agent Skill。把**原始任务和一份或一批 Markdown** 交给 Agent，它会对照要求检查内容和执行路径，结合渲染证据，交付一份能追溯到原文行号的 **HTML 评估报告**。

[![电影票房报告四维评估。点击下载可交互的 HTML 示例。](docs/report.jpg)](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html)

[下载 HTML](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) 后用浏览器打开。点一份报告查看扣分原因，点某个维度筛选问题，再把需要改的条目导出成 CSV。

## 评估哪四个维度？

| 维度 | 看什么 | 例子 |
| --- | --- | --- |
| D1 任务理解与目标对齐 | 目标、范围、硬约束和当前交付阶段 | 要求逐片比较十部电影，片长表只列出六部 |
| D2 内容准确性与依据忠实度 | 数字、单位、内部一致性和可核对的来源 | 同一部电影在正文和表格中的票房相差近十倍 |
| D3 结构逻辑与可执行性 | 推理能否支持结论，计划能否执行和验收 | 只看票房前十，缺少各类上映总量，无法比较成功概率 |
| D4 Markdown 解析与渲染完整性 | 源码与渲染结果是否一致，内容有没有丢失、裁切或错位 | 页面没有横向滚动，仍需确认表格里的数据是否显示完整 |

每维从 5 分起扣，同一根因只扣一次。四维都有分才计算观察均分。计划按当前阶段的要求评估。缺少参考资料时保留待核项，缺少渲染证据时 D4 留空。分数和核验范围一起看。

## 需要提供什么？

- **任务要求**。用户原话、交付阶段和必须满足的约束。缺少原始任务时，D1 留空。
- **Markdown 产物**。直接粘贴正文，或提供单个文件、目录。批量评估时说明每份文档对应哪个任务。
- **可选证据**。原始材料、附件、目标平台的渲染截图，或提供可用于测量的本地渲染环境。

## 会拿到什么？

| 文件 | 用途 |
| --- | --- |
| [report.html](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) | 查看四维分数、证据覆盖、问题分布和单份评语，可筛选、打印和导出 |
| scores.csv | 每份产物一行，含各维分数、核验状态、观察均分和封顶后分数 |
| issues.csv | 每个确认问题一行，含严重度、行号、影响和修改建议 |
| assessment.json | 保存结构化结果，方便复查或接入自己的评测流程 |

<details>
<summary>查看单份报告的扣分详情截图</summary>

![逐维评分与问题详情](docs/detail.jpg)

</details>

## 安装与使用

```sh
npx skills add penghuihou8-afk/markdown-eval
```

在 Codex 里附上任务和文档后，可以直接说

> $markdown-eval 请按四维口径评估这批 Markdown。区分执行计划和最终成稿，逐项列出证据行、影响和最小修复。没有核实的内容单独列出。生成交互式 HTML 报告、评分表和问题台账。

Agent 阅读原文、核对证据并填写评审记录。脚本负责校验、算分和生成文件。只有本地私有版本按需嵌入原文、任务或截图。分享前请检查评语和标题是否含有敏感信息。

## 示例来自哪里？

用 [DeepResearch Bench](https://huggingface.co/datasets/muset-ai/DeepResearch-Bench-Dataset/tree/f7d27cdd3930dd1eaf67a217821e616cc62e9f8e) 第 41 题的四份历史报告重新试评。行号对应各份 article 字段。四份均测过 390 和 1200 像素下的页面宽度，D4 按部分验证处理。评语来自本次 Agent 评审，未全面核验外部票房数字。单题示例不能代表模型排名。

在仓库根目录用 Python 3.9+ 重建示例。命令会读取[已经完成的评审记录](examples/film-review.json)，不会重新评审正文。

```sh
python3 scripts/report.py build examples/film-review.json --out local/demo
```

[输入格式与渲染步骤](references/record.md) · [手动安装](docs/install.md#手动安装) · [早期 400 份报告实验，独立口径](benchmark/README.md)
