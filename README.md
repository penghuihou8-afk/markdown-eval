# MarkProbe

[简体中文](README.zh-CN.md) · [Skill](SKILL.md) · [Examples](examples/)

MarkProbe compares Markdown files before and after a prompt or model change. It shows which files started failing and which ones you fixed.

In the [old](examples/old/) and [new](examples/new/) folders, **one of two files passes** the structural checks.

![brief.md gains a required Summary section while memo.md loses the URL on line 5.](docs/preview.svg)

[brief.md](examples/new/brief.md) gained its required `Summary`. In [memo.md](examples/new/memo.md), line 5 now says `[Reference]()`. The reader can no longer follow the citation.

## Compare two directories

Keep each task at the same relative path in both directories. New and missing files are listed separately. Run these commands from the repository root with Python 3.9+.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py examples/new --before examples/old --profile examples/profile.json --html review.html --json cases.json
```

Open `review.html`. In the [rule profile](examples/profile.json), `require` names mandatory sections and `blocking` determines which findings fail a document. Other checks cover empty files, skipped heading levels, uneven tables and unclosed code fences. Verifying claims and citations still takes source material.

## Browse regressions

[Download the project](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip), unzip it and open `lab.html`. Select **Show regressions only** to narrow the built-in ten-file example to two files. To inspect the pair above, load your `cases.json` and click **Analyze input**.

## Review with an agent

```sh
npx skills add penghuihou8-afk/markprobe
```

Give the agent the original brief, source material and both drafts. Here's a sample request for Codex.

> $markprobe Start with files that used to pass. Point me to the broken lines and tell me what a reader can no longer do. List any claims you couldn't verify separately.

[Manual install](docs/install.md) · [Method](references/playbook.md) · [Evaluation](docs/evaluation.md) · [Contributing](CONTRIBUTING.md)
