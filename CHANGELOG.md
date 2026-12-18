# Changes

## Unreleased

- Rename the skill to `markdown-eval`. Invoke it with `$markdown-eval` in Codex or `/markdown-eval` in Claude Code. Existing assessment files remain compatible.

## 0.4.0 · Evidence reports

- Assess Markdown deliverables against a four-dimension rubric and keep unknowns visible.
- Export an interactive report, two CSV tables and structured results.
- Reproduce a public film analysis example. Keep the earlier preference experiment separate.

## 0.3.0 · Report evaluation

- Review reports against their prompts with evidence-linked ordinal judgments.
- Measure page overflow in offline Chrome and compare a local scrolling treatment.
- Publish a 400-report audit and 12-report review pilot. Keep readability under human review.
- Open lab.html for the public audit and compare.html for the earlier regression viewer.

## 0.2.0 · Standalone edition

- Split the Markdown evaluator into an independent skill with a field guide and prompt-only path.
- Added a self-contained browser lab. Paste a JSON report from the evaluator or labeled before/after decisions. Search case IDs and isolate regressions. Markdown parsing runs in the optional CLI.
- Added deterministic fixtures and a test suite. Match relative paths, expose regressions and track newly introduced rule hits.
