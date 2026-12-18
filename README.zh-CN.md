# MarkProbe

[English](README.md) · [评测方法与结果](benchmark/README.md) · [400 份明细](benchmark/cases.csv) · [技能说明](SKILL.md)

MarkProbe 用来评测 Agent 生成的 Markdown 报告。给它原始任务和成稿，它会逐项检查交付内容，标出有问题的行。配套脚本可以批量检查格式，并测量报告在手机和桌面宽度下有没有超出屏幕。

## 一份格式检查通过的报告，漏掉了哪些内容？

[DeepResearch Bench](https://huggingface.co/datasets/muset-ai/DeepResearch-Bench-Dataset) 第 41 题要求横向比较十部电影。Perplexity 的报告列出了十部电影，片长表和制作公司表各有六部。

![第 4 名和第 5 名分别只出现在其中一张表里，只有第 1、2、6、9、10 名两项都齐。](docs/preview.zh-CN.svg)

按片名对照，只有 **5 部电影同时列出了片长和制作公司**。报告还给出了平均片长，但读者没法用表中数据复算十部电影的均值。这份报告没有触发任何 Markdown 格式警告。

可以在[逐篇评审记录](benchmark/reviews.json)中搜索 `1556de69`，对照原文第 9–20、26–33 和 41–48 行。

## 公开数据实测

四套系统回答了相同的 100 道题。我们检查了 400 份已有成稿，并从有专家标注的任务中选了三题，另请 Agent 逐篇复评。

| 检查项 | 范围 | 结果 |
| --- | --- | --- |
| Markdown 格式 | 400 份 | 169 份有警告，152 份涉及标题跳级。警告需要结合上下文判断。 |
| 排版 | 每份测两种宽度 | 手机宽度有 20 份整页溢出，桌面宽度有 12 份。让代码块独立滚动后，两组都降到 0。 |
| 分析深度 | 12 份，18 对 | 11 对和专家排序一致，2 对相反，5 对至少一方打平。 |
| 可读性 | 同样的 18 对 | 8 对与专家排序相反，10 对打平。该项暂时保留人工复核。 |

[下载项目](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip)，解压后打开 **lab.html**，可以筛选全部记录、查看专家评分和逐篇评语。评测对象是数据集收录的历史版本。三道题的复评结果只用于检查评分方法。

## 用自己的报告试一下

```sh
npx skills add penghuihou8-afk/markprobe
```

在 Codex 里附上原始任务、Markdown 文件和可用的参考资料。

> $markprobe 按原始任务检查这份报告。每张表都覆盖了要求比较的对象吗？标出漏项和行号，复算关键数字，把缺少依据的结论单独列出来。

内容判断由 Agent 完成。脚本可以统计已提交的评分、检查格式和测量版面。外部资料不足时，事实准确性保留为未核验。

## 批量评测

在项目根目录使用 Python 3.9+。比较前后两个目录时，同一任务使用相同的相对路径。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py new/ --before old/ --html changes.html
python3 scripts/evaluate.py batch.jsonl --reviews reviews.json --json results.json --html review.html
```

[批量输入格式和排版测试](references/scoring.md) · [手动安装](docs/install.md#手动安装) · [结构对比工具](compare.html) · [复现评测](benchmark/README.md)
