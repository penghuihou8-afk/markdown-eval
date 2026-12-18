# MarkProbe

[简体中文](README.zh-CN.md) · [Agent instructions](SKILL.md) · [Field guide](references/playbook.md) · [Examples](examples/)

## Which documents got worse?

A higher pass rate can hide a broken report. Match old and new tasks, review the regressions first, and keep syntax checks separate from evidence about content.

![The overall structural pass rate rose by 20 percentage points. Two previous passes now fail. Review those cases before a release decision. The small folder fixture below also shows a zero net change with a real regression.](docs/preview.svg)

The overall structural pass rate rose by 20 percentage points. Two previous passes now fail. Review those cases before a release decision. The small folder fixture below also shows a zero net change with a real regression.

## Try it without Python

**In your browser** · [Download ZIP](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip) and open `lab.html`. Paste a MarkProbe JSON report or labeled before/after decisions. Search case IDs and isolate regressions. Markdown parsing runs in the optional CLI. All examples are synthetic. Use Print report to save a PDF.

**With an agent** · Install the skill with the optional [Skills CLI](https://github.com/vercel-labs/skills) or use the manual path below.

```sh
npx skills add penghuihou8-afk/markprobe
```

Try this prompt in Codex. In Claude Code, use `/markprobe` with the same request.

> $markprobe Review these two batches against the brief. List regressions, missing tasks and any claims that need evidence. Separate structural failures from editorial judgment.

<details><summary>Manual installation, updates and removal</summary>

Copy the extracted folder containing SKILL.md to one of these project paths. Rename the folder exactly as shown. Keep scripts and references together.

| Client | Project folder |
| --- | --- |
| Codex | `.agents/skills/markprobe/` |
| Claude Code | `.claude/skills/markprobe/` |

Start a fresh session. Check the skill appears and try the sample question. For updates compare your edits before replacing this one folder. To uninstall move that folder out of the discovery path. Other clients may require different paths.

</details>

## Choose a workflow

| Task | What you get |
| --- | --- |
| One document | Review instructions, source support, numerical consistency and reader impact. |
| Batch audit | Inspect six structural rules. Separate blockers from advisories with a JSON profile. |
| Release review | Match relative paths, expose regressions and track newly introduced rule hits. |

## Reproduce the analysis

For exact calculations use Python 3.9+ from the project root. Choose fresh output paths.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py --demo --html report.html --json report.json
python3 scripts/analyze.py examples/new --before examples/old --profile examples/profile.json --html audit.html --json cases.json
python3 scripts/analyze.py examples/new --require Summary --ignore heading-jump
python3 -B -m unittest -v
```

The browser and the script work locally. The agent can explain a small case directly in chat. The local CLI accepts files up to 32 MB each. The browser accepts text up to 2 MB and includes a resettable sample.

## Limitations and privacy

The CLI checks heading jumps, empty destinations, pipe-table width, unclosed fences, blank files and missing sections. It never verifies factual accuracy. Complex renderer-specific syntax needs review in the target renderer. Identical paths must represent the same task.

Use redacted inputs. Your agent may transmit context under its own data policy. Review local outputs before sharing. Client installation paths are documented for manual verification.

[Evaluation cases](docs/evaluation.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md)
