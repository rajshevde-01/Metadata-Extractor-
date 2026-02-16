# Metadata Extractor Dashboard

A minimal Flask dashboard for extracting and reviewing metadata from images and documents (PDF, DOCX, PPTX). Features file upload, summary statistics, and download options for extracted metadata.

## Features
- Extracts camera/software, timestamps, GPS, and device model from images (JPG, PNG, TIFF)
- Extracts author, creator tool, producer, and timestamps from PDFs
- Extracts metadata from DOCX and PPTX
- Outputs to `metadata_report.json` and per-upload report files
- Modern Flask dashboard for uploading, viewing, and downloading metadata
- Summary statistics and upload history
- Download metadata as CSV or PDF


## Project Structure

```
file-metadata-extractor/
├── dashboard.py           # Flask dashboard app
├── extract.py             # Command-line metadata extractor
├── README.md
├── templates/
│   └── dashboard.html     # Dashboard HTML template
├── reports/               # Saved metadata reports (per upload)
├── extractors/
│   ├── image_extractor.py # Image metadata extraction
│   ├── pdf_extractor.py   # PDF metadata extraction
│   ├── docx_extractor.py  # DOCX metadata extraction
│   └── pptx_extractor.py  # PPTX metadata extraction
```

## Quick Start

1. **Install dependencies** (in your virtual environment):
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the dashboard:**
   ```bash
   python file-metadata-extractor/dashboard.py
   ```
   The dashboard will be available at [http://127.0.0.1:5000](http://127.0.0.1:5000)

3. **Upload a file** (image, PDF, DOCX, PPTX) via the dashboard UI to extract and review metadata.

## Command-Line Usage

You can also extract metadata from a file using the CLI:

```bash
python file-metadata-extractor/extract.py <file>
```

## Dependencies
- exifread / Pillow
- PyPDF2
- python-docx
- Flask
- reportlab


## Author
Raj Shevde


## License
MIT

