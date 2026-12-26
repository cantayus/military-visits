"""Verify the release inputs and both the structure and coverage of the codebook."""

import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify_hashes():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in lines:
        expected, name = line.split("  ", 1)
        path = ROOT / name
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"File differs from version 8: {name}")
    print(f"Verified {len(lines)} input files and codebooks.")


def verify_dictionary():
    with (ROOT / "codebook.csv").open(encoding="utf-8", newline="") as source:
        fields = list(csv.DictReader(source))
    tables = {f["file"] for f in fields}
    if tables != {f.name for f in (ROOT / "data").glob("*.csv")}:
        raise ValueError("The data directory and codebook list different tables.")
    for table in sorted(tables):
        spec = [f for f in fields if f["file"] == table]
        keys = [f["column"] for f in spec if f["key"] == "1"]
        with (ROOT / "data" / table).open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if [f["column"] for f in spec] != reader.fieldnames:
                raise ValueError(f"Field names or column order changed in {table}")
            records = list(reader)
        if keys:
            identifiers = {tuple(row[k] for k in keys) for row in records}
            if len(identifiers) != len(records):
                raise ValueError(f"Repeated key in {table}")
        for position, field in enumerate(spec, start=1):
            col = field["column"]
            values = [row[col] for row in records]
            actual = (position, len(values), values.count(""), len(set(values) - {""}))
            expected = tuple(
                int(field[k])
                for k in ("position", "rows", "blanks", "distinct_nonblank")
            )
            if actual != expected or not field["definition"].strip():
                raise ValueError(f"Check the codebook entry for {table} / {col}")
    print(f"Verified {len(fields)} field definitions across {len(tables)} tables.")


if __name__ == "__main__":
    verify_hashes()
    verify_dictionary()
