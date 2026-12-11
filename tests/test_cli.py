"""Smoke tests for the NoteLens command-line interface."""

import csv
import json
from pathlib import Path

from notelens.cli import main


def test_cli_writes_json_and_csv(tmp_path: Path) -> None:
    image_path = Path("examples/sample_note.png")
    json_path = tmp_path / "report.json"
    csv_path = tmp_path / "report.csv"

    exit_code = main([
        str(image_path),
        "--json", str(json_path),
        "--csv", str(csv_path),
    ])

    assert exit_code == 0
    json_payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert json_payload["filename"] == "sample_note.png"
    assert 0 <= json_payload["score"] <= 100

    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 1
    assert rows[0]["filename"] == "sample_note.png"
