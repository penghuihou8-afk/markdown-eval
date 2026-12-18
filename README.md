# Markdown Eval

Evaluate AI-generated Markdown for task alignment, accuracy, logic, and rendering quality.

[简体中文](README.zh-CN.md) · [Download sample report](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) · [Rubric](references/dimensions.md) · [SKILL.md](SKILL.md)

Give your agent **the original brief and one or more Markdown files**. Markdown Eval produces an **interactive HTML review** with four scores, the evidence behind each deduction and a proposed fix. It distinguishes a plan from a finished deliverable and records what the reviewer could not verify.

[![Markdown Eval report comparing four responses to the same research task. Download the interactive example.](docs/report.jpg)](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html)

Open the [downloaded HTML](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) in a browser. Select a report to inspect its issues, filter by dimension or export the rows you want to fix. The current report interface is in Chinese.

## What gets checked?

| Dimension | What to look for | Example |
| --- | --- | --- |
| D1 · Task alignment | Requested outcome, constraints and delivery stage | A comparison of ten films lists runtimes for only six. |
| D2 · Accuracy and source fidelity | Arithmetic, units, internal consistency and accessible sources | A film's box office figure differs by a factor of ten between the text and the table. |
| D3 · Logic and feasibility | Evidence for conclusions, dependencies and acceptance tests | Counting hits alone gives no success rate without the total releases per genre. |
| D4 · Markdown rendering | Whether the rendered output preserves the source and its relationships | A table can clip cells even if the page fits the viewport. |

Each dimension starts at five. A root cause counts once. The mean requires all four dimensions. A score describes what the reviewer could check. Evidence coverage appears alongside it.

## Inputs

- **Brief** with the user's requirements and the expected stage of work. Without it D1 remains unscored.
- **Markdown** as pasted text, a file or a directory. Pair each document with its brief.
- **Optional evidence** such as source documents, attachments, screenshots or a local renderer. Without rendering evidence D4 remains unscored.

## Outputs

| File | Contents |
| --- | --- |
| [report.html](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/examples/report.html) | Offline dashboard, issue filters, per-document reviews and CSV export |
| scores.csv | Four scores, verification status, observed mean and capped result for each document |
| issues.csv | One confirmed issue per row, with severity, line numbers, impact and suggested repair |
| assessment.json | Structured results for follow-up analysis |

<details>
<summary>See a document review and its supporting evidence</summary>

![Per-document scores and repairs](docs/detail.jpg)

</details>

## Install and run

```sh
npx skills add penghuihou8-afk/markdown-eval
```

Attach the brief and files in Codex and try this request.

> $markdown-eval Review these Markdown files. Assess plans against the planning brief. Show the lines behind each deduction, separate open questions and generate the HTML report and both CSVs.

The agent reads the documents and records judgments. The local builder validates evidence anchors, computes scores and writes files. Include original text and screenshots only in private reports. Even a source-free export may contain sensitive titles or notes.

## Rebuild the example

The example uses four archived responses to task 41 from [DeepResearch Bench](https://huggingface.co/datasets/muset-ai/DeepResearch-Bench-Dataset/tree/f7d27cdd3930dd1eaf67a217821e616cc62e9f8e). These are fresh agent reviews, with references to the original article lines. Page widths were measured at 390 and 1200 CSS pixels. Rendering coverage is partial. External box office figures remain unverified. One task cannot establish a model ranking.

Run from the repository root with Python 3.9+. This replays the [recorded judgments](examples/film-review.json).

```sh
python3 scripts/report.py build examples/film-review.json --out local/demo
```

[Input format and rendering](references/record.md) · [Manual install](docs/install.md) · [Earlier 400-report study with a separate rubric](benchmark/README.md)
