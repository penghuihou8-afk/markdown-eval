# Evidence rubric

Freeze the task checklist and scale before inspecting identities or earlier scores. Give each of these dimensions a separate ordinal judgment. Use integers from 0 to 4, or null when the task or necessary evidence is unavailable.

| Key | 0 | 2 | 4 |
| --- | --- | --- | --- |
| coverage | Off topic or absent | Addresses the main subject with substantial gaps | All essential questions and important exceptions addressed |
| depth | No reasoning | Some mechanisms or comparisons, material leaps remain | Evidence and alternatives weighed, limits and trade-offs explained |
| instruction | Ignores the assignment | Fulfills only part of the explicit deliverables | Meets every explicit constraint and requested output |
| readability | Unusable | Understandable with repeated effort | Easy to navigate and interpret, including data displays |

Use 1 or 3 between adjacent anchors. Do not reward length. Coverage includes useful scope beyond explicit constraints. Instruction following measures only explicit requests. Check whether a claim changes the recommendation before treating it as material.

## Masked review record

For each candidate record one JSON object with keys id (masked filename stem), scores (object with the four keys), evidence (object with the same keys, each value an object with line, a one-based integer pointing to an anchor, and note, an original concise explanation), verification (supported, contradicted, unverified or mixed), and priority_fix. When scoring a missing element, cite where it should have appeared and check the entire document. No quotes or raw source text in exported notes. If external sources have not been checked, use unverified for external truth. A contradicted rating requires evidence.

Keep the checklist and review notes with the scored batch. Resolve conflicting judgments with a second review. Never use expert annotations as input to a blinded pass. Unmask only for the comparison.

## Bring your own reports

Use UTF-8 JSONL, one record per report. Supply a unique string `id`, a shared string `task` for the same assignment, a string `system` for each model or version, a `prompt` and the Markdown string in `article`. Each task/system pair occurs once. The reviewer reads the prompt and article together. For independent reviews, remove the system field from their copy, use opaque IDs and withhold existing scores. Keep the unmasked copy to aggregate.

Save the array of review records as reviews.json. See [recorded reviews](../benchmark/reviews.json) for the shape. Their masked IDs are specific to the public trial. Keep missing reviews absent. Use null scores when a dimension cannot be evaluated. A score without a valid line reference fails validation. The validator checks presence and bounds, not whether the note is true.

Run from the skill root with Python 3.9+ after installing requirements.txt. Use a fresh output name each time.

```sh
python3 scripts/evaluate.py batch.jsonl --reviews reviews.json --json results.json --html review.html
```

Skip --reviews for a structural audit only. The JSON includes unscored comparisons, unmatched IDs and per-dimension scores. Never substitute a zero for a missing judgment. For instrumented layout add the following steps with local Chrome and Node.js 20+.

```sh
npm install --no-save --no-package-lock playwright@1.62.1
python3 scripts/evaluate.py batch.jsonl --prepare prepared.json
node scripts/layout.cjs prepared.json layout.json
python3 scripts/evaluate.py batch.jsonl --reviews reviews.json --layout layout.json --json full.json --html full.html
```

Prepared HTML contains report text. Keep it local. The renderer uses a fresh offline browser context with scripts disabled, images replaced and raw tags escaped. It measures page overflow at 390 and 1200 CSS pixels and compares a scrolling preformatted block. Use the actual product renderer to judge visual quality before shipping.

## Calibration caveat

In the [public pilot](../benchmark/README.md), readability comparisons disagreed with expert order in every decisive pair. Treat this dimension as a prompt for human review. Check navigation, density, clarity of tables and evidence findability independently. Do not use this automated preference for ranking or release gates. Keep the other dimensions exploratory until tested on held-out tasks.
