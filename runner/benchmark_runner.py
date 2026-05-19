import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import yaml
from rich.console import Console

console = Console()


def load_yaml_config(config_path: str) -> Dict[str, Any]:
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(f"Benchmark config not found: {config_path}")

    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def calculate_config_hash(config: Dict[str, Any]) -> str:
    serialized = json.dumps(config, sort_keys=True).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def collect_host_metadata() -> Dict[str, Any]:
    return {
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "hostname": platform.node(),
    }


def run_python_cpu_workload(duration_seconds: int, threads: int) -> Dict[str, Any]:
    """
    Day 1 simulated CPU benchmark.

    Later this can be replaced with:
    - stress-ng
    - sysbench
    - SPEC-like internal benchmark wrapper
    - Kubernetes Job execution
    """

    command = [
        sys.executable,
        "-c",
        f"""
import multiprocessing
import time
import math

def burn_cpu(duration):
    end = time.time() + duration
    result = 0
    while time.time() < end:
        for i in range(1, 10000):
            result += math.sqrt(i) * math.sin(i)
    return result

if __name__ == "__main__":
    duration = {duration_seconds}
    workers = {threads}
    with multiprocessing.Pool(processes=workers) as pool:
        pool.map(burn_cpu, [duration] * workers)
"""
    ]

    started = time.time()

    process = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    ended = time.time()

    return {
        "command": " ".join(command),
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
        "duration_seconds": round(ended - started, 3),
    }


def execute_benchmark(config: Dict[str, Any]) -> Dict[str, Any]:
    benchmark = config["benchmark"]
    execution = config["execution"]

    benchmark_id = benchmark["id"]
    duration_seconds = int(execution["duration_seconds"])
    threads = int(execution["threads"])
    timeout_seconds = int(execution["timeout_seconds"])

    run_id = f"{benchmark_id}-{int(time.time())}"
    started_at = datetime.now(timezone.utc).isoformat()

    console.print(f"[bold green]Starting benchmark:[/bold green] {benchmark_id}")
    console.print(f"Threads: {threads}")
    console.print(f"Duration: {duration_seconds}s")
    console.print(f"Timeout: {timeout_seconds}s")

    start = time.time()

    try:
        workload_result = run_python_cpu_workload(
            duration_seconds=duration_seconds,
            threads=threads,
        )

        status = "passed" if workload_result["exit_code"] == 0 else "failed"

    except Exception as exc:
        workload_result = {
            "command": None,
            "exit_code": 1,
            "stdout": "",
            "stderr": str(exc),
            "duration_seconds": 0,
        }
        status = "failed"

    end = time.time()
    completed_at = datetime.now(timezone.utc).isoformat()

    result = {
        "run_id": run_id,
        "benchmark_id": benchmark_id,
        "benchmark_name": benchmark["name"],
        "status": status,
        "started_at": started_at,
        "completed_at": completed_at,
        "total_duration_seconds": round(end - start, 3),
        "config_hash": calculate_config_hash(config),
        "host": collect_host_metadata(),
        "execution": {
            "threads": threads,
            "duration_seconds": duration_seconds,
            "timeout_seconds": timeout_seconds,
        },
        "workload": workload_result,
    }

    return result


def write_result_artifact(result: Dict[str, Any]) -> Path:
    artifact_dir = Path("artifacts")
    artifact_dir.mkdir(exist_ok=True)

    output_path = artifact_dir / f"{result['run_id']}.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="AutoBench AI benchmark runner")
    parser.add_argument(
        "--config",
        required=True,
        help="Path to benchmark YAML config",
    )

    args = parser.parse_args()

    config = load_yaml_config(args.config)
    result = execute_benchmark(config)
    artifact_path = write_result_artifact(result)

    if result["status"] == "passed":
        console.print(f"[bold green]Benchmark passed[/bold green]")
    else:
        console.print(f"[bold red]Benchmark failed[/bold red]")

    console.print(f"Artifact written to: {artifact_path}")

    if result["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()