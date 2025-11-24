## Literature Review

### Research Area Overview
Empirical studies on human–AI collaboration with LLM copilots across software engineering and productivity tasks show that LLMs broaden the space of attempted solutions (more suggestions, alternative strategies, greater task coverage) but yield mixed efficiency gains. Coverage increases are most visible for novices and long-tail tasks, with quality floor improvements when users can select or edit outputs; efficiency benefits depend heavily on integration, domain, and suggestion acceptance rates.

### Key Papers

#### Practices and Challenges of Using GitHub Copilot (Zhang et al., 2023, arXiv:2303.08733)
- **Key Contribution**: Qualitative synthesis of 824 community posts on Copilot usage.
- **Methodology**: Manual coding of Stack Overflow and GitHub Discussions to extract benefits/limitations.
- **Datasets Used**: Discussion corpora (Stack Overflow, GitHub Discussions).
- **Results**: Benefits center on idea generation and boilerplate drafting; main issues are integration complexity, hallucinations, and mismatched context. Efficiency claims are anecdotal; reliance on multiple suggestions indicates coverage boost more than time savings.
- **Code Available**: No.
- **Relevance to Our Research**: Highlights how users exploit AI to explore alternative approaches while retaining manual vetting, aligning with the “coverage > efficiency” hypothesis.

#### GitHub Copilot: the perfect Code compLeeter? (Siroš et al., 2024, arXiv:2406.11326)
- **Key Contribution**: Automated LeetCode benchmark of Copilot across 1,760 problems and four languages.
- **Methodology**: Systematic prompting and submission of Copilot outputs; measure correctness and runtime vs. LeetCode statistics.
- **Datasets Used**: LeetCode problem set (multi-language evaluations).
- **Results**: Copilot solved most tasks but performance varied by language; top-ranked suggestions not always best. Efficiency (time/memory) sometimes better than average humans, but reliability requires trying multiple candidates—evidence of breadth rather than consistent speed.
- **Code Available**: GitHub: https://github.com/IljaSir/CopilotSolverForLeetCode
- **Relevance**: Shows that multiple generations improve success, underscoring coverage effects; efficiency gains are conditional.

#### Experience with GitHub Copilot for Developer Productivity at Zoominfo (Bakal et al., 2025, arXiv:2501.13282)
- **Key Contribution**: Enterprise-scale deployment study with 400 developers.
- **Methodology**: Multi-phase rollout combining telemetry (suggestion acceptance) and satisfaction surveys.
- **Datasets Used**: Internal usage logs and survey data.
- **Results**: ~33% suggestion acceptance, ~20% LOC acceptance; high satisfaction (72%) but modest direct speed gains. Users cited value in unblocking and alternative snippets more than raw throughput.
- **Code Available**: No.
- **Relevance**: Provides organizational evidence that LLMs raise lower-bound quality/unblockers rather than guaranteeing efficiency gains.

#### Tutor CoPilot: A Human-AI Approach for Scaling Real-Time Expertise (Wang et al., 2024, arXiv:2410.03017)
- **Key Contribution**: RCT of AI guidance for 900 tutors and 1,800 students.
- **Methodology**: Randomized controlled trial with classifier-based analysis of 550k messages.
- **Datasets Used**: Tutoring chat logs; mastery outcomes.
- **Results**: +4 pp mastery overall, +9 pp for lower-rated tutors; AI increased use of high-quality strategies. Benefits largest where baseline performance was weaker, indicating uplift of quality floor and strategic diversity.
- **Code Available**: GitHub: https://github.com/rosewang2008/tutor-copilot/
- **Relevance**: Demonstrates coverage expansion of pedagogical strategies more than time savings, especially for less-skilled users.

#### Survey Insights on M365 Copilot Adoption (Bano et al., 2024, arXiv:2412.16162)
- **Key Contribution**: Pre/post surveys in a 300-license organizational trial.
- **Methodology**: Persona-based deployment; before/after surveys on productivity, efficiency, creativity, and ethics.
- **Datasets Used**: Survey responses and qualitative feedback.
- **Results**: Mixed outcomes—improvements for structured tasks (summaries, email drafts) but limited integration for complex workflows; heightened privacy concerns. Users tried more task types with AI even when efficiency unchanged.
- **Code Available**: No.
- **Relevance**: Shows breadth of task adoption and sensitivity to final choices, supporting the coverage hypothesis.

### Common Methodologies
- Discussion or survey mining (Zhang et al., Bano et al.) to capture perceived value and friction.
- Large-scale automated benchmarks (Siroš et al.) evaluating multiple suggestion candidates.
- Field/enterprise telemetry (Bakal et al.) capturing acceptance rates and usage breadth.
- Randomized controlled trials (Wang et al.) to measure outcome improvements and strategy diversity.

### Standard Baselines
- Human-only performance on coding benchmarks (LeetCode statistics, HumanEval/MBPP results from literature).
- Language-specific comparisons (Java/C++ vs. Python/Rust) to contextualize Copilot effectiveness.
- Non-AI tutoring practices and prior productivity baselines in enterprise settings.

### Evaluation Metrics
- pass@k / correctness on coding tasks; runtime/memory efficiency for generated programs.
- Suggestion acceptance rates (per suggestion and per LOC) and user satisfaction.
- Outcome deltas (e.g., mastery rate improvements) and strategy usage diversity from logs.
- Survey-based productivity/creativity self-reports and qualitative themes.

### Datasets in the Literature
- LeetCode problem set (Siroš et al.) for multi-language programming evaluation.
- Proprietary telemetry and survey datasets (Bakal et al., Bano et al.).
- Tutoring chat logs with outcome labels (Wang et al.).
- Open coding benchmarks like HumanEval/MBPP are commonly referenced for coverage testing in code-generation work.

### Gaps and Opportunities
- Limited controlled comparisons that isolate coverage (number/diversity of attempts) from efficiency (time-to-solution).
- Few open datasets capturing user–LLM interaction logs with timestamps and attempt counts.
- Need for augmented test suites (e.g., EvalPlus) to measure robustness/coverage of generated code.
- Underexplored metrics on exploration breadth (distinct solution strategies, variance across prompts) beyond pass@k.

### Recommendations for Our Experiment
- **Recommended datasets**: HumanEval and MBPP for controlled code-generation evaluation; pair with EvalPlus tests to stress coverage.
- **Recommended baselines**: Human-only reference solutions; vanilla HumanEval/MBPP vs. EvalPlus-augmented tests to see coverage gains; language-wise comparisons.
- **Recommended metrics**: pass@k, number of unique solutions tried per task, time-to-first-correct, and robustness against expanded tests; acceptance/selection rates if logging interaction.
- **Methodological considerations**: Log all model attempts to quantify exploration; include tasks with varying complexity; compare single-shot vs. multi-attempt strategies to test the hypothesis that LLMs mainly raise coverage rather than speed.
