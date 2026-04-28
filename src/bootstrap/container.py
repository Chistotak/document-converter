from __future__ import annotations

from src.application.conversion_service import ConversionService
from src.bootstrap.extractor_factory import build_routing_extractor
from src.infrastructure.formatters.heuristic_markdown_formatter import HeuristicMarkdownFormatter


def build_conversion_service() -> ConversionService:
    extractor = build_routing_extractor()
    formatter = HeuristicMarkdownFormatter()
    return ConversionService(extractor=extractor, formatter=formatter)
