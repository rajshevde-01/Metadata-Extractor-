import os
import sys
import json
from extractors.image_extractor import extract_image_metadata
from extractors.pdf_extractor import extract_pdf_metadata

from extractors.docx_extractor import extract_docx_metadata
from extractors.pptx_extractor import extract_pptx_metadata

def main():
    if len(sys.argv) != 2:
        print("Usage: python extract.py <file>")
        sys.exit(1)
    file_path = sys.argv[1]
    if not os.path.isfile(file_path):
        print(f"File not found: {file_path}")
        sys.exit(1)
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ['.jpg', '.jpeg', '.png', '.tiff']:
        metadata = extract_image_metadata(file_path)
    elif ext == '.pdf':
        metadata = extract_pdf_metadata(file_path)
    elif ext == '.docx':
        metadata = extract_docx_metadata(file_path)
    elif ext == '.pptx':
        metadata = extract_pptx_metadata(file_path)
    else:
        print(f"Unsupported file type: {ext}")
        sys.exit(1)
    print(json.dumps(metadata, indent=2))
    with open("metadata_report.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

if __name__ == "__main__":
    main()
