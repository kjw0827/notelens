"""Command-line interface for NoteLens."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .analyzer import analyze_image, decode_image


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="강의 필기 사진의 선명도, 밝기, 대비, 해상도를 검사합니다."
    )
    parser.add_argument("image", help="검사할 JPG 또는 PNG 파일 경로")
    parser.add_argument("--json", dest="json_path", help="분석 결과를 JSON 파일로 저장")
    parser.add_argument("--csv", dest="csv_path", help="분석 결과를 CSV 파일로 저장")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    image_path = Path(args.image)
    try:
        image = decode_image(image_path.read_bytes(), image_path.name)
        result = analyze_image(image, image_path.name)
    except (OSError, ValueError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    payload = result.to_dict()
    print(json.dumps(payload, ensure_ascii=False, indent=2))

    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    if args.csv_path:
        with Path(args.csv_path).open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=list(payload.keys()))
            writer.writeheader()
            writer.writerow(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
