## Resources Catalog

### Summary
Catalog of gathered resources (papers, datasets, and code) relevant to studying whether LLMs raise coverage more than efficiency.

### Papers
Total papers downloaded: 5

| Title | Authors | Year | File | Key Info |
|-------|---------|------|------|----------|
| Practices and Challenges of Using GitHub Copilot | Zhang et al. | 2023 | papers/2303.08733_practices_github_copilot.pdf | Community study of benefits/limitations; coverage emphasis |
| GitHub Copilot: the perfect Code compLeeter? | Siroš et al. | 2024 | papers/2406.11326_copilot_leetcode_efficiency.pdf | LeetCode benchmark, multi-language correctness/efficiency |
| Experience with GitHub Copilot for Developer Productivity at Zoominfo | Bakal et al. | 2025 | papers/2501.13282_copilot_enterprise_productivity.pdf | Enterprise rollout; acceptance and satisfaction metrics |
| Tutor CoPilot: A Human-AI Approach for Scaling Real-Time Expertise | Wang et al. | 2024 | papers/2410.03017_tutor_copilot_rct.pdf | RCT in tutoring; improves strategy coverage and outcomes |
| Survey Insights on M365 Copilot Adoption | Bano et al. | 2024 | papers/2412.16162_m365_copilot_survey.pdf | Org survey; mixed efficiency, broader task adoption |

See papers/README.md for details.

### Datasets
Total datasets downloaded: 2

| Name | Source | Size | Task | Location | Notes |
|------|--------|------|------|----------|-------|
| HumanEval | OpenAI / GitHub | 164 tasks, ~0.5MB | Code generation eval | datasets/humaneval/ | Includes sample and full JSONL; unit tests per task |
| MBPP | Google Research | 974 tasks, ~0.5MB | Code generation eval | datasets/mbpp/ | Crowd-sourced problems with reference code; samples saved |

See datasets/README.md for detailed instructions and samples.

### Code Repositories
Total repositories cloned: 2

| Name | URL | Purpose | Location | Notes |
|------|-----|---------|----------|-------|
| human-eval | https://github.com/openai/human-eval | Baseline evaluation for code-gen (pass@k) | code/human-eval/ | Simple execution-based metrics |
| evalplus | https://github.com/evalplus/evalplus | Augmented tests for HumanEval/MBPP | code/evalplus/ | Higher-coverage evaluation aligning with hypothesis |

See code/README.md for usage pointers.

### Resource Gathering Notes

- **Search Strategy**: Queried arXiv for “GitHub Copilot” and productivity/adoption papers; prioritized 2023–2025 empirical/benchmark studies with public PDFs. Selected open coding benchmarks (HumanEval, MBPP) to measure coverage; cloned canonical evaluation repos and coverage-focused extensions.
- **Selection Criteria**: Empirical evidence on LLM-assisted productivity/adoption; benchmarks enabling measurement of exploration breadth; repos directly supporting code-generation evaluation.
- **Challenges Encountered**: Many productivity results are proprietary; limited open datasets of real interaction logs—mitigated by choosing open benchmarks with expanded tests.
- **Gaps and Workarounds**: No public interaction-log datasets; recommend logging attempts in future experiments and using EvalPlus to approximate coverage pressure.

### Recommendations for Experiment Design
1. **Primary dataset(s)**: HumanEval and MBPP with EvalPlus augmented tests to stress coverage beyond baseline pass@k.
2. **Baseline methods**: HumanEval/MBPP standard evaluation; single-shot vs. multi-attempt LLM prompting to isolate coverage effects.
3. **Evaluation metrics**: pass@k, number of attempts to success, uniqueness/diversity of generated programs, runtime/memory where applicable.
4. **Code to adapt/reuse**: Start with `code/human-eval` for baseline, then swap in `code/evalplus` to measure robustness and coverage.
