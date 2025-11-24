## Research Question
Do large language models primarily expand coverage of possible solutions rather than materially increasing efficiency or output quality when tackling coding tasks, as evidenced by more attempts and higher pass@k with modest time-to-solution gains?

## Background and Motivation
Prior field studies (Copilot usage, enterprise rollouts, tutoring RCTs) show users value breadth of suggestions and unblockers more than raw speed. Benchmarks like HumanEval/MBPP are standard for measuring code-generation correctness, while EvalPlus augments tests to stress robustness—ideal for probing coverage. We need an empirical setup that isolates exploration breadth (multiple attempts, augmented tests) from efficiency (wall-clock, attempts-to-success) using real LLM APIs.

## Hypothesis Decomposition
- H1 (Coverage): Allowing multiple LLM attempts (higher k) significantly increases success rates (pass@k) relative to single-shot (pass@1).
- H2 (Sensitivity): Solutions that pass the original tests will fail more on augmented tests (EvalPlus), indicating coverage gaps; multi-attempts mitigate the drop.
- H3 (Efficiency): Wall-clock time-to-first-correct and attempts-to-success do not improve proportionally with coverage gains; efficiency gains are small.
- Independent variables: number of attempts (k ∈ {1,5}), test suite strictness (HumanEval vs EvalPlus), temperature.
- Dependent variables: pass@k, attempts-to-first-pass, runtime per solved task, proportion of unique solutions.
- Success criteria: Observe substantial pass@k lift with limited efficiency improvement; augmented tests expose fragility that coverage partially offsets.

## Proposed Methodology

### Approach
Use GPT-4.1 (OpenAI-compatible via OpenRouter) to generate code for subsets of HumanEval and MBPP. Compare single-shot vs multi-sample (k=5) generations. Evaluate with both standard and EvalPlus-augmented tests to measure robustness. Log per-attempt latency to assess efficiency.

### Experimental Steps
1. **Data prep**: Load HumanEval and MBPP JSONL; sample ~30 tasks each (random seed) to control cost; extract prompts/tests.
2. **Prompting**: Standard HumanEval/MBPP code-generation prompts; temperature 0.2 for stability. Generate k=1 and k=5 attempts per task.
3. **Logging**: Record request timestamps, completion times, and raw code for diversity hashing.
4. **Evaluation (baseline tests)**: Run provided tests to compute pass@1 and pass@5 via execution harness.
5. **Evaluation (EvalPlus)**: Re-evaluate the same generations against augmented tests to quantify robustness drop and coverage recovery from k>1.
6. **Metrics**: pass@k, attempts-to-first-pass, time-to-first-pass, unique solution count per task (hash of normalized code).
7. **Statistical analysis**: Paired comparisons between k=1 vs k=5; bootstrap CIs for pass rates; paired t-test or Wilcoxon on time-to-first-pass where applicable.
8. **Sensitivity checks**: Small temperature variation (0.0 vs 0.2 on a mini subset if time permits) to see diversity impact.
9. **Error analysis**: Inspect failing cases on EvalPlus to categorize brittleness vs logic gaps.

### Baselines
- pass@1 on standard tests (single attempt) as minimal baseline.
- Canonical solutions (reference) to validate harness.
- EvalPlus drop from standard tests as robustness baseline.

### Evaluation Metrics
- `pass@k` (k=1,5) on standard and EvalPlus tests.
- `Δcoverage`: pass@5 − pass@1.
- `time_to_first_pass` (seconds) and `attempts_to_success`.
- `uniqueness_ratio`: unique generations / total generations per task.

### Statistical Analysis Plan
- 95% bootstrap CIs for pass rates and deltas.
- Paired t-test or Wilcoxon for attempts/time between k=1 and k=5 (task-level).
- Report effect sizes (Cohen’s d) for pass@k deltas where applicable.
- Hypothesis rejection if no significant pass@k lift or if efficiency improves proportionally.

## Expected Outcomes
- Anticipate sizable pass@k increase and reduced EvalPlus drop when allowing multiple attempts, evidencing coverage gains.
- Expect modest or negative efficiency change (more wall-clock/attempts to reach success), supporting “coverage > efficiency.”

## Timeline and Milestones
- 0:30 Planning (complete this doc, dataset review).
- 0:20 Environment setup and harness wiring.
- 1:00 Generation runs (k=1, k=5) on sampled tasks.
- 0:30 Evaluation and analysis.
- 0:20 Reporting (REPORT.md, README.md).

## Potential Challenges
- API variability/latency; mitigate with retries and logging.
- Execution sandbox flakiness; mitigate with timeouts and subset size control.
- Cost/time constraints; limit to ~60 tasks total and capped attempts.
- EvalPlus compatibility; fall back to base tests if integration issues, documenting deviations.

## Success Criteria
- Completed runs with real GPT-4.1 outputs.
- Evidence that pass@k lift outweighs efficiency gains; robustness gap shown by EvalPlus drop.
- Reproducible scripts/notebooks with logged seeds/configs and documented limitations.
