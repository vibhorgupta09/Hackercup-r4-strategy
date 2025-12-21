#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Problem analysis entry point.
"""

import sys
import io
from orchestrator import ProblemAnalysisOrchestrator

# Ensure UTF-8 encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")


def main() -> int:
    orchestrator = ProblemAnalysisOrchestrator()
    print("Starting analysis...", flush=True)
    try:
        multiple_output_possible, _ = orchestrator.analyze()
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1

    print("Analysis complete. Multiple output possible result:", flush=True)
    print(str(multiple_output_possible).lower(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
