from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.application.conversion_service import (
    ConversionError,
    ConversionRequest,
)
from src.bootstrap.container import build_conversion_service

app = FastAPI(title="PDF to Markdown Service", version="0.1.0")
service = build_conversion_service()


class ConvertRequest(BaseModel):
    input_file: str | None = None
    input_pdf: str | None = None
    output_md: str | None = None


class ConvertResponse(BaseModel):
    source_file: str
    markdown: str
    output_md: str | None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/convert", response_model=ConvertResponse)
def convert_pdf(request: ConvertRequest) -> ConvertResponse:
    source_value = request.input_file or request.input_pdf
    if not source_value:
        raise HTTPException(status_code=422, detail="Provide 'input_file' (or legacy 'input_pdf').")

    conversion_request = ConversionRequest(
        source_file=Path(source_value),
        output_md=Path(request.output_md) if request.output_md else None,
    )

    try:
        result = service.convert(conversion_request)
    except ConversionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if result.output_md:
        result.output_md.parent.mkdir(parents=True, exist_ok=True)
        result.output_md.write_text(result.markdown + "\n", encoding="utf-8")

    return ConvertResponse(
        source_file=str(result.source_file),
        markdown=result.markdown,
        output_md=str(result.output_md) if result.output_md else None,
    )
