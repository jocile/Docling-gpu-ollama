import datetime
import logging
import time
from pathlib import Path

import numpy as np
from pydantic import TypeAdapter

from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import ConversionStatus, InputFormat
from docling.datamodel.pipeline_options import (
    VlmPipelineOptions,
    VlmConvertOptions,
)
from docling.datamodel.vlm_engine_options import ApiVlmEngineOptions, VlmEngineType
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling.utils.profiling import ProfilingItem
from docling.datamodel.settings import settings

_log = logging.getLogger(__name__)


def main():
    logging.getLogger("docling").setLevel(logging.WARNING)
    _log.setLevel(logging.INFO)

    input_doc_path = Path(__file__).parent / "pdfs" / "Marcos (Barclay).pdf"

    # Configure batch size
    settings.perf.page_batch_size = 64

    # Configure VLM pipeline with Ollama
    pipeline_options = VlmPipelineOptions(
        enable_remote_services=True,
        vlm_options=VlmConvertOptions.from_preset(
            "granite_docling",
            engine_options=ApiVlmEngineOptions(
                engine_type=VlmEngineType.API_OLLAMA,
                url="http://localhost:11434/v1/chat/completions",
                params={
                    # Nome correto do modelo no registro do Ollama
                    "model": "ibm/granite-docling:258m",
                    "max_tokens": 4096,
                },
                concurrency=64,
                prompt="Convert this page to docling.",
                timeout=90.0,
            )
        )
    )

    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_cls=VlmPipeline,
                pipeline_options=pipeline_options,
            )
        }
    )

    start_time = time.time()
    doc_converter.initialize_pipeline(InputFormat.PDF)
    init_runtime = time.time() - start_time
    _log.info(f"Pipeline initialized in {init_runtime:.2f} seconds.")

    start_time = time.time()
    conv_result = doc_converter.convert(input_doc_path)
    pipeline_runtime = time.time() - start_time
    assert conv_result.status == ConversionStatus.SUCCESS

    # Salva o resultado em um arquivo Markdown
    output_md_path = input_doc_path.with_suffix(".md")
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(conv_result.document.export_to_markdown())

    num_pages = len(conv_result.pages)
    _log.info(f"Document converted in {pipeline_runtime:.2f} seconds.")
    _log.info(f"  {num_pages / pipeline_runtime:.2f} pages/second.")
    _log.info(f"Output salvo em: {output_md_path}")


if __name__ == "__main__":
    main()
