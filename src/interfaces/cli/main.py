from __future__ import annotations

import argparse
from pathlib import Path

from src.application.conversion_service import (
    ConversionError,
    ConversionRequest,
)
from src.bootstrap.container import build_conversion_service


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert text PDF/DOC/DOCX/DOCS files to Markdown."
    )
    parser.add_argument("input_file", type=Path, help="Path to source document file")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Path to output Markdown file")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    service = build_conversion_service()
    request = ConversionRequest(source_file=args.input_file, output_md=args.output)

    try:
        result = service.convert(request)
    except ConversionError as exc:
        print(f"Conversion failed: {exc}")
        return 1

    result.output_md.parent.mkdir(parents=True, exist_ok=True)
    result.output_md.write_text(result.markdown + "\n", encoding="utf-8")
    print(f"Converted: {result.source_file} -> {result.output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
