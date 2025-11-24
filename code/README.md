# Cloned Repositories

## Repo 1: openai/human-eval
- URL: https://github.com/openai/human-eval
- Purpose: Baseline evaluation framework for code generation models (HumanEval benchmark).
- Location: code/human-eval/
- Key files: `human_eval/data.py`, `human_eval/evaluation.py`, `human_eval/eval_execution.py`, `requirements.txt`
- Notes: Provides simple execution-based pass@k metrics; can be extended with additional tests.

## Repo 2: evalplus/evalplus
- URL: https://github.com/evalplus/evalplus
- Purpose: Extension of HumanEval/MBPP with amplified test coverage and robust evaluation scripts.
- Location: code/evalplus/
- Key files: `evalplus/eval.py`, `evalplus/data.py`, `evalplus/scripts/evalplus.py`, `requirements.txt`
- Notes: Adds augmented tests that better assess functional correctness, aligning with the hypothesis about coverage vs. efficiency.
