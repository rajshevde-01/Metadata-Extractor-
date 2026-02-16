
import exifread
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import piexif
from iptcinfo3 import IPTCInfo
from hachoir.metadata import extractMetadata
from hachoir.parser import createParser
from pyexiv2 import Image as PyExiv2Image
from tika import parser as tika_parser
import pymediainfo
import os

def extract_image_metadata(file_path):
    from collections import defaultdict
    field_sources = defaultdict(dict)
    # Try to extract XMP block explicitly if present
    try:
        with open(file_path, 'rb') as f:
            data = f.read()
            start = data.find(b'<x:xmpmeta')
            end = data.find(b'</x:xmpmeta')
            if start != -1 and end != -1:
                xmp_block = data[start:end+12].decode(errors='replace')
                field_sources['XMP_block']['raw'] = xmp_block
    except Exception:
        pass
    # exifread
    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f, details=True)
            for tag in tags:
                field_sources[tag]['exifread'] = str(tags[tag])
    except Exception:
        pass
    # Pillow
    try:
        img = Image.open(file_path)
        exif_data = img._getexif()
        if exif_data:
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                field_sources[tag]['pillow'] = str(value)
    except Exception:
        pass
    # piexif
    try:
        exif_dict = piexif.load(file_path)
        for ifd in exif_dict:
            for tag in exif_dict[ifd]:
                field_name = f'{ifd}_{tag}'
                field_sources[field_name]['piexif'] = str(exif_dict[ifd][tag])
    except Exception:
        pass
    # IPTCInfo3 (only works for JPEG)
    try:
        info = IPTCInfo(file_path, force=True)
        for key in info:
            field_sources[key]['iptcinfo3'] = str(info[key])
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
                            field_sources[k.strip()]['hachoir'] = v.strip()
    except Exception:
        pass
    # pyexiv2
    try:
        img = PyExiv2Image(file_path)
        img.read_metadata()
        for key, value in img.exif_items():
            field_sources[key]['pyexiv2_exif'] = str(value)
        for key, value in img.iptc_items():
            field_sources[key]['pyexiv2_iptc'] = str(value)
        for key, value in img.xmp_items():
            field_sources[key]['pyexiv2_xmp'] = str(value)
    except Exception:
        pass
    # pymediainfo (for audio/video/image info)
    try:
        mi = pymediainfo.MediaInfo.parse(file_path)
        for track in mi.tracks:
            for key, value in track.to_data().items():
                field_sources[f'{track.track_type}_{key}']['pymediainfo'] = str(value)
    except Exception:
        pass
    # Tika (universal fallback)
    try:
        parsed = tika_parser.from_file(file_path)
        if 'metadata' in parsed:
            for k, v in parsed['metadata'].items():
                field_sources[k]['tika'] = str(v)
    except Exception:
        pass
    # File system times
    try:
        stat = os.stat(file_path)
        field_sources['created_time']['os'] = stat.st_ctime
        field_sources['modified_time']['os'] = stat.st_mtime
    except Exception:
        pass
    # Always include file system attributes as fallback
    try:
        stat = os.stat(file_path)
        field_sources['file_size']['os'] = stat.st_size
        field_sources['created_time']['os'] = stat.st_ctime
        field_sources['modified_time']['os'] = stat.st_mtime
    except Exception:
        pass
    # Now, build a result with all sources for each field
    return {k: v for k, v in field_sources.items() if any(v.values())}
