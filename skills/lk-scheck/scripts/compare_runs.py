"""Compare measured usage from Codex JSONL or portable JSON summaries."""

import argparse
import json
import math
import sys
from pathlib import Path


def read_usage(path):
    with path.open(encoding="utf-8-sig") as log:
        if path.suffix.lower() == ".json":
            try:
                summary = json.load(log)
            except ValueError:
                raise ValueError(f"{path}: invalid JSON usage summary") from None
            if not isinstance(summary, dict):
                raise ValueError(f"{path}: expected a JSON usage object")
            return summary

        usage = None
        for line_number, line in enumerate(log, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError:
                raise ValueError(f"{path}: invalid JSON on line {line_number}") from None
            if not isinstance(event, dict):
                raise ValueError(f"{path}: expected a JSON event on line {line_number}")
            if event.get("type") == "turn.failed":
                raise ValueError(f"{path}: found a failed turn")
            if event.get("type") == "turn.completed":
                if usage is not None:
                    raise ValueError(f"{path}: expected a single completed turn")
                usage = event.get("usage")
                if not isinstance(usage, dict):
                    raise ValueError(f"{path}: completed turn has no usage")

    if usage is None:
        raise ValueError(f"{path}: no completed turn with usage")
    return usage


def read_metrics(path, elapsed_seconds):
    usage = read_usage(path)
    metrics = {}
    for field in ("input_tokens", "output_tokens", "cached_input_tokens"):
        value = usage.get(field)
        if field == "cached_input_tokens" and value is None:
            metrics[field] = None
        elif type(value) is int and value >= 0:
            metrics[field] = value
        else:
            raise ValueError(f"{path}: invalid or missing {field}")

    cached = metrics["cached_input_tokens"]
    if cached is not None and cached > metrics["input_tokens"]:
        raise ValueError(f"{path}: cached input exceeds total input")
    metrics["total_tokens"] = metrics["input_tokens"] + metrics["output_tokens"]
    metrics["elapsed_seconds"] = elapsed_seconds
    return metrics


def seconds(value):
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError("expected a nonnegative finite duration")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--baseline-seconds", type=seconds)
    parser.add_argument("--candidate-seconds", type=seconds)
    args = parser.parse_args()

    try:
        baseline = read_metrics(args.baseline, args.baseline_seconds)
        candidate = read_metrics(args.candidate, args.candidate_seconds)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    delta = {}
    for field, baseline_value in baseline.items():
        candidate_value = candidate[field]
        if baseline_value is None or candidate_value is None:
            delta[field] = None
        else:
            delta[field] = candidate_value - baseline_value
    print(json.dumps({"baseline": baseline, "candidate": candidate, "delta": delta}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
