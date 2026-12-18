# MarkProbe

[简体中文](README.zh-CN.md) · [Public benchmark](benchmark/README.md) · [400 results](benchmark/cases.csv) · [Agent skill](SKILL.md)

MarkProbe reviews Markdown reports written by AI agents. Give it the assignment and the report. It checks what the author delivered, points to the relevant lines and tests the layout at phone and desktop widths.

## A report can pass every format check and still miss half the comparison

Task 41 in [DeepResearch Bench](https://huggingface.co/datasets/muset-ai/DeepResearch-Bench-Dataset) asked for a comparison of ten films. The Perplexity report listed ten titles. The table of runtimes covered six films. So did the table of production companies.

![Ranks 4 and 5 are present in different tables. Only ranks 1, 2, 6, 9 and 10 appear in both.](docs/preview.svg)

Matching the titles reveals **five films with both fields**. The reader can't reproduce the average runtime for all ten. The Markdown checker raised zero warnings. The [review notes](benchmark/reviews.json) link the missing coverage to the tables in the original report, ID 1556de69 in the review files.

## Public evaluation

We tested 400 archived reports from four systems on the same 100 prompts. We also compared a small set of fresh agent judgments with the public experts' scores.

| Check | Scope | Result |
| --- | --- | --- |
| Markdown | 400 reports | 169 flagged, including 152 with heading-level jumps |
| Layout | 400 reports at two widths | 20 overflowed at 390 px and 12 at 1200 px. Scrolling preformatted blocks locally eliminated page overflow in this test. |
| Content review | 12 reports on 3 prompts | For depth, 11 pairs agreed with expert ordering, 2 disagreed and 5 tied on at least one side. |
| Readability | The same 18 pairs | 8 disagreements, 10 ties and no matching strict preferences. Keep a human reviewer for this dimension. |

[Methods and limitations](benchmark/README.md) · [Expert means and paired intervals](benchmark/summary.json) · [Download project](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip) and open `lab.html` for the interactive report in Chinese.

## Review your own report

```sh
npx skills add penghuihou8-afk/markprobe
```

Attach the prompt, the Markdown file and any source material. Try this in Codex.

> $markprobe Check each requested comparison against the tables. Which entries are missing? Cite line numbers, show any totals you couldn't reproduce and identify claims that still need sources.

The agent provides the content judgments. The local tools check structure, measure layout and aggregate supplied reviews. They don't infer factual accuracy from links or formatting.

## Batch checks

Use Python 3.9+ from the repository root. For two directories, use the same relative path for the same task.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py new/ --before old/ --html changes.html
python3 scripts/evaluate.py batch.jsonl --reviews reviews.json --json results.json --html review.html
```

[Batch format and layout setup](references/scoring.md) · [Manual install](docs/install.md) · [Structural comparison viewer](compare.html) · [Contributing](CONTRIBUTING.md)
