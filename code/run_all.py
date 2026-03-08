"""
run_all.py - Master script for CLMX China replication pipeline.

Runs each step as a subprocess to avoid module naming issues.
"""

import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = [
    ("01_load_data.py", "Load Data (DRESSTK -> parquet)"),
    ("02_sample_filter.py", "Filter Sample"),
    ("03_weights.py", "Compute Weights"),
    ("04_decompose.py", "CLMX Decomposition"),
    ("05_diagnostics.py", "Diagnostics"),
    ("06_plot.py", "Plot Figures"),
]

CODE_DIR = Path(__file__).parent


def main():
    t0 = time.time()
    print("=" * 60)
    print("CLMX China A-share Replication Pipeline")
    print("=" * 60)

    for i, (script, desc) in enumerate(SCRIPTS, 1):
        print(f"\n{'=' * 60}")
        print(f"STEP {i}: {desc}")
        print(f"{'=' * 60}")

        script_path = CODE_DIR / script
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(CODE_DIR),
        )
        if result.returncode != 0:
            print(f"ERROR: {script} failed with return code {result.returncode}")
            sys.exit(1)

    elapsed = time.time() - t0
    print(f"\n{'=' * 60}")
    print(f"Pipeline complete in {elapsed:.0f}s ({elapsed/60:.1f} min)")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
