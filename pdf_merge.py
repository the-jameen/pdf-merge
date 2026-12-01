#!/usr/bin/env python3
"""
PDF Merge - Lightweight command-line tool to merge multiple PDF files.
Usage: python pdf_merge.py -FileInput file1.pdf file2.pdf file3.pdf -FileOutputName merged.pdf
"""

import argparse
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    print("Error: pypdf not installed. Run: pip install pypdf")
    sys.exit(1)


def merge_pdfs(input_files: list[Path], output_name: str, output_dir: Path = None) -> Path:
    """Merge multiple PDF files into one, saving in the specified directory or first input file's directory."""

    if not input_files:
        raise ValueError("At least one input file required")

    # Validate all input files exist
    for i, f in enumerate(input_files, 1):
        if not f.exists():
            raise FileNotFoundError(f"Input file {i} not found: {f}")

    # Determine output directory
    if output_dir is None:
        output_dir = input_files[0].parent
    output_path = output_dir / output_name

    # Ensure output has .pdf extension
    if not output_path.suffix.lower() == '.pdf':
        output_path = output_path.with_suffix('.pdf')

    writer = PdfWriter()

    # Read and append each PDF in order
    for input_file in input_files:
        reader = PdfReader(str(input_file))
        for page in reader.pages:
            writer.add_page(page)

    # Write merged PDF
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Merge multiple PDF files into one",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pdf_merge.py -FileInput doc1.pdf doc2.pdf -FileOutputName merged.pdf
  python pdf_merge.py -FileInput a.pdf b.pdf c.pdf d.pdf -FileOutputName combined.pdf
  python pdf_merge.py -FileInput "file 1.pdf" "file 2.pdf" -FileOutputName out.pdf
        """
    )
    parser.add_argument('-FileInput', nargs='+', required=True,
                        help='Path(s) to PDF file(s) to merge (in order)')
    parser.add_argument('-FileOutputName', required=True,
                        help='Output filename (saved in same directory as first input file)')

    args = parser.parse_args()

    input_files = [Path(f).resolve() for f in args.FileInput]
    output_name = args.FileOutputName

    try:
        output_path = merge_pdfs(input_files, output_name)
        print(f"Successfully merged {len(input_files)} PDFs!")
        print(f"Output saved to: {output_path}")
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error merging PDFs: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()