#!/usr/bin/env python3
"""
Mid-level cybersecurity project:
Create and verify a file integrity baseline using SHA-256 hashes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_baseline(root: Path) -> dict[str, str]:
    baseline: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            relative = path.relative_to(root).as_posix()
            baseline[relative] = sha256_file(path)
    return baseline


def save_baseline(baseline: dict[str, str], output: Path) -> None:
    output.write_text(json.dumps(baseline, indent=2, sort_keys=True), encoding="utf-8")


def load_baseline(path: Path) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8"))


def compare_baseline(expected: dict[str, str], current: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    expected_files = set(expected)
    current_files = set(current)

    added = sorted(current_files - expected_files)
    removed = sorted(expected_files - current_files)
    changed = sorted(name for name in expected_files & current_files if expected[name] != current[name])

    return added, removed, changed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create and verify a file integrity baseline."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    baseline_parser = subparsers.add_parser("baseline", help="Create a new baseline")
    baseline_parser.add_argument("target", type=Path, help="Directory to hash")
    baseline_parser.add_argument(
        "--output",
        type=Path,
        default=Path("baseline.json"),
        help="Output file for the baseline. Default: baseline.json",
    )

    verify_parser = subparsers.add_parser("verify", help="Compare a directory to a baseline")
    verify_parser.add_argument("target", type=Path, help="Directory to verify")
    verify_parser.add_argument(
        "--baseline",
        type=Path,
        default=Path("baseline.json"),
        help="Baseline JSON file. Default: baseline.json",
    )

    return parser.parse_args()


def run_baseline(target: Path, output: Path) -> None:
    baseline = build_baseline(target)
    save_baseline(baseline, output)
    print("\nFile Integrity Monitor")
    print("-" * 22)
    print(f"Created baseline for: {target}")
    print(f"Files hashed: {len(baseline)}")
    print(f"Saved to: {output}")


def run_verify(target: Path, baseline_path: Path) -> None:
    expected = load_baseline(baseline_path)
    current = build_baseline(target)
    added, removed, changed = compare_baseline(expected, current)

    print("\nFile Integrity Monitor")
    print("-" * 22)
    print(f"Target: {target}")
    print(f"Baseline: {baseline_path}")

    print("\nAdded files:")
    print("\n".join(f"- {name}" for name in added) if added else "- None")

    print("\nRemoved files:")
    print("\n".join(f"- {name}" for name in removed) if removed else "- None")

    print("\nChanged files:")
    print("\n".join(f"- {name}" for name in changed) if changed else "- None")

    if added or removed or changed:
        print("\nStatus: changes detected")
    else:
        print("\nStatus: no integrity changes detected")


def main() -> None:
    args = parse_args()
    target = args.target
    if not target.exists() or not target.is_dir():
        print(f"Error: target directory not found: {target}")
        return

    try:
        if args.command == "baseline":
            run_baseline(target, args.output)
        else:
            if not args.baseline.exists():
                print(f"Error: baseline file not found: {args.baseline}")
                return
            run_verify(target, args.baseline)
    except OSError as error:
        print(f"Filesystem error: {error}")
    except json.JSONDecodeError as error:
        print(f"Baseline format error: {error}")


if __name__ == "__main__":
    main()
