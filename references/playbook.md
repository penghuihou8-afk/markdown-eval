# Review rubric

## Build the contract before reading a winner

Create one row per instruction with its source, severity, pass condition and evidence needed. Blind the version labels when possible. Mark PASS, FAIL, UNKNOWN or N/A. Missing evidence is UNKNOWN. Reserve N/A for criteria outside this task. Keep unknowns visible in the summary. Avoid double-counting one defect under several headings.

| Dimension | Observable evidence | Common trap |
| --- | --- | --- |
| Instruction following | Compare requested language, format, audience and explicit exclusions | Extra polish can hide a missed instruction. |
| Completeness | Map each requested outcome to a section, table or file | A heading alone is not evidence of coverage. |
| Factual support | Match claims to the supplied source and its date | A plausible citation is unverified until checked. |
| Numerical consistency | Recompute totals, units, denominators, periods and percentage points | Two different populations can share a label. |
| Reasoning | Identify counterexamples and unsupported causal statements | Correlation does not identify a cause. |
| Usability | Can the intended reader take the specified action? | An attractive document can lack a decision or owner. |
| Readability | Look for undefined terms and repeated paragraphs | Personal taste is rarely a blocker. |
| Rendering | Preview the target renderer when available | Pipe tables and nested lists differ across implementations. |

## Severity examples

- Blocker: a required decision is absent, a total changes the recommendation, or a required link exposes no destination.
- Major: the reader needs a second source to understand a central claim, a table drops data or a necessary caveat is missing.
- Minor: a style inconsistency with no material effect on use.

Adjust severities to the task. Before scoring a batch, double-review a small mix of passes and failures. When two reviewers disagree on a blocker, record both judgments, clarify the rule and rescore both versions under the revised contract.

## Paired example

In ten matched tasks, four stayed good, four improved and two regressed. The net change is +20 percentage points, but two of the six prior passes broke. Sample those two first. If both failures concern an explicit deliverable, reject a blanket release recommendation even if average scores rose.

For a decision table include ID, before and after states, evidence location, severity, proposed repair, reviewer confidence and follow-up. Keep validation of facts separate from the structural CLI score. For large batches state how many documents received manual or semantic review.

## Input contract and calculation notes



- heading-jump checks level transitions starting from level 0. empty-link looks for parsed links and images with empty targets. open-fence checks delimiters. table-width checks body rows of recognized pipe tables. empty catches blank documents.
- missing-section checks each --require string against trimmed, case-insensitive heading source text, including inline markup. Repeat --ignore RULE to exclude an agreed style rule. Keep the rule set identical for both versions.
- Without an explicit blocking list, every enabled finding blocks structural pass. Positions are one-based block starts or affected table rows. Document-level findings have no line. Complex nested Markdown, unrecognized tables and renderer-specific extensions require manual review. Verify severe examples in the intended renderer.
- Use only paired documents for pass-rate changes. Delta in percentage points equals 100 × (fixed − regressed) / paired. List new and missing separately. No pairs means no delta. Inspect persistent failures for changed rule IDs.
