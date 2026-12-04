# Interview learning guide

## Walkthrough
1. Open data/prompts.json. Understand each function contract, including empty inputs, ties and boundary values.
2. Open build_dataset.py. Each case stores arguments and the expected JSON result. Independently calculate four answers before reading the reference code.
3. Open evaluator.py. run_case writes reviewed source and a wrapper in a temporary directory, launches the current Python interpreter, supplies JSON via stdin, checks return code and parses stdout. A timeout catches an infinite loop in the direct process; it is not a security sandbox.
4. evaluate groups results by task and category. Task success means all cases pass; case accuracy is passed cases divided by all cases, including missing submissions.
5. Run the tests and compare the reference report with the deliberately faulty demo. Investigate every failed case.

## Interview questions
- Why use a subprocess? Separate interpreter state per case and detect direct-process crashes/timeouts; not isolation from filesystem or network.
- Why compare JSON types? Python considers True == 1, but a specified integer response should not accept a boolean. Canonical serialization distinguishes them.
- Why have two accuracy metrics? A solution passing three of four cases is partially correct but not a fully solved task.
- How do you detect edge cases? Explicit cases such as all-negative arrays, empty inputs, equal bounds, touching intervals and ties.
- What is the difference between public and held-out tests? Public tests support reproducibility but can be overfit. Independent private cases measure generalization better.
- Did you evaluate an actual LLM? No; the demo uses reference and deliberately buggy code. Real model outputs must be independently collected, reviewed for safety and evaluated with recorded settings.
- Is the runner secure? No. A temporary folder and timeout do not restrict permissions. A production system requires hardened sandboxing and resource controls.
- What was your own contribution? Explain only work you actually completed and can demonstrate; the starter was AI-assisted.

## Independent exercises
- Fix all four buggy starter functions without viewing references; record before/after scores.
- Add a new task for merging transaction records by ID with duplicate handling; write six independently derived cases.
- Add tests for malformed JSON output, missing solve and invalid argument counts.
- Replace exact comparison for a new numerical task with documented tolerances, ensuring existing tasks retain their semantics.
- Design a private holdout set and an independently reviewed multi-file debugging task.
- Record date, changes, test results and limitations in a contributions log; commit your work separately.
