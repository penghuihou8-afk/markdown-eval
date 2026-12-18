# Contributing

Provide a public case ID or a small synthetic fixture for bugs. Describe expected behavior, actual output and the runtime. Do not include private reports or credentials.

Run `python3 -B -m unittest` after installing requirements.txt. Keep regressions in test_evaluate.py or test_skill.py. Check lab.html filters and the separate comparison viewer when changing either UI.

For changes to the rubric, record the new version, keep the original judgments intact and evaluate on held-out prompts. Record all exclusions, ties and missing scores. Do not tune on expert labels and report the same tasks as an independent test.
