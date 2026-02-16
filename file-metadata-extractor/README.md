# file-metadata-extractor

Extract forensic metadata from images (JPG, PNG, TIFF) and documents (PDF, DOCX).

## Features
- Extracts camera/software, timestamps, GPS, and device model from images
- Extracts author, creator tool, producer, and timestamps from PDFs
- Extracts metadata from DOCX
- Outputs to console and metadata_report.json
- Flask dashboard for report viewing

## Usage

```bash
python extract.py <file>
```

## Libraries
- exifread / Pillow
- PyPDF2
- python-docx
- Flask (dashboard)
