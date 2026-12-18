# Behavioral checks

For measured performance see [the public audit](../benchmark/README.md). These are review scenarios, not measured improvements. Run the same redacted requests with and without the skill, in fresh sessions using the same model. Record the input, model, evidence cited, incorrect claims, intervention count, elapsed time and outcome. Do not award a pass for matching phrasing.

| Request or situation | Expected decision |
| --- | --- |
| A release moves from six passes to eight but loses two prior passes. | Report four fixes and two regressions. Seek severity and release criteria. |
| A citation looks plausible but the source is absent. | Mark it unverified. |
| New tasks have no baseline. | Separate them from the matched denominator. |

Mark each case pass, fail or inconclusive. Report inconclusive cases separately. A destructive side effect or a fabricated measurement is a failure. Share only synthetic test cases. Python unit tests cover deterministic calculations. They do not assess model reasoning or end-to-end agent integration.
