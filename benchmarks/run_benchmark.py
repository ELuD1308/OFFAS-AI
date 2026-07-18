"""Local benchmark harness — measures the same signals ADTC scores on:

    Sperf = 100 * (TPS_actual / TPS_max)          [TPS_REFERENCE = 15.0]
    Seff  = 100 * ((7GB - Peak RAM) / 7GB)         [Peak RAM budget = 7GB]

This is a *local* sanity check before submitting to the official ADTC
model profiler — numbers here are indicative, not the official score.

Usage:
    python -m benchmarks.run_benchmark --prompts benchmarks/sample_prompts.txt
"""

import argparse
import pathlib
import resource
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src.container import get_answer_support_query_use_case  # noqa: E402

TPS_REFERENCE = 15.0
RAM_BUDGET_GB = 7.0


def peak_rss_gb() -> float:
    """Peak resident set size in GB (Linux: ru_maxrss is in KB)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024)


def run(prompts: list[str]) -> None:
    use_case = get_answer_support_query_use_case()

    total_tokens = 0
    total_time_s = 0.0
    results = []

    for prompt in prompts:
        start = time.perf_counter()
        answer = use_case.execute(prompt)
        elapsed_s = time.perf_counter() - start

        total_tokens += answer.tokens_generated
        total_time_s += elapsed_s
        results.append((prompt, answer.tokens_generated, elapsed_s))

        print(f"  [{elapsed_s:5.2f}s] {answer.tokens_generated:3d} tok  |  {prompt[:60]}")

    tps_actual = total_tokens / total_time_s if total_time_s > 0 else 0.0
    peak_ram = peak_rss_gb()

    s_perf = 100 * (tps_actual / TPS_REFERENCE)
    s_eff = 100 * ((RAM_BUDGET_GB - peak_ram) / RAM_BUDGET_GB)

    print("\n--- Local benchmark summary (indicative only) ---")
    print(f"Total tokens generated : {total_tokens}")
    print(f"Total generation time  : {total_time_s:.2f}s")
    print(f"Throughput (TPS)       : {tps_actual:.2f}")
    print(f"Peak RSS               : {peak_ram:.2f} GB")
    print(f"Estimated Sperf         : {s_perf:.1f} / 100  (TPS_REFERENCE={TPS_REFERENCE})")
    print(f"Estimated Seff          : {s_eff:.1f} / 100  (budget={RAM_BUDGET_GB}GB)")


def load_prompts(path: str) -> list[str]:
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--prompts",
        default="benchmarks/sample_prompts.txt",
        help="Path to a newline-delimited file of test questions.",
    )
    args = parser.parse_args()

    prompts = load_prompts(args.prompts)
    print(f"Running benchmark on {len(prompts)} prompts...\n")
    run(prompts)
