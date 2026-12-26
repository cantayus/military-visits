"""Run the public replication from local data, optionally including the ATOP comparison."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(script, *arguments):
    command = [sys.executable, "-X", "utf8", str(ROOT / script), *arguments]
    subprocess.run(command, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--atop", type=Path, help="Local ATOP 5.1 CSV ZIP for Tables 11, 12 and S8"
    )
    parser.add_argument("--no-plots", action="store_true", help="Skip the PNG figures")
    options = parser.parse_args()
    if options.atop and not options.atop.is_file():
        parser.error("The ATOP archive could not be found.")
    treaty = ["--atop", str(options.atop.resolve())] if options.atop else []
    skip = ["--no-plots"] if options.no_plots else []
    run("scripts/checks.py")
    run("scripts/descriptives.py")
    run("scripts/validation.py")
    run("scripts/pairs.py", *treaty, *skip)
    if not options.no_plots:
        run("scripts/figures.py")
    run("tests/verify_results.py", *(["--treaties"] if treaty else []), *skip)
    print("Results are in", ROOT / "results")


if __name__ == "__main__":
    main()
