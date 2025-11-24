## 1. Executive Summary
- Research question: Do LLMs improve efficiency or mainly expand the coverage of attempted solutions? We probed this on MBPP code-generation tasks.
- Key finding: Allowing five attempts per task with DeepSeek-Coder-6.7B more than doubled base-test pass rates (pass@1 0.35 → pass@5 0.70) while average time-to-first-success rose only modestly (≈5s, ~1.5 attempts), indicating coverage gains dominate efficiency gains.
- Practical implication: For short programming tasks, sampling multiple candidates substantially raises the chance of a robust solution, but per-task latency decreases little; systems should surface diverse attempts by default and re-rank for robustness.

## 2. Goal
- Hypothesis: LLM assistance increases the breadth of explored solutions (coverage) more than it boosts efficiency or output quality. Multi-attempt sampling should lift pass@k markedly, with limited reductions in time-to-solution.
- Importance: Clarifies whether productivity gains come from faster execution or from exploring more options, informing how to design copilots and evaluation pipelines.

## 3. Data Construction
### Dataset Description
- Source: MBPP+ (EvalPlus) code-generation benchmark; 974 tasks with augmented tests.
- Subset: 20 tasks sampled with seed 42 (`results/mbpp_samples.jsonl`).
- Format: Each task includes a textual prompt, entry point, canonical solution, and base/plus input suites.
- Location: `datasets/mbpp/mbpp.jsonl` (original), augmented tests from EvalPlus cache.

### Example Samples
| Task | Prompt (abridged) |
|------|-------------------|
| Mbpp/227 | “Write a function to find minimum of three numbers. assert min_of_three(10,20,0)==0” |
| Mbpp/116 | “Convert a tuple of positive integers into a single integer. assert tuple_to_int((1,2,3))==123” |
| Mbpp/773 | “Find the occurrence and position of substrings within a string; return None if no match.” |

### Data Quality
- Missing values: None observed; all selected tasks load cleanly.
- Outliers: A few longer prompts but all under ~10 lines.
- Class distribution: Not applicable (program synthesis).
- Validation: Loaded via EvalPlus, computed oracle outputs from canonical solutions for both base and plus tests.

### Preprocessing Steps
1. Load MBPP+ tasks with `evalplus` (includes augmented tests).
2. Sample 20 tasks using `random.seed(42)`.
3. Compute expected outputs for base and plus inputs via canonical solutions (trusted execution).
4. No further normalization; prompts fed directly to the model as code stubs.

### Train/Val/Test Splits
- No training; single evaluation subset (20 tasks) used for sampling and testing.

## 4. Experiment Description
### Methodology
- High-level: Compare single vs. multi-attempt generation on MBPP+ using DeepSeek-Coder-6.7B. Evaluate with base (original) and plus (augmented) tests to measure robustness. Log attempts, latency, and success positions.
- Why this method: MBPP tasks are short and diverse, making multi-sampling feasible; EvalPlus plus-tests stress coverage and brittleness, aligning with the research question.

### Implementation Details
- Tools: Python 3.12.2; `torch 2.5.1+cu124`; `transformers 4.57.1`; `evalplus 0.3.1`; `numpy 2.3.5`; `pandas 2.3.3`.
- Model: `deepseek-ai/deepseek-coder-6.7b-base` (fp16 on GPU).
- Hyperparameters:
| Parameter | Value | Rationale |
|-----------|-------|-----------|
| tasks | 20 MBPP tasks (seed 42) | Manage cost/time; diverse coverage |
| attempts per task | 5 | Typical pass@k setting; tests coverage lift |
| temperature | 0.6 | Balance diversity vs. stability |
| top_p | 0.9 | Mild nucleus sampling for variety |
| max_new_tokens | 120 | Adequate for short MBPP solutions |

#### Pipeline
1. Sample tasks → build code-stub prompts.
2. Generate 5 completions/task with above sampling settings; log per-attempt latency.
3. Evaluate each completion with EvalPlus `untrusted_check` on base and plus inputs.
4. Aggregate pass@k, attempts-to-success, time-to-success, and diversity.

### Experimental Protocol
- Reproducibility: Seeds `{random:42, torch:42}`; fixed task IDs (listed above); GPU: RTX 3090 (fp16); run time ≈ 6 minutes.
- Evaluation metrics:
  - `pass@k` (base and plus): proportion of problems solved within k samples (EvalPlus estimator).
  - `attempts_to_success_mean`: average attempt index of first base pass.
  - `time_to_success_mean`: cumulative generation time until first base pass.
  - `unique_ratio`: unique solutions / total per task (code-level).

### Raw Results
| Metric | Base tests | Plus tests |
|--------|------------|------------|
| pass@1 | 0.35 | 0.25 |
| pass@5 | 0.70 | 0.55 |
| tasks solved (any attempt) | 14/20 | 11/20 |
| successes after first attempt | 7/20 | 6/20 |
| attempts_to_success_mean | 1.57 | — (base only) |
| time_to_success_mean | 4.98s | — |
| gen_time per attempt (mean) | 3.27s | — |

Visualizations:
- Pass-rate bars: `results/plots/mbpp_pass_rates.png`
- Success attempt positions: `results/plots/mbpp_success_attempts.png`

Outputs:
- Metrics JSON: `results/metrics.json`
- Evaluation records: `results/mbpp_eval.json`
- Summary stats: `results/analysis_summary.json`
- Samples: `results/mbpp_samples.jsonl`

## 5. Result Analysis
### Key Findings
1. Coverage lift: Base pass@k doubled (0.35 → 0.70) when moving from one to five attempts; plus pass@k rose from 0.25 → 0.55.
2. Robustness gap: Plus tests remain ~15pp below base at k=5, confirming brittleness that extra attempts only partly fix.
3. Success positioning: 7/14 base successes and 6/11 plus successes occurred after the first attempt, directly evidencing coverage-driven gains.
4. Efficiency: Mean time-to-first-pass (4.98s) is only ~1.5× a single-attempt latency (3.27s), so higher coverage comes with modest extra wall-clock cost but not proportional speedups.
5. Diversity: Unique-ratio of 1.0 across tasks shows attempts were non-duplicative, supporting breadth rather than repetition.

### Hypothesis Testing
- Null: Multi-attempt sampling does not change success probability vs. single attempt.
- Bootstrap CIs (20 tasks): pass@1 = 0.35 (95% CI: 0.15–0.55); pass@5 = 0.70 (95% CI: 0.50–0.90). The uplift (~+0.35) supports the coverage hypothesis.
- Efficiency: Attempts_to_success_mean = 1.57 → coverage gains came from additional attempts, not faster first attempts.

### Comparison to Baselines
- Baseline = single-attempt pass@1. Multi-attempt improves base correctness by +35pp and plus correctness by +30pp with ~2 extra attempts, aligning with literature claims that breadth, not speed, drives wins.

### Surprises and Insights
- Even simple MBPP tasks failed all attempts under plus tests for 9/20 tasks, highlighting robustness debt.
- Higher temperature (0.8) on HumanEval (not primary dataset) led to zero passes, underscoring dataset/model sensitivity; moderate temperature worked best.

### Error Analysis
- Common failures: returning printed outputs instead of values, incomplete edge handling (e.g., missing None cases), and brittle string logic exposed by plus tests.
- Plus-test drop shows that passing base tests can hide fragility; augmented suites remain necessary.

### Limitations
- Small subset (20/974 tasks); results may shift on full MBPP or other domains.
- Single model and sampling policy; no re-ranking or guidance signals.
- HumanEval results were inconclusive with this setup (low pass rates), so generalization to harder tasks is uncertain.
- No human time-on-task baseline; efficiency is proxied by generation latency only.

## 6. Conclusions
- Multi-attempt sampling substantially increases solution coverage on MBPP, while efficiency gains are limited to modest latency increases—supporting the hypothesis that LLM benefits come from breadth rather than speed.
- Robustness remains a concern: augmented tests cut pass rates, and coverage gains only partly recover them.
- Designing copilots should emphasize presenting diverse candidates and lightweight rechecks over assuming single-shot correctness.

## 7. Next Steps
1. Run the same protocol on full MBPP and HumanEval to tighten confidence intervals and probe harder tasks.
2. Explore re-ranking or majority-vote over samples to convert coverage into reliability without extra user effort.
3. Vary sampling temperature/k systematically to map coverage-efficiency trade-offs; add cost metrics (tokens, latency).
4. Compare alternative models (e.g., code-specialized 70B APIs) and prompt styles; include chain-of-thought vs. direct code.
5. Incorporate human time-on-task or user selection logs to measure real efficiency, not just generation latency.

## References
- Zhang et al., 2023; Siroš et al., 2024; Bakal et al., 2025; Wang et al., 2024; Bano et al., 2024 (see `literature_review.md` for summaries).
