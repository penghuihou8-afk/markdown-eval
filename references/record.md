# Review records

The reviewer fills judgments. The Python standard-library builder validates them and computes all scores. It never calls a model. Run from the skill folder using Python 3.9+. Supply new output paths.

## Preparation

```sh
python3 scripts/report.py prepare ./docs-to-review --prompts ./briefs --out local/review.json
```

For reports/team/a.md under reports, use briefs/team/a.txt. The optional brief folder mirrors the relative paths of the document folder. You may also populate prompt manually or use brief_ref with a readable evidence identifier. Assign each document a role, scope, four evidence decisions and an issues array. Keep any sha256 produced by prepare. Never edit the original artifact to fit a finding.

- Top-level text fields (plain strings): title, subtitle (date, sample and provenance), summary (one actionable takeaway), limits (exclusions and evidence limits). Also supply records and optional rules as arrays.
- Record fields: id (safe filename stem), title, role, prompt, body (original source), scope, evidence, issues and gaps (list of strings). Optional highlight selects a case and provides its short title. restricted=true excludes source and screenshot previews. Redact sensitive notes separately.
- Each evidence key D1 through D4 contains status (full, partial, unknown or skip) and a nonempty note. A scored D4 requires renderer directly on the record next to evidence, describing the actual setup and evidence. Use withhold as a mapping of dimension IDs to explicit reasons to preserve review exclusions. Without source text, include the original integer lines count for anchored, previously reviewed evidence.
- Each confirmed issue requires root (short cause ID), dim (D1 to D4), severity (轻微, 一般, 严重 or 致命), lines (one-based integer array), problem, impact and fix. Omitted elements need the nearest relevant line and a documented check of the remainder. The same root cannot be counted twice. A gate requires gate set to one confirmed root and gate_reason. Keep unconfirmed suspicions in gaps.
- Optional rules array entries contain name, decision, finding, basis and action, all strings. Leave absent when testing a document rather than a rubric.

See [a completed packet](../examples/film-review.json). It uses brief_ref and source line counts in place of the original texts. The full example can be rebuilt without a content model.

## Rendering

For a baseline geometry check, install requirements.txt and Playwright with local Chrome. Generate a private rendering input directly from the original review packet.

```sh
python3 scripts/report.py layout-input local/review.json --out local/prepared.json
node scripts/layout.cjs local/prepared.json local/layout.json
```

See [layout settings](scoring.md#bring-your-own-reports). Match the document hash to sha256 before using geometry. Raw HTML is escaped and images replaced. Compare source to parsed tables and visible text in the intended renderer when possible. A width check alone supports at most partial D4. A supplied screenshot may be used only for the matching source. Never mark full if evidence is missing.

## Export

```sh
python3 scripts/report.py build local/review.json --out local/assessment
```

The directory contains report.html, assessment.json, scores.csv and issues.csv. Optional --include-source embeds body, brief and line excerpts in the HTML and JSON. Optional --shots DIR embeds local ID.jpg or ID.png in HTML only. Keep exported material local unless the user authorizes sharing. CSV exports include all rows. In the interactive report, the list export respects filters. The main chart totals remain fixed.
