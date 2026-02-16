    # removed duplicate empty function definition
from pptx import Presentation
import os

from hachoir.metadata import extractMetadata
from hachoir.parser import createParser
import olefile
from tika import parser as tika_parser
import pymediainfo
import mutagen

def extract_pptx_metadata(file_path):
    metadata = {}
    # python-pptx
    try:
        prs = Presentation(file_path)
        # Core properties
        props = prs.core_properties
        for prop in dir(props):
            if not prop.startswith('_') and not callable(getattr(props, prop)):
                value = getattr(props, prop)
                if value:
                    metadata[f'core_{prop}'] = str(value)
        # Custom properties (if available)
        if hasattr(prs, 'custom_properties'):
            for prop, value in prs.custom_properties.items():
                metadata[f'custom_{prop}'] = str(value)
        # Extended properties (if available)
        if hasattr(prs, 'extended_properties'):
            for prop in dir(prs.extended_properties):
                if not prop.startswith('_') and not callable(getattr(prs.extended_properties, prop)):
                    value = getattr(prs.extended_properties, prop)
                    if value:
                        metadata[f'extended_{prop}'] = str(value)
    except Exception:
        pass
    # olefile (for legacy Office)
    try:
        if olefile.isOleFile(file_path):
            ole = olefile.OleFileIO(file_path)
            for stream in ole.listdir():
                try:
                    data = ole.openstream(stream).read()
                    metadata[f'olefile_{"/".join(stream)}'] = str(data)
                except Exception:
                    continue
            ole.close()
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
