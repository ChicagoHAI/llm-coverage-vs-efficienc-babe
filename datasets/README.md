# Downloaded Datasets

Data files are stored locally in this directory but excluded from git. Use the instructions below to fetch or refresh the data.

## Dataset 1: HumanEval (OpenAI)

### Overview
- **Source**: https://github.com/openai/human-eval (arXiv benchmark for code synthesis)
- **Size**: 164 Python programming problems
- **Format**: JSONL with prompt, canonical solution, and unit tests
- **Task**: Code generation / synthesis
- **Splits**: Single evaluation set
- **License**: MIT (per repository)

### Download Instructions

**Direct download (used here):**
```bash
curl -L -o datasets/humaneval/HumanEval.jsonl.gz \
  https://raw.githubusercontent.com/openai/human-eval/master/data/HumanEval.jsonl.gz
gunzip -f datasets/humaneval/HumanEval.jsonl.gz
```

**Using HuggingFace (alternative):**
```python
from datasets import load_dataset
hf_ds = load_dataset("openai_humaneval")
hf_ds.save_to_disk("datasets/humaneval_hf")
```

### Loading the Dataset
```python
import json
with open("datasets/humaneval/HumanEval.jsonl") as f:
    records = [json.loads(line) for line in f]
```

### Sample Data
See `datasets/humaneval/samples.json` for the first five tasks (includes `task_id`, `prompt`, and `canonical_solution`).

### Notes
- Each record includes unit tests in the `test` field; extend with EvalPlus tests for higher coverage.

## Dataset 2: MBPP (Mostly Basic Programming Problems)

### Overview
- **Source**: https://github.com/google-research/google-research/tree/master/mbpp
- **Size**: 974 crowd-sourced Python tasks with solutions and tests
- **Format**: JSONL
- **Task**: Code generation / synthesis
- **Splits**: Unofficial; commonly 500 train / 474 eval
- **License**: Apache 2.0 (per repository)

### Download Instructions
```bash
curl -L -o datasets/mbpp/mbpp.jsonl \
  https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl
```

### Loading the Dataset
```python
import json
with open("datasets/mbpp/mbpp.jsonl") as f:
    rows = [json.loads(line) for line in f]
```

### Sample Data
See `datasets/mbpp/samples.json` for five example tasks with `text` (description) and `code` (reference solution).

### Notes
- Provides short, diverse tasks useful for measuring coverage/variety of generated code solutions.
