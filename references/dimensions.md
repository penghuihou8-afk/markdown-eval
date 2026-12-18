# Four dimensions · observation v0.1

| ID | Check | Evidence that matters |
| --- | --- | --- |
| D1 任务理解与目标对齐 | Did the artifact take up the actual goal, scope, explicit hard constraints and current delivery stage? | Map required fields, words, exclusions, output type and audience to locations. A plan need not contain a final deck. A plan that changes a mandatory verbatim quote can already violate the request. Assistant claims of approval do not establish user consent. |
| D2 内容准确性与依据忠实度 | Can numbers, units, assertions, quotes and source use be reconciled? | Recompute totals and match denominators and dates. Compare claims with readable sources. Missing references leave claims unverified. Confirm internal contradictions even when external truth is unknown. |
| D3 结构逻辑与可执行性 | Can a reader follow the inference or execute the plan? | Check steps, dependencies, missing inputs, boundaries, aggregation and acceptance. For a report test whether the argument supports the recommendation. Do not require a project timeline on every simple plan. |
| D4 Markdown 解析与渲染完整性 | Does the chosen renderer preserve meaning, hierarchy and relationships? | Compare source, parsed structure, rendered geometry and available screenshots. Check wide tables, lists, fences, links, formulas and raw markup. Confirm concrete losses or misassociation. A heading warning or aesthetic preference alone does not justify a deduction. Do not apply PDF pagination rules. |

**One cause, one primary deduction.** D1 concerns what is required, D3 how to deliver it. D2 concerns inconsistent facts or arithmetic, D3 missing reasoning or process. A lost cell due to parsing belongs to D4. Cite the other effects in impact. Use distinct root IDs for independent causes. Suspected export truncation stays in gaps until its cause is confirmed.

**Verification and scoring are independent.** full = checked within the stated scope, partial = some evidence was available, unknown = insufficient evidence to judge, skip = no review conducted. The last two have null scores. A strictly limited review may retain comments or confirmed issues while withholding a score with a reason. No issue means no confirmed problem in the observed scope. A partial 5 is possible. Do not invent a coverage ceiling.

**Severity.** 轻微 (0.5) is a small local impediment, 一般 (1) is a material but repairable gap, 严重 (3) undermines a core requirement, 致命 (4) makes the main deliverable unusable. Anchor severity in actual impact. Apply the separate bottom-line cap only when a stated threshold is met with confirmed evidence. Record that root and rationale. Never infer it just because a single dimension scores 2.

Per dimension subtract min(2, 0.5 × minor count) + min(3, ordinary count) + 3 × severe count + 4 × fatal count from 5, with floor 1. Compute an observation only if all four scores are available. Preserve the uncapped mean. If a bottom-line gate is confirmed, the capped result is min(mean, 2). Round only for display. The report's batch average uses unrounded observations, not post-cap results. No automatic pass threshold.

For batch rule reviews, mark 保留, 调整 or 待定 only when a finding and case evidence are available. A missing counterexample cannot establish sensitivity. State which uncertain cases need extra evidence. A sample with no observed issues and incomplete evidence does not establish task success.
