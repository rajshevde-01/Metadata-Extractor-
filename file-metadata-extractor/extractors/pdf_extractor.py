    # removed duplicate empty function definition
from PyPDF2 import PdfReader
import os

from hachoir.metadata import extractMetadata
from hachoir.parser import createParser
from tika import parser as tika_parser
import pymediainfo
import mutagen
try:
    from pdfminer.high_level import extract_text
    from pdfminer.pdfparser import PDFParser
    from pdfminer.pdfdocument import PDFDocument
except ImportError:
    extract_text = None
    PDFParser = None
    PDFDocument = None

def extract_pdf_metadata(file_path):
    metadata = {}
    # PyPDF2
    try:
        reader = PdfReader(file_path)
        doc_info = reader.metadata
        if doc_info:
            for key, value in doc_info.items():
                metadata[f'pypdf2_{key}'] = str(value)
        # XMP metadata
        if hasattr(reader, 'xmp_metadata') and reader.xmp_metadata:
            for key in reader.xmp_metadata:
                try:
                    metadata[f'pypdf2_XMP_{key}'] = str(reader.xmp_metadata[key])
                except Exception:
                    continue
    except Exception:
        pass
    # pdfminer.six
    if extract_text and PDFParser and PDFDocument:
        try:
            with open(file_path, 'rb') as f:
                parser = PDFParser(f)
                doc = PDFDocument(parser)
                if hasattr(doc, 'info') and doc.info:
                    for info in doc.info:
                        for k, v in info.items():
                            metadata[f'pdfminer_{k}'] = str(v)
        except Exception:
            pass
    # hachoir-metadata
    try:
        parser = createParser(file_path)
        if parser:
            with parser:
                metadata_hachoir = extractMetadata(parser)
                if metadata_hachoir:
                    for item in metadata_hachoir.exportPlaintext():
                        if ':' in item:
                            k, v = item.split(':', 1)
                            metadata[f'hachoir_{k.strip()}'] = v.strip()
    except Exception:
        pass
    # File system times
    try:
        stat = os.stat(file_path)
        metadata['created_time'] = stat.st_ctime
        metadata['modified_time'] = stat.st_mtime
    except Exception:
        pass
    # pymediainfo (for audio/video/image info)
    try:
        mi = pymediainfo.MediaInfo.parse(file_path)
        for track in mi.tracks:
            for key, value in track.to_data().items():
                metadata[f'pymediainfo_{track.track_type}_{key}'] = str(value)
    except Exception:
        pass
    # mutagen (for audio files, but harmless fallback)
    try:
        m = mutagen.File(file_path)
        if m:
            for k, v in m.items():
                metadata[f'mutagen_{k}'] = str(v)
    except Exception:
        pass
    # Tika (universal fallback)
    try:
        parsed = tika_parser.from_file(file_path)
        if 'metadata' in parsed:
            for k, v in parsed['metadata'].items():
                metadata[f'tika_{k}'] = str(v)
    except Exception:
        pass
    return metadata
