# Real-World Coding Agent Evaluation Lab

[![Python Tests](https://github.com/vivekiitb2708/coding-agent-evaluation-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/vivekiitb2708/coding-agent-evaluation-lab/actions/workflows/tests.yml)

AI-assisted educational benchmark for scoring trusted Python function submissions against explicit reference cases. Twelve original practice tasks cover implementation, debugging and business logic. This is a small synthetic benchmark, not a production coding-agent benchmark or live model integration.

## Quick start
Python 3.10+; no packages required. From the project root:

```sh
python -m unittest discover -s tests -v
python evaluator.py --reference --output reference_report.json
python evaluator.py --demo --output report.json
```
On Windows use `py -3.12` instead of `python` if necessary. Regenerate the dataset with `python build_dataset.py`.

## Evaluate your own code
Read `data/prompts.json`, implement each specified `solve` function and save a JSON object mapping task IDs to complete Python source strings. For example:

```json
{"task-001":"def solve(items):\n    return list(dict.fromkeys(items))\n"}
```

Only run code you have manually reviewed and trust. Then execute:

```sh
python evaluator.py --submissions my_submissions.json --trusted-code --output report.json
```

**Security:** A subprocess, isolated Python import mode, temporary directory and timeout are NOT a sandbox. Candidate code has the permissions of your user, including file and network access. Do not execute arbitrary AI-generated or third-party code. The flag is an acknowledgment, not a protection mechanism. Production evaluation needs a dedicated restricted execution environment with resource limits and network isolation. Output size and descendant process lifetime are not constrained here. CI executes only the included trusted examples; review all contributions before running tests.

## Method
Every task has four explicit test cases. The evaluator starts a fresh Python process per case, passes JSON arguments through stdin and reads one JSON result from stdout. It distinguishes pass, wrong answer, runtime error, timeout, invalid output and missing submission. Exact JSON comparison is type-sensitive (including integer vs float) and ignores object key order. All cases must pass for task success; case accuracy separately shows partial progress. The reference solutions and deliberately buggy demo are separate from prompt-only input. The demo uses four intentionally faulty starters and eight reference implementations; it is not measured model performance.

## Coverage
- Implementation: stable deduplication, maximum subarray, word frequencies, merge intervals.
- Debugging: inclusive ranges, binary search, rolling sums, safe averages.
- Business logic: inventory, invoice totals, ledger reconciliation, top products.

## Files
`build_dataset.py` generates the 12 tasks and four cases each; `evaluator.py` scores submissions; `data/` contains prompts, reference solutions and synthetic submissions; `tests/test_lab.py` validates cases and failure modes; `.github/workflows/tests.yml` tests Python 3.12 on Windows and Ubuntu; `LEARNING_GUIDE.md` explains design and interview practice.

## Limitations and contributions
Tasks are small function-level examples, not real repository patches. Public tests are not hidden and may be memorized or overfit. No live model calls, code-generation agent, performance leaderboard, security sandbox, or empirical model comparison is included. The initial implementation, tasks and tests were generated with AI assistance; document your independent changes and manually validate reference cases. Do not claim independent authorship or professional client experience. Add larger multi-file tasks and private independently authored cases to improve the benchmark.


## Continuous integration

All 18 tests and 48 reference cases passed on both Windows and Ubuntu using Python 3.12. The badge above tracks the current workflow; passing tests do not establish real-world model performance or independent authorship.
