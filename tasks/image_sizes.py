#!/usr/bin/env python3
"""List the tasks of a downloaded dataset with their pinned image sizes.

Reads each task's Dockerfile and tests/config.json as plain data (never
imports or executes anything from the dataset directory) and asks the
registry for the compressed size of the image's layers, so nothing is pulled.

Usage:
    python -I tasks/image_sizes.py DATASET_DIR [--language python] [--top N]

Outputs a TSV: size_gb, task name, language, image reference.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

IMAGE_RE = re.compile(r"FROM\s+(\S+)")


def read_task(task_dir: Path) -> tuple[str, str | None, str | None]:
    """Return (task name, language, image reference) for one task directory."""
    image = None
    dockerfile = task_dir / "environment" / "Dockerfile"
    if dockerfile.is_file():
        for line in dockerfile.read_text(errors="replace").splitlines():
            match = IMAGE_RE.match(line.strip())
            if match:
                image = match.group(1)
                break

    language = None
    config_path = task_dir / "tests" / "config.json"
    if config_path.is_file():
        try:
            config = json.loads(config_path.read_text(errors="replace"))
        except json.JSONDecodeError:
            config = {}
        # The language may sit at the top level or under "meta"/"install_config".
        for candidate in (config, config.get("meta") or {}):
            if isinstance(candidate, dict) and candidate.get("language"):
                language = str(candidate["language"])
                break

    return task_dir.name, language, image


def compressed_size_gb(image: str) -> float | None:
    """Sum the compressed layer sizes of an image reference, without pulling it."""
    try:
        result = subprocess.run(
            ["docker", "manifest", "inspect", image],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    try:
        manifest = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None
    # A manifest list carries per-platform manifests; a single manifest has layers.
    entries = manifest.get("manifests") if "manifests" in manifest else [manifest]
    return sum(layer.get("size", 0) for entry in entries for layer in entry.get("layers", [])) / 1e9


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dataset_dir", type=Path)
    parser.add_argument("--language", help="only tasks with this language")
    parser.add_argument("--top", type=int, default=25, help="rows to print (default 25)")
    args = parser.parse_args()

    task_dirs = sorted(p for p in args.dataset_dir.iterdir() if p.is_dir())
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = list(pool.map(read_task, task_dirs))
    if args.language:
        tasks = [t for t in tasks if t[1] == args.language]

    with ThreadPoolExecutor(max_workers=6) as pool:
        sizes = list(pool.map(lambda t: compressed_size_gb(t[2]) if t[2] else None, tasks))

    rows = sorted(
        ((size if size is not None else -1.0), name, language, image)
        for (name, language, image), size in zip(tasks, sizes)
    )
    print(f"size_gb\ttask\tlanguage\timage")
    for size, name, language, image in rows[: args.top]:
        shown = f"{size:.2f}" if size >= 0 else "unknown"
        print(f"{shown}\t{name}\t{language}\t{image}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
