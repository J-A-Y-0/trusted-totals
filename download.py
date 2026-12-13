"""Step 1: download BTS Reporting Carrier On-Time Performance monthly files for 2025.

Run from the repo root:  python3 download.py
Writes ZIPs to _local/raw/ and compares them with sources.json.
Existing downloads are checked before reuse.
"""
import csv
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "_local" / "raw"
MANIFEST = HERE / "sources.json"
YEAR = 2025
MONTHS = range(1, 13)


def fetch(url, dest):
    """Use curl with the system certificate store."""
    tmp = dest.with_suffix(".part")
    subprocess.run(["curl", "-sS", "-f", "--retry", "3", "--max-time", "600",
                    "-o", str(tmp), url], check=True)
    return tmp


def describe(path):
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        assert len(names) == 1, names
        with z.open(names[0]) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="latin-1", newline=""))
            header = next(reader)
            rows = sum(1 for _ in reader)
        csv_info = z.getinfo(names[0])
    return {"sha256": h, "bytes": path.stat().st_size, "csv_name": names[0],
            "csv_bytes": csv_info.file_size, "csv_columns": len(header), "rows": rows}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    files = json.loads(MANIFEST.read_text())["files"]
    failed = False
    for m in MONTHS:
        key = f"{YEAR}-{m:02d}"
        expected = files[key]
        dest = RAW / f"otp_{YEAR}_{m:02d}.zip"
        try:
            candidate = dest if dest.exists() else fetch(expected["url"], dest)
            entry = describe(candidate)
            if any(entry[field] != expected[field] for field in ("sha256", "rows", "bytes")):
                raise ValueError(f"{candidate.name} differs from the published source hash or row count")
            if candidate != dest:
                candidate.replace(dest)
            print(f"{key}: rows={entry['rows']:,} sha256={entry['sha256']}")
        except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
            print(f"{key}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
