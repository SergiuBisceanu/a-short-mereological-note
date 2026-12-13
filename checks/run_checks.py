#!/usr/bin/env python3
"""Run the mathematical checks in order, preserving assertions and provenance.

Python's standard library is sufficient. By default run the complete suite.
Use --log-dir to retain individual logs and a machine-readable run summary.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parent.parent
# Keep prerequisites ahead of the replays that use their conclusions. The
# special arguments are part of the certificate, not optional speed settings.
CHECKS = (
    ("check_invariants", ()),
    ("check_clopen_spectrum", ()),
    ("check_cuts", ()),
    ("check_overlap_recovery", ()),
    ("check_refinement", ()),
    ("check_refinement_algebras", ()),
    ("check_fixed_geography", ()),
    ("check_general_geography", ()),
    ("check_pointed", ()),
    ("check_profiles", ()),
    ("check_signed", ("--verify",)),
    ("check_queries", ()),
    ("check_adaptive", ("--max-sites", "7")),
    ("check_adaptive_strategy", ()),
    ("check_adaptive_product", ()),
    ("check_adaptive_triple", ()),
    ("check_transcript_costs", ()),
    ("check_negative_deletion_pair", ()),
    ("check_four_auxiliary", ()),
    ("check_adaptive_four", ()),
    ("adaptive_upper_bounds", ()),
    ("check_observable_cuts", ()),
    ("check_negative_prefix", ()),
)


def source_hashes():
    return {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted((ROOT / "checks").glob("*.py"))
    }


def git_value(*arguments):
    try:
        return subprocess.check_output(
            ["git", *arguments], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None  # Source archives are supported without a .git directory.


def write_summary(directory, summary):
    if directory is not None:
        temporary = directory / "summary.json.tmp"
        temporary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        temporary.replace(directory / "summary.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="list the full commands and exit")
    parser.add_argument("--log-dir", type=Path, help="write per-check logs and summary.json here")
    parser.add_argument("--quiet", action="store_true", help="show timings; show check output only on failure")
    parser.add_argument(
        "--only", nargs="+", choices=[name for name, _ in CHECKS],
        help="run selected scripts only (does not certify their prerequisite lemmas)",
    )
    args = parser.parse_args()
    if sys.flags.optimize:
        parser.error("Assertions must be enabled. Remove -O/-OO and unset PYTHONOPTIMIZE.")

    registered = {name + ".py" for name, _ in CHECKS}
    present = {path.name for path in (ROOT / "checks").glob("check_*.py")}
    if (ROOT / "checks" / "adaptive_upper_bounds.py").is_file():
        present.add("adaptive_upper_bounds.py")
    if registered != present:
        parser.error(
            "Update CHECKS to match the check scripts: missing files %s; unregistered files %s"
            % (sorted(registered - present), sorted(present - registered))
        )
    selected = [entry for entry in CHECKS if not args.only or entry[0] in args.only]
    if args.list:
        for name, arguments in selected:
            print(" ".join((sys.executable, "checks/" + name + ".py", *arguments)))
        return 0

    directory = args.log_dir.resolve() if args.log_dir is not None else None
    if directory is not None:
        directory.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment.update(PYTHONHASHSEED="0", PYTHONUNBUFFERED="1", PYTHONDONTWRITEBYTECODE="1")
    environment.pop("PYTHONOPTIMIZE", None)
    started = time.monotonic()
    summary = {
        "schema_version": 1,
        "status": "running",
        "scope": "full" if len(selected) == len(CHECKS) else "selected checks only",
        "git_revision": git_value("rev-parse", "HEAD"),
        "git_worktree_status": git_value("status", "--porcelain"),
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "python_hash_seed": "0",
        "assertions_enabled": True,
        "check_source_sha256": source_hashes(),
        "selected_checks": [name for name, _ in selected],
        "results": [],
    }
    write_summary(directory, summary)
    print("Running %d of %d checks with assertions enabled." % (len(selected), len(CHECKS)), flush=True)
    for index, (name, arguments) in enumerate(selected, 1):
        command = [sys.executable, "-u", "checks/" + name + ".py", *arguments]
        print("[%02d/%02d] %s" % (index, len(selected), name), flush=True)
        before = time.monotonic()
        output = []
        log_path = directory / (name + ".log") if directory is not None else None
        log = log_path.open("w", encoding="utf-8") if log_path is not None else None
        process = subprocess.Popen(
            command, cwd=ROOT, env=environment, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        )
        try:
            for line in process.stdout:
                output.append(line)
                if log is not None:
                    log.write(line)
                    log.flush()
                if not args.quiet:
                    print(line, end="", flush=True)
            code = process.wait()
        except KeyboardInterrupt:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            code = 130
        finally:
            process.stdout.close()
            if log is not None:
                log.close()
        elapsed = time.monotonic() - before
        if code and args.quiet:
            print("".join(output), end="", flush=True)
        summary["results"].append({
            "name": name, "command": command, "exit_code": code,
            "elapsed_seconds": round(elapsed, 6),
            "log": str(log_path) if log_path is not None else None,
        })
        summary["elapsed_seconds"] = round(time.monotonic() - started, 6)
        print("%s %s (%.2fs)" % ("PASS" if code == 0 else "FAIL", name, elapsed), flush=True)
        if code:
            summary["status"] = "interrupted" if code == 130 else "failed"
            write_summary(directory, summary)
            return 130 if code == 130 else 1
        write_summary(directory, summary)

    if source_hashes() != summary["check_source_sha256"]:
        summary["status"] = "check sources changed during run"
        write_summary(directory, summary)
        print("Check sources changed during the run. Repeat with stable sources.", file=sys.stderr)
        return 1
    summary["status"] = "passed"
    write_summary(directory, summary)
    print("Passed %d %s in %.2fs." % (
        len(selected), "checks (complete suite)" if len(selected) == len(CHECKS) else "selected checks",
        summary["elapsed_seconds"],
    ))
    if directory is not None:
        print("Logs and run summary: %s" % directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
