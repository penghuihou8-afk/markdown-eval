# Agent report audit 01

[中文交互报告，下载后打开](https://github.com/penghuihou8-afk/markdown-eval/raw/refs/heads/main/lab.html) · [Cases](cases.csv) · [Scores and intervals](summary.json) · [Checksums](sources.json)

## Scope

The [DeepResearch Bench dataset](https://huggingface.co/datasets/muset-ai/DeepResearch-Bench-Dataset/tree/f7d27cdd3930dd1eaf67a217821e616cc62e9f8e) supplies historical reports, prompts and human ratings. The [paper](https://arxiv.org/abs/2506.11763) describes the original evaluation. This is an independent analysis of that snapshot. No live API calls were made to the systems being compared. We did not run the original RACE or FACT judging pipelines.

- 100 task IDs × 4 systems. Exact prompt matches across systems. All 400 reports entered the structure and layout checks.
- Task IDs 1–50 have human annotations, covering 200 reports and 150 annotation rows. IDs 51–100 have no human scores here.
- Three deliberately selected Chinese tasks cover technical diagnosis (19), product segmentation (39) and multi-table comparison (41). Only these 12 reports received a new semantic review.

## Human reference scores

Each task contributes the mean of its three annotation rows. The 50 task means have equal weight. Overall is the dataset's own 0–100 field, independent of our ordinal review rubric. Two different rows on task 43 share an annotation ID. We preserved both without assuming three distinct reviewers. Omitting task 43 entirely leaves the order unchanged.

| Archived system | Overall | Coverage | Depth | Instructions | Readability | Overall excluding 43 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OpenAI Deep Research | 80.88 | 82.29 | 80.78 | 80.86 | 78.98 | 80.95 |
| Gemini 2.5 Pro Deep Research | 76.46 | 79.81 | 77.73 | 76.49 | 77.31 | 76.35 |
| Perplexity Research | 67.77 | 70.03 | 64.87 | 72.77 | 71.31 | 67.82 |
| Grok Deeper Search | 64.45 | 66.33 | 58.28 | 72.15 | 70.21 | 64.50 |

The first two rows differ by 4.42 points. The paired 95% percentile interval is 0.13 to 8.52. For each system pair we resample whole tasks with replacement 10,000 times, seed 19041, retaining positions 250 and 9750 in the sorted sample. These exploratory intervals omit rater uncertainty, selection bias and multiple-comparison adjustment.

## Does the skill reproduce expert preferences?

Three separate Codex sessions each received one prompt, four candidate texts and the [review scale](../references/scoring.md). Each session wrote a [checklist](checklists.json) before scoring its four files. We withheld the human scores and replaced filenames with the first eight hex characters of SHA-256 of task ID, slash and system ID. We stripped a leading logo tag while preserving line numbers. Some footers and formatting still disclosed identity. The procedure is partially masked. Each task had one AI reviewer, with no repeat measurement. [Original judgments](reviews.json) contain four ordinal scores, four line references and a proposed repair per document. Notes are in Chinese.

We compare the direction of each pair within the same task. A score of 3 out of 4 has no direct mapping to 75 human points. No tie breaking or threshold tuning. Each row below has 18 pairs (3 tasks × 6). Strict agreement excludes ties from its denominator.

| Dimension | Agree | Opposite | Skill tie only | Expert tie only | Both tie | Strict agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coverage | 8 | 3 | 7 | 0 | 0 | 8 / 11 |
| Depth | 11 | 2 | 5 | 0 | 0 | 11 / 13 |
| Instruction following | 7 | 1 | 9 | 0 | 1 | 7 / 8 |
| Readability | 0 | 8 | 9 | 0 | 1 | 0 / 8 |

**Do not use these results to automate a release decision.** In task 19 the skill preferred the readability of a concise Perplexity report over the OpenAI report (4 vs 2). Expert means favored the latter (63.67 vs 83.67). Task 41 received four identical readability grades. Independent checks of evidence findability and reading effort are a better next test than adjusting these scores retrospectively. Pairs share reports and three prompts cannot estimate population accuracy. This pilot tests the workflow, not the causal benefit of installing the skill.

### Evidence checks

- **19 · Grok, line 40.** The report concentrates on losing samples. Under the time-series interpretation of churn, frequent creation of series is central ([definition](https://docs.victoriametrics.com/guides/understand-your-setup-size/)). The prompt's wording leaves room for ambiguity. Clarify the term before recommending a fix.
- **39 · Gemini, line 13.** A regional total appears smaller than one of its components. Verify period, currency and market definition before combining the figures.
- **41 · Perplexity.** The ranking (lines 9–20), company list (26–33) and runtimes (41–48) cover different sets. The latter two share ranks 1, 2, 6, 9 and 10 only. Reconcile by title before reporting a ten-film average.

These are checks of interpretation and internal consistency. No corpus-wide factuality or citation-support score was computed.

## Formatting and layout

| System | Markdown flags¹ | Page overflow at 390 px | At 1200 px |
| --- | ---: | ---: | ---: |
| OpenAI | 19 | 15 | 11 |
| Gemini | 75 | 2 | 0 |
| Perplexity | 0 | 3 | 1 |
| Grok | 75 | 0 | 0 |

¹ Reports with any warning out of 100 per system. The default structural check uses CommonMark with pipe tables and no required sections. A first heading below H1 counts as a jump. In 400 reports we found 152 with heading jumps, 16 with table width mismatches and 2 with empty links. Categories overlap. A warning is not a verdict on content.

The [renderer](../scripts/layout.cjs) uses offline Chrome 152.0.7977.83 on macOS, Playwright 1.62.1, a 920 px article with 20 px padding and a viewport height of 844 px. Raw HTML is escaped, images replaced, URLs disabled and page scripts blocked. Overflow means document scroll width exceeds the viewport. We repeated each measurement after applying only `overflow-x:auto` to preformatted blocks. Both widths fell to zero page overflows. Code may still scroll inside its block. Renderer, font and template differences affect results. This measures horizontal fit only.

As a parser control, markdown-it-py 4.4.0 in plain CommonMark mode matched the expected HTML string exactly for 649 of 652 [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/) examples. Differences were [218](https://spec.commonmark.org/0.31.2/#example-218), [239](https://spec.commonmark.org/0.31.2/#example-239) and [240](https://spec.commonmark.org/0.31.2/#example-240). This tests the underlying parser, not the quality of the semantic reviewer.

## Reproduce from the repository root

Python 3.12, Node 24 and local Chrome were used. Install dependencies in a clean environment. Use new output paths. Only the dependency and data download steps require network access.

```sh
python3 -m pip install markdown-it-py==4.4.0
npm install --no-save --no-package-lock playwright@1.62.1
python3 scripts/benchmark.py fetch local/data
python3 scripts/benchmark.py mask local/data --out local/blind
python3 scripts/benchmark.py prepare local/data --out local/prepared.json
node scripts/layout.cjs local/prepared.json local/layout.json
python3 scripts/benchmark.py score local/data --layout local/layout.json --out local/results
```

The scoring command replays the recorded judgments and recomputes summary.json and cases.csv. The interactive lab is a snapshot of the published run. To assess a fresh reviewer use the masked files, a frozen rubric and independent sessions without human labels. Retain fresh decisions separately. Scores from a new model run may differ.

Data attribution: muset-ai DeepResearch Bench (dataset card lists Apache-2.0) and John MacFarlane's CommonMark spec (CC BY-SA 4.0). [Source manifests](sources.json) pin exact files. Downloaded texts, expert annotation rows and specification examples stay local. Published files contain derived results and original review notes.
