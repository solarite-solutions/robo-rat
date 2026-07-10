#!/usr/bin/env python3
"""
Blank hot-cue names on AIFF/MP3 files tagged by Mixed In Key and/or Serato.
Cue positions and colors are preserved — only the text labels are cleared.

Handles both:
  - GEOB:CuePoints       (Mixed In Key's native JSON format)
  - GEOB:Serato Markers2 (Serato's binary format)

Usage:
    python3 blank_cue_names.py /path/to/folder
"""
import sys
import os
import glob
import base64
import json
import struct
import io
from mutagen.aiff import AIFF
from mutagen.mp3 import MP3


def blank_mik_cuepoints(tags):
    """Blank names in Mixed In Key's GEOB:CuePoints frame. Returns count blanked."""
    if 'GEOB:CuePoints' not in tags:
        return 0
    geob = tags['GEOB:CuePoints']
    data = json.loads(base64.b64decode(geob.data))
    n = 0
    for cue in data.get('cues', []):
        if cue.get('name'):
            cue['name'] = ''
            n += 1
    geob.data = base64.encodebytes(json.dumps(data, separators=(',', ':')).encode('utf-8'))
    return n


def blank_serato_markers2(tags):
    """Blank names in Serato Markers2 frame. Returns count blanked."""
    if 'GEOB:Serato Markers2' not in tags:
        return 0
    geob = tags['GEOB:Serato Markers2']
    raw = geob.data
    header = raw[:2]
    body = base64.b64decode(raw[2:].replace(b'\n', b''))
    stream = io.BytesIO(body)
    out = bytearray(stream.read(2))  # inner version header
    n = 0
    while True:
        type_bytes = bytearray()
        while True:
            b = stream.read(1)
            if not b or b == b'\x00':
                break
            type_bytes.append(b[0])
        if not type_bytes:
            out += b'\x00' + stream.read()
            break
        length_bytes = stream.read(4)
        (length,) = struct.unpack('>I', length_bytes)
        payload = stream.read(length)
        if type_bytes.decode('latin1', errors='replace') == 'CUE':
            # CUE payload: 12-byte fixed prefix (flags/index/position/color/sep)
            # followed by a null-terminated UTF-8 name.
            new_payload = bytes(payload[:12]) + b'\x00'
            out += type_bytes + b'\x00' + struct.pack('>I', len(new_payload)) + new_payload
            n += 1
        else:
            out += type_bytes + b'\x00' + length_bytes + payload
    # Pad back to original size so the frame length doesn't shrink
    if len(out) < len(body):
        out += b'\x00' * (len(body) - len(out))
    geob.data = header + base64.encodebytes(bytes(out))
    return n


def process(path):
    try:
        ext = path.lower()
        if ext.endswith(('.aiff', '.aif')):
            audio = AIFF(path)
        elif ext.endswith('.mp3'):
            audio = MP3(path)
        else:
            print(f'  skip (unsupported): {os.path.basename(path)}')
            return
        if audio.tags is None:
            print(f'  no tags: {os.path.basename(path)}')
            return
        mik = blank_mik_cuepoints(audio.tags)
        srt = blank_serato_markers2(audio.tags)
        if mik or srt:
            audio.save()
            print(f'  blanked {mik} MIK / {srt} Serato names: {os.path.basename(path)}')
        else:
            print(f'  no cue frames: {os.path.basename(path)}')
    except Exception as e:
        print(f'  ERROR on {os.path.basename(path)}: {e}')


def main():
    if len(sys.argv) < 2:
        print('Usage: python3 blank_cue_names.py /path/to/folder')
        sys.exit(1)
    folder = os.path.expanduser(sys.argv[1])
    patterns = ['*.aiff', '*.aif', '*.AIFF', '*.AIF', '*.mp3', '*.MP3']
    files = sorted(set(p for pat in patterns for p in glob.glob(os.path.join(folder, pat))))
    print(f'Found {len(files)} file(s) in {folder}')
    for f in files:
        process(f)
    print('Done.')


if __name__ == '__main__':
    main()
