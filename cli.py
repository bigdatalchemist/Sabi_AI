#!/usr/bin/env python3
# cli.py: Command-line interface for running the unified extraction pipeline on a batch of sources (PDFs, OCR, web). It supports reading sources from a file, specifying the type of source, and managing state to avoid reprocessing.
import argparse
from pipeline.runner import PipelineRunner
from extractors.pdf_extractor import PDFExtractor
from extractors.ocr_extractor import OCRExtractor
from processors.pdf_cleaner import PDFCleaner
from processors.ocr_cleaner import OCRCleaner
from logger import logger

def read_sources_from_file(filepath: str):
    with open(filepath, "r", encoding = 'utf-8-sig') as f:
        return [line.strip() for line in f if line.strip()]

def main():
    parser = argparse.ArgumentParser(description="Unified extraction pipeline")
    parser.add_argument("--source", help="Single source (URL or file path)")
    parser.add_argument("--sources-file", help="Text file with one source per line")
    parser.add_argument("--type", choices=["web", "pdf", "ocr"], required=True)
    parser.add_argument("--state", default="state/pipeline_state.json", help="State file path")
    parser.add_argument("--output", default=None, help="Output JSONL file")
    parser.add_argument("--force", action="store_true", help="Reprocess even if already in state")
    args = parser.parse_args()

    # Determine list of sources
    sources = []
    if args.source:
        sources = [args.source]
    elif args.sources_file:
        sources = read_sources_from_file(args.sources_file)
    else:
        parser.error("Either --source or --sources-file must be provided.")

    # Choose extractor and preprocessor
    if args.type == "pdf":
        extractor = PDFExtractor()
        preprocessor = PDFCleaner()
    elif args.type == "ocr":
        extractor = OCRExtractor()
        preprocessor = OCRCleaner()
    else:  # web
        # For web, you can integrate your web_pipeline similarly
        logger.error("Web extraction not yet integrated into CLI. Use pipelines/web_pipeline.py directly.")
        return

    runner = PipelineRunner(state_file=args.state, output_file=args.output)
    results = runner.run_batch(sources, extractor, preprocessor, force=args.force)

    success_count = sum(1 for _, success in results if success)
    logger.info(f"Batch completed: {success_count}/{len(sources)} succeeded.")
    for src, success in results:
        status = "OK" if success else "FAILED"
        logger.info(f"  {status}: {src}")

if __name__ == "__main__":
    main()