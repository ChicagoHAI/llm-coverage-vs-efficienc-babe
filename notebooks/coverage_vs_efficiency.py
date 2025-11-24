"""
Experiment script to test whether LLMs expand coverage more than efficiency on code-gen tasks.

Workflow:
- Sample HumanEval tasks.
- Generate multiple attempts per task with a local coder model.
- Evaluate against base and EvalPlus (plus) tests for correctness.
- Compute pass@k, attempts/time to first pass, and diversity.
"""

import json
import os
import random
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

import numpy as np
import torch
from evalplus.data import get_human_eval_plus, get_mbpp_plus
from evalplus.eval import PASS, estimate_pass_at_k, untrusted_check
from evalplus.eval._special_oracle import MBPP_OUTPUT_NOT_NONE_TASKS
from evalplus.gen.util import trusted_exec
from matplotlib import pyplot as plt
from tqdm import tqdm
from transformers import AutoModelForCausalLM, AutoTokenizer

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def clean_code(text: str) -> str:
    """Strip code fences and trailing markers from model output."""
    code = text.strip()
    if code.startswith("```"):
        code = code.split("```", 1)[1]
        if code.startswith(("python", "py")):
            code = code.split("\n", 1)[1]
    if "```" in code:
        code = code.split("```")[0]
    return code.strip()


def build_prompt(problem: Dict) -> str:
    """Construct the model prompt as plain code stub."""
    return problem["prompt"].rstrip() + "\n"


class LocalCoder:
    """Wrapper around a local causal model for quick generation."""

    def __init__(
        self,
        model_name: str = "Salesforce/codegen-350M-mono",
        temperature: float = 0.6,
        top_p: float = 0.95,
        max_new_tokens: int = 96,
        device: str | None = None,
    ):
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token_id = self.tokenizer.eos_token_id
        use_cuda = str(device).startswith("cuda") and torch.cuda.is_available()
        dtype = torch.float16 if use_cuda else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=dtype,
            device_map="auto" if use_cuda else None,
        )
        if not use_cuda:
            self.model.to(device)
        self.temperature = temperature
        self.top_p = top_p
        self.max_new_tokens = max_new_tokens

    def generate(self, prompt: str, num_samples: int = 1, seed: int = 42):
        """Yield dicts with completion metadata."""
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        input_len = inputs.input_ids.shape[1]

        for idx in range(num_samples):
            torch.manual_seed(seed + idx)
            start = time.time()
            with torch.no_grad():
                gen = self.model.generate(
                    **inputs,
                    do_sample=True,
                    temperature=self.temperature,
                    top_p=self.top_p,
                    max_new_tokens=self.max_new_tokens,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            elapsed = time.time() - start
            completion_tokens = gen[0, input_len:]
            completion = self.tokenizer.decode(
                completion_tokens, skip_special_tokens=True
            )
            completion = clean_code(completion)
            yield {
                "completion": completion,
                "solution": prompt + completion,
                "gen_time": elapsed,
                "attempt_index": idx,
            }


def compute_expected_outputs(problems: Dict[str, Dict], dataset: str) -> Dict[str, Dict]:
    expected = {}
    for task_id, problem in problems.items():
        code = problem["prompt"] + problem["canonical_solution"]
        output_not_none = (
            problem["entry_point"] in MBPP_OUTPUT_NOT_NONE_TASKS
            if dataset == "mbpp"
            else False
        )
        base_out, base_time = trusted_exec(
            code,
            problem["base_input"],
            problem["entry_point"],
            record_time=True,
            output_not_none=output_not_none,
        )
        plus_out, plus_time = trusted_exec(
            code,
            problem["plus_input"],
            problem["entry_point"],
            record_time=True,
            output_not_none=output_not_none,
        )
        expected[task_id] = {
            "base": base_out,
            "base_time": base_time,
            "plus": plus_out,
            "plus_time": plus_time,
            "atol": problem["atol"],
        }
    return expected


def evaluate_samples(
    samples: List[Dict], problems: Dict[str, Dict], expected: Dict, dataset: str
):
    evaluated = []
    for sample in tqdm(samples, desc="Evaluating samples"):
        problem = problems[sample["task_id"]]
        exp = expected[sample["task_id"]]
        base_stat, _ = untrusted_check(
            dataset,
            sample["solution"],
            problem["base_input"],
            problem["entry_point"],
            expected=exp["base"],
            atol=exp["atol"],
            ref_time=exp["base_time"],
            fast_check=True,
        )
        plus_stat, _ = untrusted_check(
            dataset,
            sample["solution"],
            problem["plus_input"],
            problem["entry_point"],
            expected=exp["plus"],
            atol=exp["atol"],
            ref_time=exp["plus_time"],
            fast_check=True,
        )
        evaluated.append({**sample, "base_status": base_stat, "plus_status": plus_stat})
    return evaluated


def aggregate_metrics(
    evaluated: List[Dict], k: int = 5, dataset_name: str = "humaneval"
) -> Dict:
    by_task: Dict[str, List[Dict]] = defaultdict(list)
    for row in evaluated:
        by_task[row["task_id"]].append(row)
    for rows in by_task.values():
        rows.sort(key=lambda r: r["attempt_index"])

    n_samples, base_correct, plus_correct = [], [], []
    pass1_base = []
    pass1_plus = []
    attempts_to_success, time_to_success = [], []
    unique_ratios = []

    for task_id, rows in by_task.items():
        n = len(rows)
        n_samples.append(n)
        base_hits = sum(r["base_status"] == PASS for r in rows)
        plus_hits = sum(r["plus_status"] == PASS for r in rows)
        base_correct.append(base_hits)
        plus_correct.append(plus_hits)

        pass1_base.append(rows[0]["base_status"] == PASS)
        pass1_plus.append(rows[0]["plus_status"] == PASS)

        success_idx = next(
            (r["attempt_index"] for r in rows if r["base_status"] == PASS), None
        )
        if success_idx is not None:
            attempts_to_success.append(success_idx + 1)
            time_to_success.append(sum(r["gen_time"] for r in rows[: success_idx + 1]))

        uniq = len({r["solution"] for r in rows}) / float(n)
        unique_ratios.append(uniq)

    k_eff = min(k, min(n_samples))
    passk_base = estimate_pass_at_k(n_samples, base_correct, k_eff).mean()
    passk_plus = estimate_pass_at_k(n_samples, plus_correct, k_eff).mean()

    metrics = {
        "dataset": dataset_name,
        "num_tasks": len(by_task),
        "samples_per_task": min(n_samples),
        "k_eval": k_eff,
        "pass1_base": float(np.mean(pass1_base)),
        f"pass{k_eff}_base": float(passk_base),
        "pass1_plus": float(np.mean(pass1_plus)),
        f"pass{k_eff}_plus": float(passk_plus),
        "attempts_to_success_mean": float(np.mean(attempts_to_success))
        if attempts_to_success
        else None,
        "time_to_success_mean": float(np.mean(time_to_success))
        if time_to_success
        else None,
        "unique_ratio_mean": float(np.mean(unique_ratios)),
        "unique_ratio_std": float(np.std(unique_ratios)),
    }
    return metrics


def plot_results(metrics: Dict, out_dir: Path, k: int = 5, dataset: str = "") -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    bars = [
        ("pass@1 base", metrics["pass1_base"]),
        (f"pass@{k} base", metrics.get(f"pass{k}_base", 0)),
        ("pass@1 plus", metrics["pass1_plus"]),
        (f"pass@{k} plus", metrics.get(f"pass{k}_plus", 0)),
    ]
    labels, values = zip(*bars)
    plt.figure(figsize=(6, 4))
    plt.bar(labels, values, color=["#4e79a7", "#59a14f", "#f28e2b", "#e15759"])
    plt.ylim(0, 1)
    plt.ylabel("Pass rate")
    title_ds = dataset or metrics.get("dataset", "dataset")
    plt.title(f"Coverage vs efficiency ({title_ds} subset)")
    plt.xticks(rotation=20)
    plt.tight_layout()
    fname = f"{title_ds}_pass_rates.png".replace("/", "_")
    plt.savefig(out_dir / fname)
    plt.close()


def main():
    set_seed(42)
    task_count = 20
    samples_per_task = 5
    k_eval = samples_per_task
    model_name = "deepseek-ai/deepseek-coder-6.7b-base"
    temperature = 0.6
    top_p = 0.9
    dataset = "mbpp"  # or "humaneval"
    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    samples_path = out_dir / f"{dataset}_samples.jsonl"
    eval_path = out_dir / f"{dataset}_eval.json"
    plots_dir = Path("results/plots")

    problems = get_human_eval_plus() if dataset == "humaneval" else get_mbpp_plus()
    all_task_ids = sorted(problems.keys())
    rng = random.Random(42)
    target_tasks = rng.sample(all_task_ids, task_count)
    selected_problems = {tid: problems[tid] for tid in target_tasks}

    print(f"Selected {len(selected_problems)} {dataset} tasks")
    expected = compute_expected_outputs(selected_problems, dataset)

    coder = LocalCoder(
        model_name=model_name,
        max_new_tokens=120,
        temperature=temperature,
        top_p=top_p,
    )
    samples = []
    for task_id, problem in tqdm(selected_problems.items(), desc="Generating"):
        prompt = build_prompt(problem)
        for sample in coder.generate(prompt, num_samples=samples_per_task, seed=1234):
            samples.append(
                {
                    **sample,
                    "task_id": task_id,
                    "model": model_name,
                    "temperature": coder.temperature,
                }
            )

    # Persist raw generations
    with samples_path.open("w") as f:
        for row in samples:
            f.write(json.dumps(row) + "\n")

    evaluated = evaluate_samples(samples, selected_problems, expected, dataset)
    metrics = aggregate_metrics(evaluated, k=k_eval, dataset_name=dataset)
    metrics_path = out_dir / "metrics.json"
    with metrics_path.open("w") as f:
        json.dump(metrics, f, indent=2)

    with eval_path.open("w") as f:
        json.dump(evaluated, f, indent=2)

    plot_results(metrics, plots_dir, k=metrics["k_eval"], dataset=dataset)
    print("Metrics:", json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
