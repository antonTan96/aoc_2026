#!/usr/bin/env python3
"""
Build solutions metadata and content bundle as a native Python module (solutions_data.py)
for the Cloudflare Python Worker.
"""

import json
import os
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def count_lines(filepath):
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


def build_data():
    day_dirs = []
    for entry in BASE_DIR.iterdir():
        if entry.is_dir():
            match = re.match(r"^day_(\d+)$", entry.name, re.IGNORECASE)
            if match:
                day_dirs.append((int(match.group(1)), entry))

    day_dirs.sort(key=lambda x: x[0])

    days = []
    files_lookup = {}

    for day_num, d_path in day_dirs:
        py_files = []
        other_files = []

        for item in sorted(d_path.iterdir(), key=lambda p: p.name.lower()):
            if item.is_file():
                ext = item.suffix.lower()
                size = item.stat().st_size
                lines = count_lines(item)
                is_python = ext == ".py"

                try:
                    with open(item, "r", encoding="utf-8", errors="replace") as f:
                        content = f.read()
                except Exception as e:
                    content = f"Error reading file: {e}"

                file_info = {
                    "name": item.name,
                    "extension": ext,
                    "size": size,
                    "lines": lines,
                    "is_python": is_python,
                }

                if is_python:
                    py_files.append(file_info)
                else:
                    other_files.append(file_info)

                files_lookup[f"{d_path.name}/{item.name}"] = {
                    "day": d_path.name,
                    "filename": item.name,
                    "content": content,
                    "line_count": lines,
                    "size_bytes": size,
                    "extension": ext,
                    "is_python": is_python,
                }

        days.append({
            "id": d_path.name,
            "day_number": day_num,
            "title": f"Day {day_num}",
            "python_files": py_files,
            "other_files": other_files,
            "total_files": len(py_files) + len(other_files),
        })

    data = {
        "days": days,
        "files": files_lookup,
        "total_days": len(days),
    }

    # Write as Python module for direct import in worker.py
    out_file = BASE_DIR / "solutions_data.py"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("# Auto-generated solutions data module\n")
        f.write("true = True\n")
        f.write("false = False\n")
        f.write("null = None\n\n")
        f.write("DATA = ")
        f.write(json.dumps(data, indent=2))
        f.write("\n")

    print(f"Generated solutions_data.py: {len(days)} days, {len(files_lookup)} files.")


if __name__ == "__main__":
    build_data()
