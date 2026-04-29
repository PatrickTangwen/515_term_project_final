from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEST = ROOT / "final_results_bundle"
EXPERIMENTS = ["small", "medium", "large"]
EXPERIMENT_FILES = [
    "training_manifest.json",
    "inference_results.json",
    "comparison.json",
    "summary_table.md",
]
SMT_FILES = [
    ROOT / "smt" / "smt_verdicts.json",
    ROOT / "smt" / "smt_verdict_summary.md",
]


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", default=str(DEFAULT_DEST))
    return parser.parse_args()


def collect_sources():
    missing = []
    copies = []

    for label in EXPERIMENTS:
        source_dir = ROOT / "outputs" / label
        for name in EXPERIMENT_FILES:
            source_path = source_dir / name
            dest_path = Path(label) / name
            if source_path.exists():
                copies.append((source_path, dest_path))
            else:
                missing.append(str(source_path))

    for source_path in SMT_FILES:
        dest_path = Path("smt") / source_path.name
        if source_path.exists():
            copies.append((source_path, dest_path))
        else:
            missing.append(str(source_path))

    return copies, missing


def copy_files(dest_dir, copies):
    copied = []
    for source_path, rel_dest in copies:
        target_path = dest_dir / rel_dest
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, target_path)
        copied.append(str(rel_dest))
    return copied


def write_manifest(dest_dir, copied):
    payload = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_root": str(ROOT),
        "copied_files": copied,
    }
    manifest_path = dest_dir / "bundle_manifest.json"
    with open(manifest_path, "w") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def write_summary(dest_dir):
    lines = []
    lines.append("# Final Results Bundle")
    lines.append("")
    lines.append("## Included experiments")
    lines.append("")
    for label in EXPERIMENTS:
        lines.append(f"- {label}")
    lines.append("")
    lines.append("## Included files per experiment")
    lines.append("")
    for name in EXPERIMENT_FILES:
        lines.append(f"- {name}")
    lines.append("")
    lines.append("## Included SMT baseline files")
    lines.append("")
    for path in SMT_FILES:
        lines.append(f"- smt/{path.name}")
    lines.append("")

    summary_path = dest_dir / "README.md"
    with open(summary_path, "w") as fh:
        fh.write("\n".join(lines))


def main():
    args = parse_args()
    dest_dir = Path(args.dest).resolve()

    copies, missing = collect_sources()
    if missing:
        print("Missing required files:")
        for path in missing:
            print(path)
        raise SystemExit(1)

    dest_dir.mkdir(parents=True, exist_ok=True)
    copied = copy_files(dest_dir, copies)
    write_manifest(dest_dir, copied)
    write_summary(dest_dir)

    print(f"Created results bundle: {dest_dir}")
    print(f"Copied {len(copied)} files")


if __name__ == "__main__":
    main()
