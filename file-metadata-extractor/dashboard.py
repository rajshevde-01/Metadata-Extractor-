
# Minimal Flask dashboard: upload, download, and history only
import os
import sys
import json
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, make_response, render_template_string
from extractors.image_extractor import extract_image_metadata
from extractors.pdf_extractor import extract_pdf_metadata
from extractors.docx_extractor import extract_docx_metadata
from extractors.pptx_extractor import extract_pptx_metadata
from io import BytesIO, StringIO
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

from werkzeug.utils import secure_filename


# Upload and extract route
@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        flash('No file part in the request.')
        return redirect(url_for('index'))
    file = request.files['file']
    if not file or not file.filename:
        flash('No file selected.')
        return redirect(url_for('index'))
    filename = secure_filename(file.filename or "uploaded")
    ext = os.path.splitext(filename)[1].lower()
    temp_path = os.path.join('reports', f'temp_{uuid.uuid4().hex}{ext}')
    os.makedirs('reports', exist_ok=True)
    file.save(temp_path)
    # Extract metadata
    if ext in ['.jpg', '.jpeg', '.png', '.tiff']:
        metadata = extract_image_metadata(temp_path)
    elif ext == '.pdf':
        metadata = extract_pdf_metadata(temp_path)
    elif ext == '.docx':
        metadata = extract_docx_metadata(temp_path)
    elif ext == '.pptx':
        metadata = extract_pptx_metadata(temp_path)
    else:
        os.remove(temp_path)
        flash(f'Unsupported file type: {ext}')
        return redirect(url_for('index'))
    # Save report
    report_id = f"{datetime.now().strftime('%Y-%m-%d_%H%M%S')}_{uuid.uuid4().hex}.json"
    report_path = os.path.join('reports', report_id)
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'filename': filename,
        'metadata': metadata
    }
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(entry, f, indent=2)
    os.remove(temp_path)
    flash('File uploaded and metadata extracted.')
    return redirect(url_for('index'))

# Dashboard index route with summary
@app.route('/')
def index():
    report = {}
    history = []
    file_types = []
    if os.path.exists('metadata_report.json'):
        with open('metadata_report.json', 'r', encoding='utf-8') as f:
            report = json.load(f)
    if os.path.exists('reports'):
        for fname in sorted(os.listdir('reports'), reverse=True):
            if fname.endswith('.json'):
                with open(os.path.join('reports', fname), 'r', encoding='utf-8') as f:
                    try:
                        entry = json.load(f)
                        entry['id'] = fname
                        history.append(entry)
                        # Collect file type
                        ext = os.path.splitext(entry.get('filename',''))[1].lower()
                        if ext:
                            file_types.append(ext)
                    except Exception:
                        continue
    # Summary statistics
    total_uploads = len(history)
    unique_types = len(set(file_types))
    most_common_type = None
    if file_types:
        from collections import Counter
        most_common_type = Counter(file_types).most_common(1)[0][0]
    summary = {
        'total_uploads': total_uploads,
        'unique_types': unique_types,
        'most_common_type': most_common_type
    }
    # Separate most recent upload from history
    recent = None
    rest = []
    if history:
        recent = history[0]
        rest = history[1:]
    return render_template('dashboard.html', report=report, history=rest, summary=summary, recent=recent)

# Unified function to load report entry or return error
def load_report_entry(report_id):
    path = os.path.join('reports', report_id)
    print(f"[DEBUG] load_report_entry: Checking path: {path}", file=sys.stderr)
    if not os.path.exists(path):
        print(f"[DEBUG] load_report_entry: File does not exist: {path}", file=sys.stderr)
        flash(f'Report not found: {report_id}')
        return None, None
    with open(path, 'r', encoding='utf-8') as f:
        entry = json.load(f)
    metadata = entry.get('metadata', {})
    print(f"[DEBUG] load_report_entry: Loaded metadata keys: {list(metadata.keys())}", file=sys.stderr)
    return entry, metadata


# View metadata as HTML (robust)
@app.route('/view/<report_id>')
def view_report(report_id):
    entry, metadata = load_report_entry(report_id)
    if entry is None or not isinstance(metadata, dict):
        return render_template_string('<div class="container mt-5"><div class="alert alert-danger">Report not found or invalid.</div><a href="/" class="btn btn-secondary mt-2">Back to Dashboard</a></div>')
    if not metadata:
        return render_template_string('<div class="container mt-5"><div class="alert alert-warning">No metadata found in this report.</div><a href="/" class="btn btn-secondary mt-2">Back to Dashboard</a></div>')
    html = '''
    <html><head><title>Metadata for: {{ filename }}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"></head>
    <body class="p-4">
    <h3>Metadata for: {{ filename }}</h3>
    <table class="table table-bordered"><thead><tr><th>Field</th><th>Value</th></tr></thead><tbody>
    {% for k, v in metadata.items() %}
      <tr><td>{{ k }}</td><td>{{ v }}</td></tr>
    {% endfor %}
    </tbody></table>
    <a href="/" class="btn btn-secondary">Back to Dashboard</a>
    </body></html>
    '''
    return render_template_string(html, filename=entry.get('filename', 'Unknown'), metadata=metadata)


# Download metadata as PDF (robust)
@app.route('/download/pdf/<report_id>')
def download_pdf_report(report_id):
    entry, metadata = load_report_entry(report_id)
    if entry is None or not isinstance(metadata, dict):
        flash('Report not found or invalid.')
        return redirect(url_for('index'))
    if not metadata:
        flash('No metadata found in this report.')
        return redirect(url_for('index'))
    output = BytesIO()
    p = canvas.Canvas(output, pagesize=letter)
    width, height = letter
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, height - 40, f"Metadata for: {entry.get('filename', 'Unknown')}")
    p.setFont("Helvetica", 11)
    y = height - 70
    for k, v in metadata.items():
        line = f"{k}: {v}"
        p.drawString(40, y, line[:110])
        y -= 18
        if y < 40:
            p.showPage()
            y = height - 40
            p.setFont("Helvetica", 11)
    p.save()
    output.seek(0)
    return send_file(output, mimetype='application/pdf', as_attachment=True, download_name=f'{report_id}_metadata.pdf')
    
if __name__ == '__main__':
    app.run(debug=True)

