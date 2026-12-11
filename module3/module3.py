"""Module 3: integrated working implementation.
Datasets, checkpoints and saved results remain in their existing folders.
Sections retain component prefixes to preserve existing imports and model files.
"""
from __future__ import annotations
from pathlib import Path as _BootstrapPath
import sys as _bootstrap_sys
_root = _BootstrapPath(__file__).resolve().parents[1]
if str(_root) not in _bootstrap_sys.path: _bootstrap_sys.path.insert(0, str(_root))
from module4 import module4 as _compat
_compat.install()

import math as ctc_iso_decoder__math
import string as ctc_iso_decoder__string
import numpy as ctc_iso_decoder__np
ctc_iso_decoder__ALPHABET = [''] + list(ctc_iso_decoder__string.ascii_uppercase + ctc_iso_decoder__string.digits)
ctc_iso_decoder__LETTERS = tuple(range(1, 27))
ctc_iso_decoder__DIGITS = tuple(range(27, 37))
ctc_iso_decoder__U = ctc_iso_decoder__ALPHABET.index('U')
ctc_iso_decoder__NEG = -ctc_iso_decoder__math.inf

def ctc_iso_decoder__add(a, b):
    if a == ctc_iso_decoder__NEG:
        return b
    if b == ctc_iso_decoder__NEG:
        return a
    return max(a, b) + ctc_iso_decoder__math.log1p(ctc_iso_decoder__math.exp(-abs(a - b)))

def ctc_iso_decoder__character_groups(characters):
    groups = [[] for _ in ctc_iso_decoder__ALPHABET]
    groups[0] = [0]
    for i, char in enumerate(characters[1:], 1):
        if char in {' ', '-', '\t', '\n'}:
            groups[0].append(i)
        elif len(char) == 1 and char in ctc_iso_decoder__string.ascii_letters + ctc_iso_decoder__string.digits:
            groups[ctc_iso_decoder__ALPHABET.index(char.upper())].append(i)
    return groups

def ctc_iso_decoder__collapse_probabilities(raw, groups):
    raw = ctc_iso_decoder__np.asarray(raw, dtype=ctc_iso_decoder__np.float64)
    if raw.ndim != 2 or not ctc_iso_decoder__np.isfinite(raw).all() or raw.min() < 0:
        raise ValueError('Expected finite nonnegative CTC probabilities')
    if not ctc_iso_decoder__np.allclose(raw.sum(1), 1, atol=0.002):
        raise ValueError('Model output is not a probability distribution')
    return ctc_iso_decoder__np.column_stack([raw[:, indices].sum(1) if indices else ctc_iso_decoder__np.zeros(len(raw)) for indices in groups])

def ctc_iso_decoder__decode_iso_candidates(probabilities, beam_size=32, top_characters=5):
    p = ctc_iso_decoder__np.asarray(probabilities, dtype=ctc_iso_decoder__np.float64)
    if p.ndim != 2 or p.shape[1] != 37 or (not ctc_iso_decoder__np.isfinite(p).all()) or (p.min() < 0):
        raise ValueError('Need time x 37 probability array')
    if beam_size < 1 or top_characters < 1:
        raise ValueError('Invalid beam budget')
    beams = {(): [0.0, ctc_iso_decoder__NEG]}
    for timestep in p:
        log = ctc_iso_decoder__np.log(ctc_iso_decoder__np.maximum(timestep, 1e-45))
        updated = {}
        letter_order = sorted(ctc_iso_decoder__LETTERS, key=lambda i: -timestep[i])[:top_characters]
        digit_order = sorted(ctc_iso_decoder__DIGITS, key=lambda i: -timestep[i])[:top_characters]
        for prefix, (blank, nonblank) in beams.items():
            total = ctc_iso_decoder__add(blank, nonblank)
            current = updated.setdefault(prefix, [ctc_iso_decoder__NEG, ctc_iso_decoder__NEG])
            current[0] = ctc_iso_decoder__add(current[0], total + float(log[0]))
            if prefix:
                current[1] = ctc_iso_decoder__add(current[1], nonblank + float(log[prefix[-1]]))
            n = len(prefix)
            allowed = letter_order if n < 3 else [ctc_iso_decoder__U] if n == 3 else digit_order if n < 11 else []
            for char in allowed:
                if timestep[char] < 1e-12:
                    continue
                base = blank if prefix and prefix[-1] == char else total
                next_prefix = prefix + (char,)
                target = updated.setdefault(next_prefix, [ctc_iso_decoder__NEG, ctc_iso_decoder__NEG])
                target[1] = ctc_iso_decoder__add(target[1], base + float(log[char]))
        beams = dict(sorted(updated.items(), key=lambda kv: ctc_iso_decoder__add(*kv[1]), reverse=True)[:beam_size])
    full = [(prefix, ctc_iso_decoder__add(*value)) for prefix, value in beams.items() if len(prefix) == 11]
    return [dict(text=''.join((ctc_iso_decoder__ALPHABET[i] for i in prefix)), sequence_log_probability=score, evidence_score=min(1.0, ctc_iso_decoder__math.exp(score / 11)), confidence_calibrated=False, decoder='CTC format grammar; no checksum ranking; no text substitution') for prefix, score in sorted(full, key=lambda x: -x[1]) if ctc_iso_decoder__math.isfinite(score)]

def ctc_iso_decoder__decode_iso(probabilities, beam_size=32, top_characters=5):
    candidates = ctc_iso_decoder__decode_iso_candidates(probabilities, beam_size, top_characters)
    return candidates[0] if candidates else None

class ctc_iso_decoder__NeuralISOReader:

    def __init__(self, rapid_engine):
        self.recognizer = rapid_engine.engine._load_rec_model()
        self.groups = ctc_iso_decoder__character_groups(self.recognizer.postprocess_op.character)

    def probabilities(self, image):
        import cv2
        if image.ndim == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        rec = self.recognizer
        ratio = max(rec.rec_image_shape[2] / rec.rec_image_shape[1], image.shape[1] / image.shape[0])
        tensor = rec.resize_norm_img(image, ratio)[None].astype(ctc_iso_decoder__np.float32)
        raw = ctc_iso_decoder__np.asarray(rec.session(tensor))
        greedy = rec.postprocess_op(raw, False)[0][0]
        return (ctc_iso_decoder__collapse_probabilities(raw[0], self.groups), dict(text=greedy[0], score=float(greedy[1])))
_compat.publish('module3.ctc_iso_decoder', globals())
from collections import Counter as prepare_dataset__Counter
import hashlib as prepare_dataset__hashlib
import json as prepare_dataset__json
import os as prepare_dataset__os
from pathlib import Path as prepare_dataset__Path
import re as prepare_dataset__re
import shutil as prepare_dataset__shutil
import numpy as prepare_dataset__np
from PIL import Image as prepare_dataset__Image
import yaml as prepare_dataset__yaml
prepare_dataset__ROOT = prepare_dataset__Path(str(_root / 'module3\\prepare_dataset.py')).resolve().parents[1]
prepare_dataset__LOCAL = prepare_dataset__ROOT / 'datasets/mod3/yolo/yolo'
prepare_dataset__META = prepare_dataset__ROOT / 'module3/outputs/source_metadata/files'
prepare_dataset__OUT = prepare_dataset__ROOT / 'datasets/mod3/prepared/trudi_gate_v1'
prepare_dataset__NAMES = ['container', 'tank_container', 'trailer', 'id_text', 'logo']

def prepare_dataset__polygon_box(points, width, height):
    points = prepare_dataset__np.asarray(points, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 2 or (not prepare_dataset__np.isfinite(points).all()):
        raise ValueError('Malformed polygon')
    x0, y0 = points.min(axis=0)
    x1, y1 = points.max(axis=0)
    clipped = x0 < 0 or y0 < 0 or x1 > width or (y1 > height)
    x0, x1 = prepare_dataset__np.clip([x0, x1], 0, width)
    y0, y1 = prepare_dataset__np.clip([y0, y1], 0, height)
    if x1 <= x0 or y1 <= y0:
        raise ValueError('Empty polygon bounding box')
    return ([(x0 + x1) / 2 / width, (y0 + y1) / 2 / height, (x1 - x0) / width, (y1 - y0) / height], bool(clipped))

def prepare_dataset__remap_line(line, mapping):
    old, *coords = line.split()
    if int(old) not in mapping or mapping[int(old)] not in prepare_dataset__NAMES[:3]:
        raise ValueError('Unverified transport-unit class')
    return f'{prepare_dataset__NAMES.index(mapping[int(old)])} ' + ' '.join(coords)

def prepare_dataset__prepare():
    verified = prepare_dataset__json.loads(_compat.read_text(prepare_dataset__ROOT / 'module3/outputs/class_mapping_verification.json'))
    if verified['status'] != 'verified_split_specific_mapping' or verified['errors']:
        raise ValueError('Verify all original unit boxes before preparing labels')
    original = {}
    for path in (prepare_dataset__META / 'labelme').rglob('*.json'):
        if path.name.endswith('.source.json'):
            continue
        split = path.parent.name
        key = (split, path.stem)
        if key in original:
            raise ValueError(f'Duplicate original annotation for {key}')
        original[key] = path
    expected = {(s, p.stem) for s in ['train', 'val', 'test'] for p in (prepare_dataset__LOCAL / s / 'images').glob('*.jpg')}
    if set(original) != expected:
        raise ValueError(f'Original annotation/image mismatch: missing={len(expected - set(original))}, extra={len(set(original) - expected)}')
    counts, clipping, methods, manifest, ocr = ({}, prepare_dataset__Counter(), prepare_dataset__Counter(), [], [])
    for split in ['train', 'val', 'test']:
        tally = prepare_dataset__Counter()
        mapping = {int(k): v for k, v in verified['class_names_by_split'][split].items()}
        for folder in ['images', 'labels']:
            (prepare_dataset__OUT / folder / split).mkdir(parents=True, exist_ok=True)
        for _, stem in sorted((k for k in expected if k[0] == split)):
            image = prepare_dataset__LOCAL / split / 'images' / f'{stem}.jpg'
            annotation = original[split, stem]
            d = prepare_dataset__json.loads(_compat.read_text(annotation))
            with prepare_dataset__Image.open(image) as im:
                width, height = im.size
            if (width, height) != (d['imageWidth'], d['imageHeight']) or prepare_dataset__Path(d['imagePath']).stem != stem:
                raise ValueError(f'Original annotation dimensions/name mismatch: {stem}')
            lines = [prepare_dataset__remap_line(line, mapping) for line in _compat.read_text(prepare_dataset__LOCAL / split / 'labels' / f'{stem}.txt').splitlines() if line.strip()]
            for index, shape in enumerate(d['shapes']):
                name = shape['label']
                if name not in prepare_dataset__NAMES:
                    raise ValueError(f'Unknown source label: {name}')
                if name not in ['id_text', 'logo']:
                    continue
                box, clipped = prepare_dataset__polygon_box(shape['points'], width, height)
                clipping[name] += int(clipped)
                lines.append(f'{prepare_dataset__NAMES.index(name)} ' + ' '.join((f'{v:.8f}' for v in box)))
                if name == 'id_text':
                    text = str(shape.get('description', '')).strip()
                    readable = bool(text and '#' not in text and ('?' not in text))
                    ocr.append(dict(split=split, image_stem=stem, shape_index=index, polygon=shape['points'], normalized_bbox=box, transcription=text, recognition_evaluable=readable, iso6346_format_candidate=bool(prepare_dataset__re.fullmatch('[A-Z]{3}[UJZ][0-9]{7}', text.upper())) if readable else False))
            for line in lines:
                tally[prepare_dataset__NAMES[int(line.split()[0])]] += 1
            target_label = prepare_dataset__OUT / 'labels' / split / f'{stem}.txt'
            text = '\n'.join(lines) + '\n' if lines else ''
            target_label.write_text(text, encoding='utf-8', newline='\n')
            target_image = prepare_dataset__OUT / 'images' / split / image.name
            if not target_image.exists():
                try:
                    prepare_dataset__os.link(image, target_image)
                    methods['hard_link'] += 1
                except OSError:
                    prepare_dataset__shutil.copyfile(_compat.source_path(image), target_image)
                    methods['copy'] += 1
            else:
                if not prepare_dataset__os.path.samefile(image, target_image):
                    if prepare_dataset__hashlib.sha256(_compat.read_bytes(image)).digest() != prepare_dataset__hashlib.sha256(_compat.read_bytes(target_image)).digest():
                        raise ValueError(f'Existing prepared image differs: {target_image}')
                methods['verified_existing'] += 1
            manifest.append(dict(split=split, stem=stem, source_annotation=str(annotation.relative_to(prepare_dataset__ROOT)), source_annotation_sha256=prepare_dataset__hashlib.sha256(_compat.read_bytes(annotation)).hexdigest(), original_label_sha256=prepare_dataset__hashlib.sha256(_compat.read_bytes(prepare_dataset__LOCAL / split / 'labels' / f'{stem}.txt')).hexdigest(), prepared_label_sha256=prepare_dataset__hashlib.sha256(_compat.read_bytes(target_label)).hexdigest(), boxes=len(lines)))
        counts[split] = dict(tally)
    config = dict(path=prepare_dataset__OUT.resolve().as_posix(), train='images/train', val='images/val', test='images/test', names={i: name for i, name in enumerate(prepare_dataset__NAMES)})
    (prepare_dataset__OUT / 'data.yaml').write_text(prepare_dataset__yaml.safe_dump(config, sort_keys=False), encoding='utf-8')
    (prepare_dataset__OUT / 'ocr_annotations.jsonl').write_text(''.join((prepare_dataset__json.dumps(row) + '\n' for row in ocr)), encoding='utf-8')
    (prepare_dataset__OUT / 'provenance.json').write_text(prepare_dataset__json.dumps(manifest, indent=2), encoding='utf-8')
    report = dict(status='prepared_for_detector_baseline; scene-level leakage review pending', canonical_classes=prepare_dataset__NAMES, images=len(expected), boxes_by_split=counts, original_ids_by_split=verified['class_names_by_split'], clipped_boxes=dict(clipping), image_storage=dict(methods), text_regions=len(ocr), readable_text_regions=sum((row['recognition_evaluable'] for row in ocr)), plate_class_available=False, source_url='https://cloud.uni-hamburg.de/s/82omXqGMLWF8T2c', licence='CC BY-SA 4.0, as stated by the official TRUDI repository', cautions=['ID text can include non-container transportation units; validate extracted codes separately.', 'Unreadable text regions are retained for detection but excluded from recognition scoring.', 'Axis-aligned boxes enclose source polygons; no invented vehicle-plate annotations.', 'Image hard links share original bytes: do not edit prepared or original image files.', 'Image correspondence uses filenames, dimensions and verified unit-box geometry, not all remote image hashes.', 'Original published class totals differ from current downloaded annotation export totals.'])
    (prepare_dataset__OUT / 'preparation_report.json').write_text(prepare_dataset__json.dumps(report, indent=2), encoding='utf-8')
    (prepare_dataset__OUT / 'ATTRIBUTION.md').write_text('# TRUDI-derived detection labels\n\nSource: https://github.com/egulsoylu/trudi\n\nTRUDI © 2025 Emre Gülsoylu. Dataset licence: CC BY-SA 4.0.\nhttps://creativecommons.org/licenses/by-sa/4.0/\n\nCite Gülsoylu et al., TRUDI and TITUS, BMVC 2025.\n\nChanges: canonical class IDs across splits; ID-text/logo polygons converted to axis-aligned boxes; source train/val/test membership preserved. Original annotations and images remain untouched.\n', encoding='utf-8')
    print(prepare_dataset__json.dumps(report, indent=2))
    return report

def prepare_dataset__cli():
    prepare_dataset__prepare()
_compat.publish('module3.prepare_dataset', globals())
import hashlib as download_rapid_models__hashlib
import json as download_rapid_models__json
from pathlib import Path as download_rapid_models__Path
import requests as download_rapid_models__requests
from prepare_dataset import ROOT as download_rapid_models__ROOT
download_rapid_models__MODELS = {'ch_PP-OCRv5_det_mobile.onnx': ('det', '4d97c44a20d30a81aad087d6a396b08f786c4635742afc391f6621f5c6ae78ae'), 'en_PP-OCRv5_rec_mobile.onnx': ('rec', 'c3461add59bb4323ecba96a492ab75e06dda42467c9e3d0c18db5d1d21924be8')}
download_rapid_models__SERVER_MODEL = {'ch_PP-OCRv5_rec_server.onnx': ('rec', 'e09385400eaaaef34ceff54aeb7c4f0f1fe014c27fa8b9905d4709b65746562a')}
download_rapid_models__V6_MODEL = {'PP-OCRv6_rec_small.onnx': ('rec', '6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884')}

def download_rapid_models__main(server=False, v6=False):
    out = download_rapid_models__ROOT / 'module3/models/rapidocr'
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for name, (task, expected) in (download_rapid_models__MODELS | (download_rapid_models__SERVER_MODEL if server else {}) | (download_rapid_models__V6_MODEL if v6 else {})).items():
        model_version = 'PP-OCRv6' if name.startswith('PP-OCRv6') else 'PP-OCRv5'
        url = f'https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/{model_version}/{task}/{name}'
        target = out / name
        if not target.exists() or download_rapid_models__hashlib.sha256(_compat.read_bytes(target)).hexdigest() != expected:
            part = out / (name + '.part')
            with download_rapid_models__requests.get(url, stream=True, timeout=60) as response:
                response.raise_for_status()
                with part.open('wb') as f:
                    for chunk in response.iter_content(1024 * 1024):
                        f.write(chunk)
            if download_rapid_models__hashlib.sha256(_compat.read_bytes(part)).hexdigest() != expected:
                raise ValueError('Upstream model hash mismatch')
            part.replace(target)
        records.append(dict(file=name, url=url, sha256=expected, upstream_sha256_verified=True, bytes=target.stat().st_size))
        print(f'Verified {name}: {target.stat().st_size} bytes', flush=True)
    previous = out / 'sources.json'
    known = {r['file']: r for r in download_rapid_models__json.loads(_compat.read_text(previous))} if previous.exists() else {}
    known.update({r['file']: r for r in records})
    records = [r for r in known.values() if (out / r['file']).exists() and download_rapid_models__hashlib.sha256(_compat.read_bytes(out / r['file'])).hexdigest() == r['sha256']]
    previous.write_text(download_rapid_models__json.dumps(records, indent=2))

def download_rapid_models__cli():
    import argparse as download_rapid_models__argparse
    download_rapid_models__p = download_rapid_models__argparse.ArgumentParser()
    download_rapid_models__p.add_argument('--server', action='store_true')
    download_rapid_models__p.add_argument('--v6', action='store_true')
    download_rapid_models__a = download_rapid_models__p.parse_args()
    download_rapid_models__main(download_rapid_models__a.server, download_rapid_models__a.v6)
_compat.publish('module3.download_rapid_models', globals())
import re as iso6346__re
import string as iso6346__string
iso6346__LETTERS = dict(zip(iso6346__string.ascii_uppercase, [v for v in range(10, 39) if v % 11]))
iso6346__ASCII_UPPER = str.maketrans(iso6346__string.ascii_lowercase, iso6346__string.ascii_uppercase)
iso6346__BODY = iso6346__re.compile('[A-Z]{3}[UJZ][0-9]{6}\\Z', iso6346__re.ASCII)
iso6346__FULL = iso6346__re.compile('[A-Z]{3}[UJZ][0-9]{7}\\Z', iso6346__re.ASCII)

def iso6346__normalize(text):
    return iso6346__re.sub('[\\s-]+', '', str(text).translate(iso6346__ASCII_UPPER))

def iso6346__check_digit(body):
    body = iso6346__normalize(body)
    if not iso6346__BODY.fullmatch(body):
        raise ValueError('Need 3 owner letters, U/J/Z category, and 6 serial digits')
    total = sum(((int(c) if c.isdigit() else iso6346__LETTERS[c]) * 2 ** i for i, c in enumerate(body)))
    return total % 11 % 10

def iso6346__validate(text):
    code = iso6346__normalize(text)
    format_valid = bool(iso6346__FULL.fullmatch(code))
    expected = iso6346__check_digit(code[:10]) if format_valid else None
    checksum_valid = format_valid and expected == int(code[-1])
    return dict(raw_text=str(text), normalized=code, format_valid=format_valid, check_digit_valid=checksum_valid, expected_check_digit=expected, reason='valid_format_and_check_digit' if checksum_valid else 'check_digit_mismatch' if format_valid else 'not_iso6346_format', owner_prefix=code[:3] if format_valid else None, equipment_category=code[3] if format_valid else None, freight_container_candidate=bool(checksum_valid and code[3] == 'U'), owner_registration='not_checked', manifest_authorization='not_checked', gate_clearance='not_evaluated')
_compat.publish('module3.iso6346', globals())
from pathlib import Path as ocr_engine__Path
import hashlib as ocr_engine__hashlib
import json as ocr_engine__json
import os as ocr_engine__os
import string as ocr_engine__string
import time as ocr_engine__time
import math as ocr_engine__math
import cv2 as ocr_engine__cv2
import numpy as ocr_engine__np
from prepare_dataset import ROOT as ocr_engine__ROOT
from iso6346 import normalize as ocr_engine__normalize, validate as ocr_engine__validate
ocr_engine__MODEL_DIR = ocr_engine__ROOT / 'module3/models/easyocr'
ocr_engine__USER_DIR = ocr_engine__ROOT / 'module3/runtime/easyocr/user_network'
ocr_engine__ALLOWLIST = ocr_engine__string.ascii_uppercase + ocr_engine__string.digits

def ocr_engine__stacked_view(gray, remove_seams=False, max_row_gap=3):
    """Optional row-strip layout for upright characters stacked vertically.

    Returns None when row segmentation is not plausible. This is a documented
    heuristic, not a learned orientation classifier or a guarantee of reading order.
    """
    height, width = gray.shape
    if height < width * 2.5 or width < 5:
        return None
    _, mask = ocr_engine__cv2.threshold(gray, 0, 255, ocr_engine__cv2.THRESH_BINARY + ocr_engine__cv2.THRESH_OTSU)
    if (mask > 0).mean() > 0.5:
        mask = 255 - mask
    if remove_seams:
        n, labels, stats, _ = ocr_engine__cv2.connectedComponentsWithStats(mask)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            if h > height * 0.5 and w < width * 0.35:
                mask[labels == i] = 0
    active = (mask > 0).sum(axis=1) >= max(2, int(width * 0.1))
    indices = ocr_engine__np.flatnonzero(active)
    if not len(indices):
        return None
    runs = []
    start = previous = int(indices[0])
    for index in indices[1:]:
        index = int(index)
        if index - previous > max_row_gap:
            runs.append((start, previous + 1))
            start = index
        previous = index
    runs.append((start, previous + 1))
    runs = [(a, b) for a, b in runs if max(3, width * 0.15) <= b - a <= width * 2.5]
    if not 4 <= len(runs) <= 16:
        return None
    pieces = []
    for a, b in runs:
        ink = mask[max(0, a - 1):min(height, b + 1)]
        columns = ocr_engine__np.flatnonzero((ink > 0).sum(axis=0))
        if not len(columns):
            continue
        piece = 255 - ink[:, max(0, int(columns[0]) - 1):min(width, int(columns[-1]) + 2)]
        ph, pw = piece.shape
        target_width = max(8, round(pw * 48 / ph))
        piece = ocr_engine__cv2.resize(piece, (target_width, 48), interpolation=ocr_engine__cv2.INTER_CUBIC)
        pieces.append(ocr_engine__cv2.copyMakeBorder(piece, 8, 8, 4, 4, ocr_engine__cv2.BORDER_CONSTANT, value=255))
    return ocr_engine__np.concatenate(pieces, axis=1) if len(pieces) >= 4 else None

class ocr_engine__LocalOCR:

    def __init__(self, download=False, word_refine=False, checkpoint=None):
        ocr_engine__MODEL_DIR.mkdir(parents=True, exist_ok=True)
        ocr_engine__USER_DIR.mkdir(parents=True, exist_ok=True)
        ocr_engine__os.environ['EASYOCR_MODULE_PATH'] = str(ocr_engine__ROOT / 'module3/runtime/easyocr')
        import torch
        import easyocr
        torch.set_num_threads(2)
        self.word_refine = word_refine
        self.reader = easyocr.Reader(['en'], gpu=False, detector=word_refine, recognizer=True, model_storage_directory=str(ocr_engine__MODEL_DIR), user_network_directory=str(ocr_engine__USER_DIR), download_enabled=download, recog_network='english_g2', verbose=False, quantize=checkpoint is None)
        adaptation = None
        if checkpoint is not None:
            checkpoint = ocr_engine__Path(checkpoint)
            self.reader.recognizer.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True))
            torch.ao.quantization.quantize_dynamic(self.reader.recognizer, dtype=torch.qint8, inplace=True)
            adaptation = dict(checkpoint=str(checkpoint.resolve()), sha256=ocr_engine__hashlib.sha256(_compat.read_bytes(checkpoint)).hexdigest(), quantized_for_inference=True)
        from easyocr.config import recognition_models, detection_models
        config = recognition_models['gen2']['english_g2']
        self.provenance = dict(engine='EasyOCR', version=easyocr.__version__, torch=torch.__version__, opencv=ocr_engine__cv2.__version__, recognizer='english_g2', detector_loaded=word_refine, gpu=False, model_url=config['url'], expected_upstream_md5=config['md5sum'], weights={p.name: ocr_engine__hashlib.sha256(_compat.read_bytes(p)).hexdigest() for p in ocr_engine__MODEL_DIR.glob('*.pth') if p.name == config['filename'] or (word_refine and p.name == detection_models['craft']['filename'])}, orientation_views=['0', '90', '180', '270', 'stacked_rows_when_plausible'], ranking=('confidence * min(length,11) / max(length,11)' if word_refine else 'confidence * min(length,11) / 11') + '; no checksum or ground-truth ranking', word_refinement='CRAFT subword boxes, left-to-right dominant-axis order or top-to-bottom vertical order, contiguous 1–12 token joins within one region' if word_refine else None, craft_parameters=dict(canvas_size=768, text_threshold=0.6, low_text=0.3, link_threshold=0.3, min_size=3) if word_refine else None, normalization='ASCII uppercasing and whitespace/hyphen removal only; no O/0 or I/1 substitution', adaptation=adaptation)
        if word_refine:
            self.provenance['word_detector_url'] = detection_models['craft']['url']
        if checkpoint is None:
            (ocr_engine__MODEL_DIR / ('provenance_refined.json' if word_refine else 'provenance.json')).write_text(ocr_engine__json.dumps(self.provenance, indent=2))

    def read(self, image, save_views=None):
        if image is None or image.size == 0:
            raise ValueError('Empty OCR region')
        started = ocr_engine__time.monotonic()
        gray = ocr_engine__cv2.cvtColor(image, ocr_engine__cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image.copy()
        scale = max(1.0, 32 / min(gray.shape))
        scale = min(scale, 1600 / max(gray.shape))
        if scale != 1:
            gray = ocr_engine__cv2.resize(gray, None, fx=scale, fy=scale, interpolation=ocr_engine__cv2.INTER_CUBIC)
        gray = ocr_engine__cv2.copyMakeBorder(gray, 3, 3, 3, 3, ocr_engine__cv2.BORDER_REPLICATE)
        views = [(str(angle), ocr_engine__np.ascontiguousarray(ocr_engine__np.rot90(gray, k))) for k, angle in enumerate([0, 90, 180, 270])]
        stack = ocr_engine__stacked_view(gray, remove_seams=self.word_refine)
        if stack is not None:
            views.append(('stacked_rows', stack))
        hypotheses = []
        if save_views:
            ocr_engine__Path(save_views).mkdir(parents=True, exist_ok=True)
        for orientation, view in views:
            if save_views:
                ocr_engine__cv2.imwrite(str(ocr_engine__Path(save_views) / (orientation + '.png')), view)
            results = self.reader.recognize(view, decoder='greedy', allowlist=ocr_engine__ALLOWLIST, detail=1, batch_size=1, workers=0, paragraph=False)
            for _, text, confidence in results:
                text = str(text)
                confidence = float(confidence)
                code = ocr_engine__normalize(text)
                hypotheses.append(dict(orientation=orientation, text=text, normalized=code, ocr_confidence=confidence, ranking_score=confidence * min(len(code), 11) / 11, validation=ocr_engine__validate(text)))
            if self.word_refine and orientation != 'stacked_rows':
                tokens = self.reader.readtext(view, decoder='greedy', allowlist=ocr_engine__ALLOWLIST, detail=1, batch_size=1, workers=0, paragraph=False, min_size=3, canvas_size=768, text_threshold=0.6, low_text=0.3, link_threshold=0.3, width_ths=0.3)
                tokens = [(box, str(text), float(conf)) for box, text, conf in tokens if ocr_engine__normalize(text)]
                if tokens:
                    centers = ocr_engine__np.array([ocr_engine__np.mean(ocr_engine__np.asarray(t[0]), axis=0) for t in tokens])
                    if view.shape[0] > 2.5 * view.shape[1]:
                        order = ocr_engine__np.argsort(centers[:, 1])
                    elif len(tokens) > 1:
                        _, _, vectors = ocr_engine__np.linalg.svd(centers - centers.mean(0), full_matrices=False)
                        axis = vectors[0]
                        if axis[0] < 0 or (abs(axis[0]) < 1e-08 and axis[1] < 0):
                            axis = -axis
                        order = ocr_engine__np.argsort(centers @ axis)
                    else:
                        order = [0]
                    ordered = [tokens[int(i)] for i in order][:12]
                    for start in range(len(ordered)):
                        for end in range(start + 1, min(start + 12, len(ordered)) + 1):
                            group = ordered[start:end]
                            text = ''.join((t[1] for t in group))
                            code = ocr_engine__normalize(text)
                            if not 2 <= len(code) <= 20:
                                continue
                            lengths = [max(1, len(ocr_engine__normalize(t[1]))) for t in group]
                            confidence = ocr_engine__math.exp(sum((w * ocr_engine__math.log(max(t[2], 1e-12)) for w, t in zip(lengths, group))) / sum(lengths))
                            hypotheses.append(dict(orientation=orientation + '_words', text=text, normalized=code, ocr_confidence=confidence, ranking_score=confidence * min(len(code), 11) / max(len(code), 11), validation=ocr_engine__validate(text), tokens=[dict(text=t[1], confidence=t[2], bbox=ocr_engine__np.asarray(t[0], dtype=float).tolist()) for t in group]))
        if self.word_refine:
            for h in hypotheses:
                n = len(h['normalized'])
                h['ranking_score'] = h['ocr_confidence'] * min(n, 11) / max(n, 11) if n else 0.0
        best = max(hypotheses, key=lambda h: h['ranking_score']) if hypotheses else dict(orientation=None, text='', normalized='', ocr_confidence=0.0, ranking_score=0.0, validation=ocr_engine__validate(''))
        unique_valid = sorted({h['normalized'] for h in hypotheses if h['validation']['freight_container_candidate']})
        return dict(primary=best, hypotheses=hypotheses, valid_freight_candidates=unique_valid, ambiguous_valid_candidates=len(unique_valid) > 1, elapsed_seconds=round(ocr_engine__time.monotonic() - started, 4), status='recognized_region_requires_manifest_and_confidence_review', gate_clearance='not_evaluated')

def ocr_engine__cli():
    import argparse as ocr_engine__argparse
    ocr_engine__p = ocr_engine__argparse.ArgumentParser()
    ocr_engine__p.add_argument('--download-models', action='store_true')
    ocr_engine__p.add_argument('--word-refine', action='store_true')
    ocr_engine__a = ocr_engine__p.parse_args()
    ocr_engine__engine = ocr_engine__LocalOCR(download=ocr_engine__a.download_models, word_refine=ocr_engine__a.word_refine)
    print(ocr_engine__json.dumps(ocr_engine__engine.provenance, indent=2))
_compat.publish('module3.ocr_engine', globals())
import hashlib as rapid_ocr_engine__hashlib
import json as rapid_ocr_engine__json
import math as rapid_ocr_engine__math
import time as rapid_ocr_engine__time
from pathlib import Path as rapid_ocr_engine__Path
import cv2 as rapid_ocr_engine__cv2
import numpy as rapid_ocr_engine__np
from prepare_dataset import ROOT as rapid_ocr_engine__ROOT
from iso6346 import normalize as rapid_ocr_engine__normalize, validate as rapid_ocr_engine__validate
from ocr_engine import stacked_view as rapid_ocr_engine__stacked_view
from download_rapid_models import MODELS as rapid_ocr_engine__MODELS, SERVER_MODEL as rapid_ocr_engine__SERVER_MODEL, V6_MODEL as rapid_ocr_engine__V6_MODEL

def rapid_ocr_engine__rotate_bound(image, angle):
    h, w = image.shape[:2]
    center = (w / 2, h / 2)
    matrix = rapid_ocr_engine__cv2.getRotationMatrix2D(center, angle, 1)
    c, s = (abs(matrix[0, 0]), abs(matrix[0, 1]))
    nw, nh = (int(h * s + w * c), int(h * c + w * s))
    matrix[0, 2] += nw / 2 - center[0]
    matrix[1, 2] += nh / 2 - center[1]
    return rapid_ocr_engine__cv2.warpAffine(image, matrix, (nw, nh), flags=rapid_ocr_engine__cv2.INTER_CUBIC, borderMode=rapid_ocr_engine__cv2.BORDER_REPLICATE)

def rapid_ocr_engine__join_tokens(boxes, texts, scores, portrait):
    if not len(texts):
        return []
    centers = rapid_ocr_engine__np.asarray([rapid_ocr_engine__np.mean(b, axis=0) for b in boxes])
    n = len(texts)
    if portrait:
        order = rapid_ocr_engine__np.argsort(centers[:, 1])
    elif n > 1:
        _, _, v = rapid_ocr_engine__np.linalg.svd(centers - centers.mean(0), full_matrices=False)
        axis = v[0]
        if axis[0] < 0:
            axis = -axis
        order = rapid_ocr_engine__np.argsort(centers @ axis)
    else:
        order = [0]
    tokens = [dict(text=str(texts[i]), confidence=float(scores[i]), bbox=rapid_ocr_engine__np.asarray(boxes[i], dtype=float).tolist()) for i in order[:12]]
    groups = []
    for start in range(len(tokens)):
        for end in range(start + 1, len(tokens) + 1):
            group = tokens[start:end]
            text = ''.join((t['text'] for t in group))
            if not 2 <= len(rapid_ocr_engine__normalize(text)) <= 20:
                continue
            lengths = [max(1, len(rapid_ocr_engine__normalize(t['text']))) for t in group]
            confidence = rapid_ocr_engine__math.exp(sum((w * rapid_ocr_engine__math.log(max(t['confidence'], 1e-12)) for w, t in zip(lengths, group))) / sum(lengths))
            groups.append((text, confidence, group))
    return groups

class rapid_ocr_engine__RapidLocalOCR:

    def __init__(self, rec_variant='mobile'):
        if rec_variant not in {'mobile', 'server', 'v6small'}:
            raise ValueError('Unknown recognizer variant')
        from importlib.metadata import version
        from rapidocr import RapidOCR
        from rapidocr.utils.typings import OCRVersion, ModelType, LangDet, LangRec
        folder = rapid_ocr_engine__ROOT / 'module3/models/rapidocr'
        rec_file = {'mobile': 'en_PP-OCRv5_rec_mobile.onnx', 'server': 'ch_PP-OCRv5_rec_server.onnx', 'v6small': 'PP-OCRv6_rec_small.onnx'}[rec_variant]
        required = {k: v for k, v in rapid_ocr_engine__MODELS.items() if v[0] == 'det'} | (rapid_ocr_engine__V6_MODEL if rec_variant == 'v6small' else rapid_ocr_engine__SERVER_MODEL) if rec_variant != 'mobile' else rapid_ocr_engine__MODELS
        for name, (_, expected) in required.items():
            path = folder / name
            if not path.exists() or rapid_ocr_engine__hashlib.sha256(_compat.read_bytes(path)).hexdigest() != expected:
                raise ValueError('Missing or invalid local model; run download_rapid_models.py' + (' --server' if rec_variant == 'server' else '') + ' explicitly')
        self.engine = RapidOCR(params={'Global.use_cls': False, 'Global.text_score': 0.0, 'Global.log_level': 'error', 'Global.model_root_dir': str(folder), 'Global.use_preprocess_img': False, 'Global.use_vertical_padding': False, 'Det.ocr_version': OCRVersion.PPOCRV5, 'Det.model_type': ModelType.MOBILE, 'Det.lang_type': LangDet.CH, 'Det.model_path': str(folder / 'ch_PP-OCRv5_det_mobile.onnx'), 'Det.limit_type': 'max', 'Det.limit_side_len': 736, 'Rec.ocr_version': OCRVersion.PPOCRV6 if rec_variant == 'v6small' else OCRVersion.PPOCRV5, 'Rec.model_type': ModelType.SMALL if rec_variant == 'v6small' else ModelType.SERVER if rec_variant == 'server' else ModelType.MOBILE, 'Rec.lang_type': LangRec.CH if rec_variant == 'server' else LangRec.EN, 'Rec.model_path': str(folder / rec_file), 'EngineConfig.onnxruntime.intra_op_num_threads': 2, 'EngineConfig.onnxruntime.inter_op_num_threads': 1})
        self.provenance = dict(engine='RapidOCR', version=version('rapidocr'), runtime=version('onnxruntime'), models=[r for r in rapid_ocr_engine__json.loads(_compat.read_text(folder / 'sources.json')) if r['file'] in required], recognizer_variant=rec_variant, gpu=False, orientation_views=list(range(0, 360, 45)), stacked_row_gaps=[1, 3], ranking='confidence * min(length,11) / max(length,11); no checksum/expected label ranking', model_training_on_project_data=False, annotation_polygons_used=False, character_repair=False, word_grouping='Contiguous geometric-order token joins within one region; max12 tokens', confidence_calibrated=False)

    def read(self, image, save_views=None):
        if image is None or image.size == 0:
            raise ValueError('Empty OCR image')
        started = rapid_ocr_engine__time.monotonic()
        gray = rapid_ocr_engine__cv2.cvtColor(image, rapid_ocr_engine__cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image.copy()
        scale = min(max(1.0, 32 / min(gray.shape)), 1600 / max(gray.shape))
        if scale != 1:
            gray = rapid_ocr_engine__cv2.resize(gray, None, fx=scale, fy=scale, interpolation=rapid_ocr_engine__cv2.INTER_CUBIC)
        gray = rapid_ocr_engine__cv2.copyMakeBorder(gray, 3, 3, 3, 3, rapid_ocr_engine__cv2.BORDER_REPLICATE)
        views = []
        for angle in range(0, 360, 45):
            view = rapid_ocr_engine__np.ascontiguousarray(rapid_ocr_engine__np.rot90(gray, angle // 90)) if angle % 90 == 0 else rapid_ocr_engine__rotate_bound(gray, angle)
            views.append((str(angle), view, True))
            if angle % 90 == 0 and view.shape[0] > view.shape[1] * 2.5:
                for gap in [1, 3]:
                    stack = rapid_ocr_engine__stacked_view(view, remove_seams=True, max_row_gap=gap)
                    if stack is not None:
                        views.append((f'{angle}_stacked_gap{gap}', stack, False))
        hypotheses = []

        def add(orientation, text, confidence, tokens=None):
            code = rapid_ocr_engine__normalize(text)
            n = len(code)
            hypotheses.append(dict(orientation=orientation, text=text, normalized=code, ocr_confidence=float(confidence), ranking_score=float(confidence) * min(n, 11) / max(n, 11) if n else 0.0, validation=rapid_ocr_engine__validate(text), tokens=tokens))
        for name, view, detect in views:
            if save_views:
                rapid_ocr_engine__Path(save_views).mkdir(parents=True, exist_ok=True)
                rapid_ocr_engine__cv2.imwrite(str(rapid_ocr_engine__Path(save_views) / (name + '.png')), view)
            result = self.engine(view, use_det=False, use_cls=False, use_rec=True)
            for text, score in zip(result.txts or [], result.scores or []):
                add(name, str(text), float(score))
            if detect:
                result = self.engine(view, use_det=True, use_cls=False, use_rec=True)
                if result.txts is not None and result.boxes is not None:
                    for text, score, tokens in rapid_ocr_engine__join_tokens(result.boxes, result.txts, result.scores, view.shape[0] > view.shape[1] * 2.5):
                        add(name + '_words', text, score, tokens)
        primary = max(hypotheses, key=lambda h: h['ranking_score']) if hypotheses else dict(orientation=None, text='', normalized='', ocr_confidence=0.0, ranking_score=0.0, validation=rapid_ocr_engine__validate(''))
        valid = sorted({h['normalized'] for h in hypotheses if h['validation']['freight_container_candidate']})
        return dict(primary=primary, hypotheses=hypotheses, valid_freight_candidates=valid, ambiguous_valid_candidates=len(valid) > 1, elapsed_seconds=round(rapid_ocr_engine__time.monotonic() - started, 4), status='recognized_region_requires_manifest_and_confidence_review', gate_clearance='not_evaluated')
_compat.publish('module3.rapid_ocr_engine', globals())
import hashlib as download_v6_training_weights__hashlib
import json as download_v6_training_weights__json
import requests as download_v6_training_weights__requests
from prepare_dataset import ROOT as download_v6_training_weights__ROOT
download_v6_training_weights__TARGET = download_v6_training_weights__ROOT / 'module3/models/rapidocr/PP-OCRv6_rec_small.pth'
download_v6_training_weights__EXPECTED = '0107b2ad694ccc9b1db7cf9ed3ffbc93d1795d9e08d9cf823127243a87bce516'
download_v6_training_weights__URL = 'https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/torch/PP-OCRv6/rec/PP-OCRv6_rec_small.pth'

def download_v6_training_weights__main():
    if not download_v6_training_weights__TARGET.exists() or download_v6_training_weights__hashlib.sha256(_compat.read_bytes(download_v6_training_weights__TARGET)).hexdigest() != download_v6_training_weights__EXPECTED:
        part = download_v6_training_weights__TARGET.with_suffix('.pth.part')
        with download_v6_training_weights__requests.get(download_v6_training_weights__URL, stream=True, timeout=60) as response:
            response.raise_for_status()
            with part.open('wb') as output:
                for block in response.iter_content(1024 * 1024):
                    output.write(block)
        if download_v6_training_weights__hashlib.sha256(_compat.read_bytes(part)).hexdigest() != download_v6_training_weights__EXPECTED:
            raise ValueError('Weight hash mismatch')
        part.replace(download_v6_training_weights__TARGET)
    download_v6_training_weights__TARGET.with_suffix('.source.json').write_text(download_v6_training_weights__json.dumps(dict(url=download_v6_training_weights__URL, sha256=download_v6_training_weights__EXPECTED, bytes=download_v6_training_weights__TARGET.stat().st_size), indent=2))
    print('Verified training weights', download_v6_training_weights__TARGET.stat().st_size, flush=True)

def download_v6_training_weights__cli():
    download_v6_training_weights__main()
_compat.publish('module3.download_v6_training_weights', globals())
import math as crop_geometry__math
import numpy as crop_geometry__np

def crop_geometry__yolo_to_xyxy(rows, width, height, classes=None):
    result = []
    for index, row in enumerate(rows):
        c, x, y, w, h = row
        if classes is None or int(c) in classes:
            result.append((index, int(c), [(x - w / 2) * width, (y - h / 2) * height, (x + w / 2) * width, (y + h / 2) * height]))
    return result

def crop_geometry__crop_bounds(box, width, height, padding=0.05):
    x0, y0, x1, y1 = map(float, box)
    if not all(map(crop_geometry__math.isfinite, [x0, y0, x1, y1])) or x1 <= x0 or y1 <= y0 or (padding < 0):
        raise ValueError('Invalid crop geometry')
    dx, dy = ((x1 - x0) * padding, (y1 - y0) * padding)
    bounds = (max(0, crop_geometry__math.floor(x0 - dx)), max(0, crop_geometry__math.floor(y0 - dy)), min(width, crop_geometry__math.ceil(x1 + dx)), min(height, crop_geometry__math.ceil(y1 + dy)))
    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
        raise ValueError('Empty crop')
    return bounds

def crop_geometry__project_box(box, bounds):
    """Clip a full-image rectangle and translate into crop pixels; None if outside."""
    x0, y0, x1, y1 = box
    left, top, right, bottom = bounds
    a, b, c, d = (max(x0, left), max(y0, top), min(x1, right), min(y1, bottom))
    if c <= a or d <= b:
        return None
    area = (x1 - x0) * (y1 - y0)
    return ([a - left, b - top, c - left, d - top], (c - a) * (d - b) / area)

def crop_geometry__unproject_boxes(boxes, bounds):
    result = crop_geometry__np.asarray(boxes, dtype=float).reshape(-1, 4).copy()
    result[:, [0, 2]] += bounds[0]
    result[:, [1, 3]] += bounds[1]
    return result
_compat.publish('module3.crop_geometry', globals())
from collections import Counter as evaluate_ocr__Counter
import json as evaluate_ocr__json
from pathlib import Path as evaluate_ocr__Path
import random as evaluate_ocr__random
import time as evaluate_ocr__time
import cv2 as evaluate_ocr__cv2
from prepare_dataset import ROOT as evaluate_ocr__ROOT, OUT as evaluate_ocr__DATA
from crop_geometry import crop_bounds as evaluate_ocr__crop_bounds
from iso6346 import normalize as evaluate_ocr__normalize, validate as evaluate_ocr__validate
from ocr_engine import LocalOCR as evaluate_ocr__LocalOCR

def evaluate_ocr__distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]

def evaluate_ocr__select_samples(limit=64):
    rows = [evaluate_ocr__json.loads(line) for line in _compat.read_text(evaluate_ocr__DATA / 'ocr_annotations.jsonl').splitlines()]
    strata = {}
    for row in rows:
        if row['split'] != 'val' or not row['recognition_evaluable']:
            continue
        expected = evaluate_ocr__normalize(row['transcription'])
        if not expected or len(expected) > 20:
            continue
        valid = evaluate_ocr__validate(expected)['check_digit_valid']
        image = evaluate_ocr__DATA / 'images/val' / (row['image_stem'] + '.jpg')
        from PIL import Image
        with Image.open(image) as im:
            width, height = im.size
        _, _, w, h = row['normalized_bbox']
        portrait = h * height > 2.5 * w * width
        key = (bool(valid), bool(portrait))
        strata.setdefault(key, []).append(row | dict(expected=expected, iso_ground_truth=bool(valid), portrait=portrait))
    rng = evaluate_ocr__random.Random(42)
    for group in strata.values():
        rng.shuffle(group)
    selected = []
    per_image = evaluate_ocr__Counter()
    while len(selected) < limit:
        progress = False
        for key in sorted(strata):
            group = strata[key]
            while group:
                row = group.pop()
                if per_image[row['image_stem']] < 2:
                    per_image[row['image_stem']] += 1
                    selected.append(row)
                    progress = True
                    break
            if len(selected) == limit:
                break
        if not progress:
            break
    return selected

def evaluate_ocr__summarize(rows, key):
    if not rows:
        return dict(regions=0)
    exact = sum((r[key] == r['expected'] for r in rows))
    edits = sum((evaluate_ocr__distance(r[key], r['expected']) for r in rows))
    chars = sum((len(r['expected']) for r in rows))
    valid = sum((evaluate_ocr__validate(r[key])['check_digit_valid'] for r in rows))
    false_valid = sum((evaluate_ocr__validate(r[key])['check_digit_valid'] and r[key] != r['expected'] for r in rows))
    return dict(regions=len(rows), normalized_exact_matches=exact, normalized_exact_accuracy=exact / len(rows), character_errors=edits, ground_truth_characters=chars, character_error_rate=edits / chars, outputs_passing_checksum=valid, checksum_valid_but_wrong_reads=false_valid)

def evaluate_ocr__evaluate(out, limit=64, word_refine=False, checkpoint=None, engine_name='easyocr'):
    out.mkdir(parents=True, exist_ok=True)
    samples = evaluate_ocr__select_samples(limit)
    (out / 'fixed_samples.json').write_text(evaluate_ocr__json.dumps(samples, indent=2))
    if engine_name in {'rapidocr', 'rapidocr_server'}:
        if checkpoint:
            raise ValueError('EasyOCR checkpoint cannot be loaded by RapidOCR')
        from rapid_ocr_engine import RapidLocalOCR
        engine = RapidLocalOCR(rec_variant='server' if engine_name == 'rapidocr_server' else 'mobile')
    else:
        engine = evaluate_ocr__LocalOCR(download=False, word_refine=word_refine, checkpoint=checkpoint)
    results = []
    started = evaluate_ocr__time.monotonic()
    cached = {}
    for i, row in enumerate(samples, 1):
        stem = row['image_stem']
        if stem not in cached:
            cached[stem] = evaluate_ocr__cv2.imread(str(evaluate_ocr__DATA / 'images/val' / (stem + '.jpg')))
        image = cached[stem]
        height, width = image.shape[:2]
        x, y, w, h = row['normalized_bbox']
        bounds = evaluate_ocr__crop_bounds([(x - w / 2) * width, (y - h / 2) * height, (x + w / 2) * width, (y + h / 2) * height], width, height, 0.1)
        recognized = engine.read(image[bounds[1]:bounds[3], bounds[0]:bounds[2]])
        zero = next((h for h in recognized['hypotheses'] if h['orientation'] == '0'), None)
        results.append(dict(image_stem=stem, shape_index=row['shape_index'], expected=row['expected'], iso_ground_truth=row['iso_ground_truth'], portrait=row['portrait'], unrotated=zero['normalized'] if zero else '', orientation_aware=recognized['primary']['normalized'], selected_orientation=recognized['primary']['orientation'], confidence=recognized['primary']['ocr_confidence'], elapsed_seconds=recognized['elapsed_seconds'], hypotheses=recognized['hypotheses']))
        if i % 8 == 0 or i == len(samples):
            print(f'Conditional OCR pilot: {i}/{len(samples)}, elapsed {evaluate_ocr__time.monotonic() - started:.1f}s', flush=True)
        (out / 'progress.json').write_text(evaluate_ocr__json.dumps(dict(status='running', regions_complete=i, total_regions=len(samples))))
    report = dict(status='complete', scope='Conditional OCR on annotation crops; not detector-plus-OCR accuracy', split='validation', test_regions_used=False, sampling=dict(seed=42, max_per_parent_image=2, target_strata='ISO-checksum-valid / other; upright-stacked aspect ratio / other', requested_limit=limit), regions=len(results), parent_images=len({r['image_stem'] for r in results}), engine=engine.provenance, overall={key: evaluate_ocr__summarize(results, key) for key in ['unrotated', 'orientation_aware']}, complete_iso_code_reads={key: evaluate_ocr__summarize([r for r in results if r['iso_ground_truth']], key) for key in ['unrotated', 'orientation_aware']}, other_readable_text={key: evaluate_ocr__summarize([r for r in results if not r['iso_ground_truth']], key) for key in ['unrotated', 'orientation_aware']}, elapsed_seconds=round(evaluate_ocr__time.monotonic() - started, 2), limitations=['Small, stratified readable-region pilot, not representative of all text or port arrivals.', 'Annotation boxes bypass text detection; reported accuracy is conditional recognition only.', 'Orientation ranking uses confidence/length, never ground-truth matching or checksum repair.', 'A valid checksum does not establish registered owner, container existence or manifest authorization.', 'Multiple views/regions may belong to related scenes; no final generalization claim.'])
    (out / 'region_results.json').write_text(evaluate_ocr__json.dumps(results, indent=2))
    (out / 'summary.json').write_text(evaluate_ocr__json.dumps(report, indent=2))
    (out / 'progress.json').write_text(evaluate_ocr__json.dumps(dict(status='complete', regions_complete=len(results))))
    print(evaluate_ocr__json.dumps({k: v for k, v in report.items() if k not in ['engine', 'limitations']}, indent=2))
    return report

def evaluate_ocr__cli():
    import argparse as evaluate_ocr__argparse
    evaluate_ocr__p = evaluate_ocr__argparse.ArgumentParser()
    evaluate_ocr__p.add_argument('--out', type=evaluate_ocr__Path, default=evaluate_ocr__ROOT / 'module3/outputs/ocr_pilot_v1')
    evaluate_ocr__p.add_argument('--limit', type=int, default=64)
    evaluate_ocr__p.add_argument('--word-refine', action='store_true')
    evaluate_ocr__p.add_argument('--checkpoint', type=evaluate_ocr__Path)
    evaluate_ocr__p.add_argument('--engine', choices=['easyocr', 'rapidocr', 'rapidocr_server'], default='easyocr')
    evaluate_ocr__a = evaluate_ocr__p.parse_args()
    evaluate_ocr__evaluate(evaluate_ocr__a.out, evaluate_ocr__a.limit, evaluate_ocr__a.word_refine, evaluate_ocr__a.checkpoint, evaluate_ocr__a.engine)
_compat.publish('module3.evaluate_ocr', globals())
import hashlib as prepare_reviewed_layouts__hashlib
import json as prepare_reviewed_layouts__json
from pathlib import Path as prepare_reviewed_layouts__Path
import cv2 as prepare_reviewed_layouts__cv2
import numpy as prepare_reviewed_layouts__np
from PIL import Image as prepare_reviewed_layouts__Image, ImageDraw as prepare_reviewed_layouts__ImageDraw, ImageFont as prepare_reviewed_layouts__ImageFont
from prepare_dataset import ROOT as prepare_reviewed_layouts__ROOT, OUT as prepare_reviewed_layouts__DATA
from ocr_engine import stacked_view as prepare_reviewed_layouts__stacked_view
prepare_reviewed_layouts__BASE = prepare_reviewed_layouts__ROOT / 'module3/outputs/ocr_corpus_v2'

def prepare_reviewed_layouts__rectify_polygon(image, polygon):
    """Training-annotation rotation rectification, with long axis top to bottom."""
    points = prepare_reviewed_layouts__np.asarray(polygon, dtype=prepare_reviewed_layouts__np.float32)
    box = prepare_reviewed_layouts__cv2.boxPoints(prepare_reviewed_layouts__cv2.minAreaRect(points))
    edges = prepare_reviewed_layouts__np.roll(box, -1, axis=0) - box
    axis = edges[prepare_reviewed_layouts__np.argmax(prepare_reviewed_layouts__np.linalg.norm(edges, axis=1))]
    axis = axis / prepare_reviewed_layouts__np.linalg.norm(axis)
    if axis[1] < 0:
        axis = -axis
    across = prepare_reviewed_layouts__np.array([axis[1], -axis[0]])
    u = points @ across
    v = points @ axis
    u0, u1 = (u.min(), u.max())
    v0, v1 = (v.min(), v.max())
    width = max(2, round(float(u1 - u0)))
    height = max(2, round(float(v1 - v0)))
    source = prepare_reviewed_layouts__np.asarray([across * u0 + axis * v0, across * u1 + axis * v0, across * u1 + axis * v1, across * u0 + axis * v1], prepare_reviewed_layouts__np.float32)
    dest = prepare_reviewed_layouts__np.asarray([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], prepare_reviewed_layouts__np.float32)
    return prepare_reviewed_layouts__cv2.warpPerspective(image, prepare_reviewed_layouts__cv2.getPerspectiveTransform(source, dest), (width, height), flags=prepare_reviewed_layouts__cv2.INTER_CUBIC, borderMode=prepare_reviewed_layouts__cv2.BORDER_REPLICATE)

def prepare_reviewed_layouts__orient(gray, layout):
    rotations = {'horizontal_0': 0, 'horizontal_90_ccw': 1, 'horizontal_180': 2, 'horizontal_270_ccw': 3}
    if layout in rotations:
        return prepare_reviewed_layouts__np.ascontiguousarray(prepare_reviewed_layouts__np.rot90(gray, rotations[layout]))
    if layout in {'stacked_upright', 'stacked_inverted'}:
        if layout == 'stacked_inverted':
            gray = prepare_reviewed_layouts__np.ascontiguousarray(prepare_reviewed_layouts__np.rot90(gray, 2))
        scale = max(1, 40 / gray.shape[1])
        if scale > 1:
            gray = prepare_reviewed_layouts__cv2.resize(gray, None, fx=scale, fy=scale, interpolation=prepare_reviewed_layouts__cv2.INTER_CUBIC)
        return prepare_reviewed_layouts__stacked_view(gray, remove_seams=True, max_row_gap=1)
    return None

def prepare_reviewed_layouts__prepare():
    out = prepare_reviewed_layouts__BASE / 'reviewed_layouts'
    out.mkdir(exist_ok=True)
    qa_path = out / 'geometry_approvals.json'
    approvals = prepare_reviewed_layouts__json.loads(_compat.read_text(qa_path)) if qa_path.exists() else {}
    rows = prepare_reviewed_layouts__json.loads(_compat.read_text(prepare_reviewed_layouts__BASE / 'verified_train.json'))
    results = []
    for row in rows:
        if row['split'] != 'train' or row['source_split'] != 'train':
            raise ValueError('Nontraining crop')
        path = prepare_reviewed_layouts__BASE / row['image']
        if prepare_reviewed_layouts__hashlib.sha256(_compat.read_bytes(path)).hexdigest() != row['crop_sha256']:
            raise ValueError('Hash mismatch')
        gray = prepare_reviewed_layouts__cv2.imread(str(path), prepare_reviewed_layouts__cv2.IMREAD_GRAYSCALE)
        if row['verified_layout'].startswith('stacked_'):
            original = prepare_reviewed_layouts__cv2.imread(str(prepare_reviewed_layouts__DATA / 'images/train' / (row['image_stem'] + '.jpg')), prepare_reviewed_layouts__cv2.IMREAD_GRAYSCALE)
            gray = prepare_reviewed_layouts__rectify_polygon(original, row['polygon'])
        result = prepare_reviewed_layouts__orient(gray, row['verified_layout'])
        record = dict(key=row['key'], target=row['verified_text'], layout=row['verified_layout'], source_crop_sha256=row['crop_sha256'], source_split='train', group=row['group'], reviewer='assistant_visual_review', independent_human_ground_truth=False, status='needs_geometry_review' if result is not None else 'needs_rectification', approved_for_training=False)
        if result is not None:
            file = row['key'] + '.png'
            prepare_reviewed_layouts__cv2.imwrite(str(out / file), result)
            record.update(file=file, sha256=prepare_reviewed_layouts__hashlib.sha256(_compat.read_bytes(out / file)).hexdigest())
            if approvals.get(row['key']) == record['sha256']:
                record.update(status='assistant_geometry_review_passed', approved_for_training=True)
        results.append(record)
    (out / 'manifest.json').write_text(prepare_reviewed_layouts__json.dumps(results, indent=2))
    (out / 'ready_train.json').write_text(prepare_reviewed_layouts__json.dumps([r for r in results if r['approved_for_training']], indent=2))
    prepared = [r for r in results if 'file' in r]
    font = prepare_reviewed_layouts__ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
    for start in range(0, len(prepared), 12):
        sheet = prepare_reviewed_layouts__Image.new('RGB', (1400, 1200), '#e4e8ec')
        draw = prepare_reviewed_layouts__ImageDraw.Draw(sheet)
        for j, r in enumerate(prepared[start:start + 12]):
            x = j % 2 * 700
            y = j // 2 * 200
            draw.text((x + 12, y + 10), f'{r['key']} {r['target']} / {r['layout']}', font=font, fill='black')
            with prepare_reviewed_layouts__Image.open(out / r['file']) as im:
                scale = min(660 / im.width, 140 / im.height, 6)
                im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), prepare_reviewed_layouts__Image.Resampling.NEAREST)
                sheet.paste(im, (x + 12, y + 48))
        sheet.save(out / f'layout_sheet_{start // 12 + 1}.jpg', quality=95)
    print(dict(reviewed_regions=len(rows), layout_previews=len(prepared), needs_rectification=len(rows) - len(prepared)))

def prepare_reviewed_layouts__cli():
    prepare_reviewed_layouts__prepare()
_compat.publish('module3.prepare_reviewed_layouts', globals())
import argparse as train_domain_ocr__argparse
import hashlib as train_domain_ocr__hashlib
import json as train_domain_ocr__json
import random as train_domain_ocr__random
import shutil as train_domain_ocr__shutil
import time as train_domain_ocr__time
from collections import Counter as train_domain_ocr__Counter
from pathlib import Path as train_domain_ocr__Path
import cv2 as train_domain_ocr__cv2
import numpy as train_domain_ocr__np
import torch as train_domain_ocr__torch
from PIL import Image as train_domain_ocr__Image
from prepare_dataset import ROOT as train_domain_ocr__ROOT, OUT as train_domain_ocr__DATA
from prepare_reviewed_layouts import rectify_polygon as train_domain_ocr__rectify_polygon
from ocr_engine import LocalOCR as train_domain_ocr__LocalOCR, stacked_view as train_domain_ocr__stacked_view, ALLOWLIST as train_domain_ocr__ALLOWLIST
from iso6346 import normalize as train_domain_ocr__normalize, validate as train_domain_ocr__validate
from evaluate_ocr import distance as train_domain_ocr__distance
train_domain_ocr__SOURCE = train_domain_ocr__ROOT / 'module3/outputs/ocr_corpus_v2'

def train_domain_ocr__validation_identifiers(annotations):
    return {train_domain_ocr__normalize(r['transcription']) for r in annotations if r['split'] == 'val' and len(train_domain_ocr__normalize(r['transcription'])) >= 7}

def train_domain_ocr__select_training(rows, validation_ids, limit=512):
    blocked = {r['group'] for r in rows if r['suggested_text'] in validation_ids}
    eligible = [r for r in rows if r['source_split'] == 'train' and r['split'] == 'train' and (r['group'] not in blocked)]
    train_domain_ocr__random.Random(91).shuffle(eligible)
    parents = train_domain_ocr__Counter()
    chosen = []
    for r in eligible:
        if parents[r['image_stem']] >= 3:
            continue
        parents[r['image_stem']] += 1
        chosen.append(r)
        if len(chosen) == limit:
            break
    return (chosen, blocked, len(eligible))

def train_domain_ocr__prepare(out, limit):
    out.mkdir(parents=True, exist_ok=True)
    rows = train_domain_ocr__json.loads(_compat.read_text(train_domain_ocr__SOURCE / 'manifest.json'))['records']
    annotations = [train_domain_ocr__json.loads(s) for s in _compat.read_text(train_domain_ocr__DATA / 'ocr_annotations.jsonl').splitlines()]
    val_ids = train_domain_ocr__validation_identifiers(annotations)
    chosen, blocked, eligible = train_domain_ocr__select_training(rows, val_ids, limit)
    teacher = train_domain_ocr__LocalOCR(download=False)
    records = []
    last = None
    image = None
    started = train_domain_ocr__time.monotonic()
    for i, row in enumerate(sorted(chosen, key=lambda r: r['key']), 1):
        if row['image_stem'] != last:
            image = train_domain_ocr__cv2.imread(str(train_domain_ocr__DATA / 'images/train' / (row['image_stem'] + '.jpg')), train_domain_ocr__cv2.IMREAD_GRAYSCALE)
            last = row['image_stem']
        path = train_domain_ocr__SOURCE / row['image']
        if train_domain_ocr__hashlib.sha256(_compat.read_bytes(path)).hexdigest() != row['crop_sha256']:
            raise ValueError('Source crop hash mismatch')
        original = train_domain_ocr__cv2.imread(str(path), train_domain_ocr__cv2.IMREAD_GRAYSCALE)
        rectified = train_domain_ocr__rectify_polygon(image, row['polygon'])
        views = [(f'original_{k * 90}', train_domain_ocr__np.ascontiguousarray(train_domain_ocr__np.rot90(original, k))) for k in range(4)]
        views.extend(((f'polygon_{k * 90}', train_domain_ocr__np.ascontiguousarray(train_domain_ocr__np.rot90(rectified, k))) for k in [1, 3]))
        for k in [0, 2]:
            view = train_domain_ocr__np.ascontiguousarray(train_domain_ocr__np.rot90(rectified, k))
            scale = max(1.0, 40 / view.shape[1])
            if scale > 1:
                view = train_domain_ocr__cv2.resize(view, None, fx=scale, fy=scale, interpolation=train_domain_ocr__cv2.INTER_CUBIC)
            stack = train_domain_ocr__stacked_view(view, remove_seams=True, max_row_gap=1)
            if stack is not None:
                views.append((f'stacked_{k * 90}', stack))
        target = row['suggested_text']
        scored = []
        for name, view in views:
            if max(view.shape) > 1600:
                view = train_domain_ocr__cv2.resize(view, None, fx=1600 / max(view.shape), fy=1600 / max(view.shape))
            result = teacher.reader.recognize(view, allowlist=train_domain_ocr__ALLOWLIST, detail=1, workers=0)
            text = train_domain_ocr__normalize(result[0][1]) if result else ''
            scored.append((train_domain_ocr__distance(text, target) / len(target), name, view, text))
        error, name, view, read = min(scored, key=lambda x: x[0])
        accepted = error <= 0.25
        record = dict(key=row['key'], source_split='train', split='train', group=row['group'], image_stem=row['image_stem'], target=target, alignment_cer=error, alignment_read=read, view=name, accepted=accepted, label_status='automatically_filtered_source_transcription', manually_verified=False, source_crop_sha256=row['crop_sha256'])
        if accepted:
            file = row['key'] + '.png'
            train_domain_ocr__cv2.imwrite(str(out / file), view)
            record.update(file=file, sha256=train_domain_ocr__hashlib.sha256(_compat.read_bytes(out / file)).hexdigest())
        records.append(record)
        if i % 32 == 0 or i == len(chosen):
            print(f'Domain alignment {i}/{len(chosen)}; accepted {sum((r['accepted'] for r in records))}', flush=True)
            (out / 'progress.json').write_text(train_domain_ocr__json.dumps(dict(completed=i, total=len(chosen))))
    report = dict(requested_limit=limit, sampled=len(chosen), eligible_regions=eligible, blocked_validation_identity_groups=sorted(blocked), alignment_maximum_cer=0.25, internal_development_groups_used=False, original_validation_or_test_images_used=False, label_assisted_training_alignment=True, seed=91, records=records, validation_text_exclusion='All normalized validation transcriptions >=7 characters; groupwise', elapsed_seconds=train_domain_ocr__time.monotonic() - started, source_manifest_sha256=train_domain_ocr__hashlib.sha256(_compat.read_bytes(train_domain_ocr__SOURCE / 'manifest.json')).hexdigest())
    (out / 'manifest.json').write_text(train_domain_ocr__json.dumps(report, indent=2))
    return report

def train_domain_ocr__reuse_alignment(source, out):
    """Reuse pixels, then apply broader identifier exclusion before new training."""
    path = source / 'manifest.json'
    metadata = train_domain_ocr__json.loads(_compat.read_text(path))
    rows = train_domain_ocr__json.loads(_compat.read_text(train_domain_ocr__SOURCE / 'manifest.json'))['records']
    if train_domain_ocr__hashlib.sha256(_compat.read_bytes(train_domain_ocr__SOURCE / 'manifest.json')).hexdigest() != metadata['source_manifest_sha256']:
        raise ValueError('Source manifest changed')
    annotations = [train_domain_ocr__json.loads(s) for s in _compat.read_text(train_domain_ocr__DATA / 'ocr_annotations.jsonl').splitlines()]
    ids = train_domain_ocr__validation_identifiers(annotations)
    blocked = {r['group'] for r in rows if r['suggested_text'] in ids}
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for previous in metadata['records']:
        row = dict(previous)
        row['alignment_accepted'] = row['accepted']
        row['accepted'] = bool(row['accepted'] and row['group'] not in blocked)
        row['excluded_shared_validation_text_group'] = row['group'] in blocked
        if row['accepted']:
            original = source / row['file']
            if train_domain_ocr__hashlib.sha256(_compat.read_bytes(original)).hexdigest() != row['sha256']:
                raise ValueError('Cached alignment hash mismatch')
            train_domain_ocr__shutil.copyfile(_compat.source_path(original), out / row['file'])
        elif 'file' in row:
            row['excluded_alignment_source'] = str(source / row.pop('file'))
            row.pop('sha256', None)
        records.append(row)
    updated = metadata | dict(records=records, blocked_validation_identity_groups=sorted(blocked), validation_text_exclusion='All normalized validation transcriptions >=7 characters; groupwise', reused_alignment_manifest_sha256=train_domain_ocr__hashlib.sha256(_compat.read_bytes(path)).hexdigest(), reused_alignment_source=str(path.resolve()))
    (out / 'manifest.json').write_text(train_domain_ocr__json.dumps(updated, indent=2))

def train_domain_ocr__train(out, limit=512, epochs=8):
    train_domain_ocr__torch.manual_seed(91)
    train_domain_ocr__random.seed(91)
    train_domain_ocr__torch.set_num_threads(2)
    corpus = out / 'corpus'
    path = corpus / 'manifest.json'
    metadata = train_domain_ocr__json.loads(_compat.read_text(path)) if path.exists() else train_domain_ocr__prepare(corpus, limit)
    if metadata['requested_limit'] != limit:
        raise ValueError('Cached sample budget mismatch; use a new output directory')
    rows = [r for r in metadata['records'] if r['accepted']]
    if len(rows) < 32:
        raise ValueError('Too few aligned regions')
    for r in rows:
        if r['split'] != 'train' or r['source_split'] != 'train' or r['group'] in metadata['blocked_validation_identity_groups']:
            raise ValueError('Training boundary violation')
        if train_domain_ocr__hashlib.sha256(_compat.read_bytes(corpus / r['file'])).hexdigest() != r['sha256']:
            raise ValueError('Aligned crop hash mismatch')
    import easyocr
    from easyocr.recognition import AlignCollate
    reader = easyocr.Reader(['en'], gpu=False, detector=False, download_enabled=False, model_storage_directory=str(train_domain_ocr__ROOT / 'module3/models/easyocr'), user_network_directory=str(train_domain_ocr__ROOT / 'module3/runtime/easyocr/user_network'), recog_network='english_g2', quantize=False, verbose=False)
    model = reader.recognizer
    for name, param in model.named_parameters():
        param.requires_grad = not name.startswith('FeatureExtraction.')
    model.eval()
    collate = AlignCollate(imgH=64, imgW=512, keep_ratio_with_pad=True)
    features = []
    started = train_domain_ocr__time.monotonic()
    with train_domain_ocr__torch.no_grad():
        for start in range(0, len(rows), 8):
            images = []
            for row in rows[start:start + 8]:
                with train_domain_ocr__Image.open(corpus / row['file']) as im:
                    images.append(collate([im.convert('L')])[0])
            f = model.FeatureExtraction(train_domain_ocr__torch.stack(images))
            f = model.AdaptiveAvgPool(f.permute(0, 3, 1, 2)).squeeze(3)
            features.extend(f.unbind(0))
    optimizer = train_domain_ocr__torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=0.0001)
    lossfn = train_domain_ocr__torch.nn.CTCLoss(blank=0, zero_infinity=True)
    history = []
    for epoch in range(epochs):
        order = train_domain_ocr__torch.randperm(len(rows)).tolist()
        losses = []
        for start in range(0, len(order), 16):
            ids = order[start:start + 16]
            f = train_domain_ocr__torch.stack([features[i] for i in ids])
            target, lengths = reader.converter.encode([rows[i]['target'] for i in ids])
            optimizer.zero_grad()
            logits = model.Prediction(model.SequenceModeling(f))
            logp = logits.log_softmax(2).permute(1, 0, 2)
            loss = lossfn(logp, target, train_domain_ocr__torch.full((len(ids),), logp.shape[0], dtype=train_domain_ocr__torch.long), lengths)
            if not train_domain_ocr__torch.isfinite(loss):
                raise ValueError('Nonfinite CTC loss')
            loss.backward()
            train_domain_ocr__torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 5)
            optimizer.step()
            losses.append(float(loss.detach()))
        history.append(dict(epoch=epoch + 1, training_ctc_loss=sum(losses) / len(losses)))
        print(history[-1], flush=True)
    checkpoint = out / 'recognizer.pt'
    train_domain_ocr__torch.save(model.state_dict(), checkpoint)
    report = dict(status='complete', sampled_regions=metadata['sampled'], training_regions=len(rows), training_parents=len({r['image_stem'] for r in rows}), training_groups=len({r['group'] for r in rows}), epochs=epochs, seed=91, learning_rate=0.0001, batch_size=16, trainable='SequenceModeling and Prediction; frozen convolutional features', history=history, checkpoint_sha256=train_domain_ocr__hashlib.sha256(_compat.read_bytes(checkpoint)).hexdigest(), training_seconds=train_domain_ocr__time.monotonic() - started, validation_or_test_images_used=False, validation_identity_groups_excluded=True, internal_development_groups_excluded=True, validation_text_exclusion=metadata.get('validation_text_exclusion', 'Legacy: ISO-format IDs only'), checkpoint_selection='Fixed final epoch; no validation selection', limitations=['Automatically filtered source labels, not independently verified ground truth.', 'Teacher alignment biases the corpus toward easier training crops.', 'Known-ID exclusion is not verified scene separation.'])
    (out / 'training_summary.json').write_text(train_domain_ocr__json.dumps(report, indent=2))
    print(train_domain_ocr__json.dumps(report, indent=2))

def train_domain_ocr__cli():
    train_domain_ocr__p = train_domain_ocr__argparse.ArgumentParser()
    train_domain_ocr__p.add_argument('--out', type=train_domain_ocr__Path, default=train_domain_ocr__ROOT / 'module3/outputs/domain_ocr_v1')
    train_domain_ocr__p.add_argument('--limit', type=int, default=512)
    train_domain_ocr__p.add_argument('--epochs', type=int, default=8)
    train_domain_ocr__p.add_argument('--reuse-alignment', type=train_domain_ocr__Path)
    train_domain_ocr__a = train_domain_ocr__p.parse_args()
    if train_domain_ocr__a.reuse_alignment:
        train_domain_ocr__reuse_alignment(train_domain_ocr__a.reuse_alignment, train_domain_ocr__a.out / 'corpus')
    train_domain_ocr__train(train_domain_ocr__a.out, train_domain_ocr__a.limit, train_domain_ocr__a.epochs)
_compat.publish('module3.train_domain_ocr', globals())
import argparse as train_yolo__argparse
from datetime import datetime as train_yolo__datetime, timezone as train_yolo__timezone
import hashlib as train_yolo__hashlib
from importlib.metadata import version as train_yolo__version
import json as train_yolo__json
import os as train_yolo__os
from pathlib import Path as train_yolo__Path
import time as train_yolo__time
import urllib.request
import urllib as train_yolo__urllib
train_yolo__ROOT = train_yolo__Path(str(_root / 'module3\\train_yolo.py')).resolve().parents[1]
for train_yolo__key, train_yolo__folder in [('YOLO_CONFIG_DIR', 'ultralytics'), ('MPLCONFIGDIR', 'matplotlib')]:
    train_yolo__directory = train_yolo__ROOT / 'module3/runtime' / train_yolo__folder
    train_yolo__directory.mkdir(parents=True, exist_ok=True)
    train_yolo__os.environ[train_yolo__key] = str(train_yolo__directory)
train_yolo__os.environ['YOLO_AUTOINSTALL'] = 'false'
train_yolo__os.environ['OMP_NUM_THREADS'] = '4'
train_yolo__os.environ['MKL_NUM_THREADS'] = '4'
train_yolo__WEIGHTS = train_yolo__ROOT / 'module3/models/yolov8n.pt'
train_yolo__WEIGHTS_URL = 'https://github.com/ultralytics/assets/releases/download/v8.4.0/yolov8n.pt'

def train_yolo__sha(path):
    return train_yolo__hashlib.sha256(_compat.read_bytes(path)).hexdigest()

def train_yolo__write(path, data):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(train_yolo__json.dumps(data, indent=2, allow_nan=False), encoding='utf-8')
    temp.replace(path)

def train_yolo__runtime():
    import torch
    from ultralytics import YOLO, settings
    keys = ['sync', 'clearml', 'comet', 'dvc', 'mlflow', 'raytune', 'tensorboard', 'wandb']
    settings.update({key: False for key in keys if key in settings})
    torch.set_num_threads(4)
    return YOLO

def train_yolo__download_weights():
    train_yolo__WEIGHTS.parent.mkdir(parents=True, exist_ok=True)
    if not train_yolo__WEIGHTS.exists():
        temp = train_yolo__WEIGHTS.with_suffix('.pt.part')
        with train_yolo__urllib.request.urlopen(train_yolo__WEIGHTS_URL, timeout=60) as response, temp.open('wb') as out:
            while (block := response.read(1024 * 1024)):
                out.write(block)
        if temp.stat().st_size < 1000000:
            raise ValueError('Pretrained checkpoint unexpectedly small')
        temp.replace(train_yolo__WEIGHTS)
    record = dict(url=train_yolo__WEIGHTS_URL, bytes=train_yolo__WEIGHTS.stat().st_size, sha256=train_yolo__sha(train_yolo__WEIGHTS))
    train_yolo__write(train_yolo__WEIGHTS.with_suffix('.source.json'), record)
    YOLO = train_yolo__runtime()
    YOLO(str(train_yolo__WEIGHTS))
    print(train_yolo__json.dumps(record, indent=2))

def train_yolo__train(epochs=5, imgsz=640, batch=4, name='yolov8n_baseline_v1', dataset=None):
    import torch
    YOLO = train_yolo__runtime()
    custom_dataset = dataset is not None
    dataset = train_yolo__Path(dataset).resolve() if custom_dataset else train_yolo__ROOT / 'datasets/mod3/prepared/trudi_gate_v1'
    data = dataset / 'data.yaml'
    validation_path = dataset / 'validation.json' if custom_dataset else train_yolo__ROOT / 'module3/outputs/prepared_validation.json'
    validation = train_yolo__json.loads(_compat.read_text(validation_path))
    if validation.get('status') != 'passed':
        raise ValueError('Prepared dataset validation must pass first')
    if not train_yolo__WEIGHTS.exists():
        raise FileNotFoundError('Run --download-only first; training will not silently download a different model')
    project = train_yolo__ROOT / 'module3/outputs/training'
    run = project / name
    if run.exists():
        raise FileExistsError(f'Choose a new run name; preserving existing experiment: {run}')
    run.mkdir(parents=True)
    args = dict(data=str(data), epochs=epochs, imgsz=imgsz, batch=batch, device='cpu', workers=0, cache=False, seed=42, deterministic=True, optimizer='AdamW', lr0=0.001, lrf=0.01, warmup_epochs=1.0, patience=epochs, amp=False, mosaic=0.0, mixup=0.0, fliplr=0.0, flipud=0.0, max_det=1000, plots=True, save=True, val=True, project=str(project), name=name, exist_ok=True, verbose=False)
    plan = dict(status='running', started_utc=train_yolo__datetime.now(train_yolo__timezone.utc).isoformat(), model='YOLOv8n', pretrained_source=train_yolo__json.loads(_compat.read_text(train_yolo__WEIGHTS.with_suffix('.source.json'))), dataset_yaml_sha256=train_yolo__sha(data), dataset_provenance_sha256=train_yolo__sha(dataset / 'provenance.json'), counts=dict(train=len(list((dataset / 'images/train').glob('*.jpg'))), validation=len(list((dataset / 'images/val').glob('*.jpg'))), held_out_original_test=145), versions={k: train_yolo__version(k) for k in ['ultralytics', 'torch', 'torchvision', 'numpy', 'opencv-python']}, training_arguments=args, test_split_evaluated=False, scope='Initial short baseline; no OCR or vehicle-plate model; no final accuracy claim')
    train_yolo__write(run / 'run_status.json', plan)
    model = YOLO(str(train_yolo__WEIGHTS))
    started = train_yolo__time.monotonic()

    def progress(trainer):
        completed = min(trainer.epoch + 1, epochs)
        update = dict(plan, status='running', completed_epochs=completed, elapsed_seconds=round(train_yolo__time.monotonic() - started, 2), validation_metrics={k: float(v) for k, v in trainer.metrics.items()})
        train_yolo__write(run / 'run_status.json', update)
        print(f'BASELINE_PROGRESS epoch={completed}/{epochs} elapsed={update['elapsed_seconds']}s', flush=True)
    model.add_callback('on_fit_epoch_end', progress)
    try:
        results = model.train(**args)
        metrics = {k: float(v) for k, v in results.results_dict.items()}
        per_class = []
        for i, class_id in enumerate(results.box.ap_class_index):
            per_class.append(dict(class_id=int(class_id), name=model.names[int(class_id)], precision=float(results.box.p[i]), recall=float(results.box.r[i]), mAP50=float(results.box.ap50[i]), mAP50_95=float(results.box.ap[i])))
        best = run / 'weights/best.pt'
        verified = YOLO(str(best))
        images = sorted((dataset / 'images/val').glob('*.jpg'))[:3]
        examples = []
        for image in images:
            for result in verified.predict(str(image), imgsz=imgsz, device='cpu', conf=0.25, max_det=1000, verbose=False):
                target = run / 'prediction_previews' / image.name
                target.parent.mkdir(exist_ok=True)
                result.save(filename=str(target))
                examples.append(dict(image=image.name, detections=len(result.boxes)))
        summary = dict(plan, status='complete', completed_epochs=epochs, elapsed_seconds=round(train_yolo__time.monotonic() - started, 2), best_checkpoint=str(best), best_checkpoint_sha256=train_yolo__sha(best), validation_metrics=metrics, per_class_validation=per_class, checkpoint_reload_inference='passed', validation_prediction_previews=examples, limitations=['Short CPU baseline, one seed; not a converged or tuned final model.', 'Original scene relationships/near-duplicate leakage remain to be audited.', 'Image resizing can erase small ID text; inspect per-class metrics.', 'ID-text class includes non-container transport-unit codes; ISO validation remains separate.', 'Vehicle plates and OCR are not implemented by this detector.'])
        train_yolo__write(run / 'baseline_summary.json', summary)
        train_yolo__write(run / 'run_status.json', summary)
        print(train_yolo__json.dumps({'status': 'complete', 'validation_metrics': metrics, 'best_checkpoint': str(best)}, indent=2))
        return summary
    except BaseException as exc:
        train_yolo__write(run / 'run_status.json', dict(plan, status='failed_or_interrupted', error=repr(exc), elapsed_seconds=round(train_yolo__time.monotonic() - started, 2)))
        raise

def train_yolo__cli():
    train_yolo__p = train_yolo__argparse.ArgumentParser()
    train_yolo__p.add_argument('--download-only', action='store_true')
    train_yolo__p.add_argument('--epochs', type=int, default=5)
    train_yolo__p.add_argument('--imgsz', type=int, default=640)
    train_yolo__p.add_argument('--batch', type=int, default=4)
    train_yolo__p.add_argument('--name', default='yolov8n_baseline_v1')
    train_yolo__p.add_argument('--dataset', type=train_yolo__Path, help='Alternative prepared dataset with validation.json and provenance.json')
    train_yolo__a = train_yolo__p.parse_args()
    if train_yolo__a.download_only:
        train_yolo__download_weights()
    else:
        if train_yolo__a.epochs < 1 or train_yolo__a.batch < 1 or train_yolo__a.imgsz < 32 or (train_yolo__Path(train_yolo__a.name).name != train_yolo__a.name):
            train_yolo__p.error('Invalid training size, epochs, batch or run name')
        train_yolo__train(train_yolo__a.epochs, train_yolo__a.imgsz, train_yolo__a.batch, train_yolo__a.name, train_yolo__a.dataset)
_compat.publish('module3.train_yolo', globals())
import json as train_v6_domain__json
import random as train_v6_domain__random
import string as train_v6_domain__string
import time as train_v6_domain__time
from pathlib import Path as train_v6_domain__Path
import cv2 as train_v6_domain__cv2
import numpy as train_v6_domain__np
import torch as train_v6_domain__torch
from PIL import Image as train_v6_domain__Image, ImageDraw as train_v6_domain__ImageDraw, ImageFont as train_v6_domain__ImageFont
from omegaconf import OmegaConf as train_v6_domain__OmegaConf
from rapidocr.inference_engine.pytorch.networks.main import ModelLoader as train_v6_domain__ModelLoader
from prepare_dataset import ROOT as train_v6_domain__ROOT, OUT as train_v6_domain__DATA
from train_yolo import sha as train_v6_domain__sha, write as train_v6_domain__write
from rapid_ocr_engine import RapidLocalOCR as train_v6_domain__RapidLocalOCR
from download_v6_training_weights import TARGET as train_v6_domain__TARGET, EXPECTED as train_v6_domain__EXPECTED
from train_domain_ocr import validation_identifiers as train_v6_domain__validation_identifiers
from iso6346 import check_digit as train_v6_domain__check_digit
train_v6_domain__OUT = train_v6_domain__ROOT / 'module3/outputs/v6_domain_v1'

def train_v6_domain__load_model():
    if train_v6_domain__sha(train_v6_domain__TARGET) != train_v6_domain__EXPECTED:
        raise ValueError('Unexpected pretrained tensor weights')
    return train_v6_domain__ModelLoader(train_v6_domain__OmegaConf.create(dict(model_root_dir=str(train_v6_domain__TARGET.parent), model_path=str(train_v6_domain__TARGET))), train_v6_domain__torch.device('cpu')).predictor

def train_v6_domain__synthetic(out, blocked):
    rng = train_v6_domain__random.Random(20261118)
    records = []
    fonts = [train_v6_domain__Path('C:/Windows/Fonts') / name for name in ['STENCIL.TTF', 'arialbd.ttf', 'consolab.ttf', 'bahnschrift.ttf']]
    for index in range(180):
        while True:
            body = ''.join(rng.choices(train_v6_domain__string.ascii_uppercase, k=3)) + 'U' + f'{rng.randrange(1000000):06d}'
            text = body + str(train_v6_domain__check_digit(body))
            if text not in blocked:
                break
        font_path = fonts[index % len(fonts)]
        font = train_v6_domain__ImageFont.truetype(str(font_path), rng.randint(28, 48))
        box = font.getbbox(text)
        im = train_v6_domain__Image.new('L', (box[2] - box[0] + 16, box[3] - box[1] + 16), 255)
        train_v6_domain__ImageDraw.Draw(im).text((8 - box[0], 8 - box[1]), text, fill=0, font=font)
        array = train_v6_domain__np.asarray(im)
        array = train_v6_domain__cv2.resize(array, None, fx=rng.uniform(0.65, 1.25), fy=1.0, interpolation=train_v6_domain__cv2.INTER_CUBIC)
        if rng.random() < 0.5:
            factor = rng.uniform(0.35, 0.8)
            array = train_v6_domain__cv2.resize(train_v6_domain__cv2.resize(array, None, fx=factor, fy=factor), (array.shape[1], array.shape[0]), interpolation=train_v6_domain__cv2.INTER_CUBIC)
        if rng.random() < 0.3:
            array = train_v6_domain__cv2.GaussianBlur(array, (3, 3), rng.uniform(0.3, 0.8))
        if rng.random() < 0.35:
            array = 255 - array
        path = out / f'synthetic_{index:03d}.png'
        train_v6_domain__cv2.imwrite(str(path), array)
        records.append(dict(file=path.name, target=text, synthetic=True, font=font_path.name, font_sha256=train_v6_domain__sha(font_path), sha256=train_v6_domain__sha(path)))
    return records

def train_v6_domain__train():
    if train_v6_domain__OUT.exists():
        raise FileExistsError('Preserving previous adaptation')
    train_v6_domain__OUT.mkdir(parents=True)
    train_v6_domain__torch.set_num_threads(2)
    train_v6_domain__torch.manual_seed(20261118)
    train_v6_domain__random.seed(20261118)
    source = train_v6_domain__ROOT / 'module3/outputs/complete_ocr_v1/corpus'
    manifest = train_v6_domain__json.loads(_compat.read_text(source / 'manifest.json'))
    annotations = [train_v6_domain__json.loads(s) for s in _compat.read_text(train_v6_domain__DATA / 'ocr_annotations.jsonl').splitlines()]
    blocked = train_v6_domain__validation_identifiers(annotations)
    rows = manifest['records']
    if any((r['split'] != 'train' or r['source_split'] != 'train' or r['target'] in blocked or (r['group'] in manifest['blocked_groups']) for r in rows)):
        raise ValueError('Training boundary failure')
    for r in rows:
        if train_v6_domain__sha(source / r['file']) != r['sha256']:
            raise ValueError('Changed real training crop')
    synth_dir = train_v6_domain__OUT / 'synthetic'
    synth_dir.mkdir()
    synth = train_v6_domain__synthetic(synth_dir, blocked)
    records = [r | dict(path=str(source / r['file']), synthetic=False) for r in rows] + [r | dict(path=str(synth_dir / r['file'])) for r in synth]
    (train_v6_domain__OUT / 'training_manifest.json').write_text(train_v6_domain__json.dumps(records, indent=2))
    images = [train_v6_domain__cv2.imread(r['path']) for r in records]
    rec = train_v6_domain__RapidLocalOCR(rec_variant='v6small').engine._load_rec_model()
    model = train_v6_domain__load_model()
    model.eval()
    characters = rec.postprocess_op.character
    mapping = {c: i for i, c in enumerate(characters)}
    ratio = max(rec.rec_image_shape[2] / rec.rec_image_shape[1], images[0].shape[1] / images[0].shape[0])
    x = rec.resize_norm_img(images[0], ratio)[None].astype(train_v6_domain__np.float32)
    with train_v6_domain__torch.no_grad():
        difference = float(train_v6_domain__np.abs(model(train_v6_domain__torch.from_numpy(x)).numpy() - rec.session(x)).max())
    if difference > 0.0001:
        raise ValueError('Pretrained runtime parity failed')
    for parameter in model.parameters():
        parameter.requires_grad = True
    model.head.ctc_head.train()
    head = list(model.head.ctc_head.parameters())
    head_ids = {id(p) for p in head}
    optimizer = train_v6_domain__torch.optim.AdamW([dict(params=[p for p in model.parameters() if id(p) not in head_ids], lr=2e-06), dict(params=head, lr=1e-05)], weight_decay=0.0001)
    lossfn = train_v6_domain__torch.nn.CTCLoss(blank=0, zero_infinity=False)
    history = []
    started = train_v6_domain__time.monotonic()
    plan = dict(status='running', real_regions=len(rows), synthetic_regions=len(synth), epochs=6, pretrained_sha256=train_v6_domain__EXPECTED, pretrained_onnx_parity_max_difference=difference, validation_or_test_images_used=False, shared_validation_identity_groups_excluded=True, selection='Fixed final epoch; no test selection', promoted=False)
    train_v6_domain__write(train_v6_domain__OUT / 'run_status.json', plan)
    for epoch in range(6):
        order = train_v6_domain__torch.randperm(len(records)).tolist()
        losses = []
        for start in range(0, len(order), 4):
            ids = order[start:start + 4]
            ratio = max(rec.rec_image_shape[2] / rec.rec_image_shape[1], max((images[i].shape[1] / images[i].shape[0] for i in ids)))
            batch = []
            for i in ids:
                im = train_v6_domain__np.clip(images[i].astype(float) * train_v6_domain__random.uniform(0.9, 1.1) + train_v6_domain__random.uniform(-6, 6), 0, 255).astype(train_v6_domain__np.uint8)
                batch.append(rec.resize_norm_img(im, ratio))
            x = train_v6_domain__torch.from_numpy(train_v6_domain__np.stack(batch).astype(train_v6_domain__np.float32))
            targets = train_v6_domain__torch.tensor([mapping[c] for i in ids for c in records[i]['target']], dtype=train_v6_domain__torch.long)
            optimizer.zero_grad()
            logp = model(x).log_softmax(2).permute(1, 0, 2)
            loss = lossfn(logp, targets, train_v6_domain__torch.full((len(ids),), logp.shape[0], dtype=train_v6_domain__torch.long), train_v6_domain__torch.full((len(ids),), 11, dtype=train_v6_domain__torch.long))
            if not train_v6_domain__torch.isfinite(loss):
                raise ValueError('Nonfinite CTC loss')
            loss.backward()
            train_v6_domain__torch.nn.utils.clip_grad_norm_(model.parameters(), 5)
            optimizer.step()
            losses.append(float(loss.detach()))
        history.append(dict(epoch=epoch + 1, training_ctc_loss=sum(losses) / len(losses)))
        train_v6_domain__write(train_v6_domain__OUT / 'run_status.json', plan | dict(history=history, completed_epochs=epoch + 1, elapsed_seconds=train_v6_domain__time.monotonic() - started))
        print('V6_DOMAIN', history[-1], flush=True)
    model.eval()
    train_v6_domain__torch.save(model.state_dict(), train_v6_domain__OUT / 'recognizer.pth')
    report = plan | dict(status='complete', history=history, training_seconds=train_v6_domain__time.monotonic() - started, checkpoint_sha256=train_v6_domain__sha(train_v6_domain__OUT / 'recognizer.pth'), training_manifest_sha256=train_v6_domain__sha(train_v6_domain__OUT / 'training_manifest.json'), source_corpus_manifest_sha256=train_v6_domain__sha(source / 'manifest.json'), backbone_learning_rate=2e-06, head_learning_rate=1e-05, batch_size=4, seed=20261118, batch_norm_running_statistics='retained', synthetic_is_real_validation=False)
    train_v6_domain__write(train_v6_domain__OUT / 'summary.json', report)
    train_v6_domain__write(train_v6_domain__OUT / 'run_status.json', report)
    print(train_v6_domain__json.dumps(report, indent=2))

def train_v6_domain__cli():
    train_v6_domain__train()
_compat.publish('module3.train_v6_domain', globals())
import json as adapted_v6_reader__json
import cv2 as adapted_v6_reader__cv2
import numpy as adapted_v6_reader__np
import torch as adapted_v6_reader__torch
from train_yolo import sha as adapted_v6_reader__sha
from train_v6_domain import load_model as adapted_v6_reader__load_model, OUT as adapted_v6_reader__OUT
from rapid_ocr_engine import RapidLocalOCR as adapted_v6_reader__RapidLocalOCR
from ctc_iso_decoder import NeuralISOReader as adapted_v6_reader__NeuralISOReader, collapse_probabilities as adapted_v6_reader__collapse_probabilities

class adapted_v6_reader__AdaptedV6Reader:

    def __init__(self):
        adapted_v6_reader__torch.set_num_threads(2)
        report = adapted_v6_reader__json.loads(_compat.read_text(adapted_v6_reader__OUT / 'summary.json'))
        checkpoint = adapted_v6_reader__OUT / 'recognizer.pth'
        if report['status'] != 'complete' or adapted_v6_reader__sha(checkpoint) != report['checkpoint_sha256']:
            raise ValueError('Incomplete or changed adaptation')
        self.native = adapted_v6_reader__NeuralISOReader(adapted_v6_reader__RapidLocalOCR(rec_variant='v6small'))
        self.model = adapted_v6_reader__load_model()
        self.model.load_state_dict(adapted_v6_reader__torch.load(checkpoint, map_location='cpu', weights_only=True))
        self.model.eval()

    def probabilities(self, image):
        if image.ndim == 2:
            image = adapted_v6_reader__cv2.cvtColor(image, adapted_v6_reader__cv2.COLOR_GRAY2BGR)
        rec = self.native.recognizer
        ratio = max(rec.rec_image_shape[2] / rec.rec_image_shape[1], image.shape[1] / image.shape[0])
        x = rec.resize_norm_img(image, ratio)[None].astype(adapted_v6_reader__np.float32)
        with adapted_v6_reader__torch.no_grad():
            raw = self.model(adapted_v6_reader__torch.from_numpy(x)).numpy()
        greedy = rec.postprocess_op(raw, False)[0][0]
        return (adapted_v6_reader__collapse_probabilities(raw[0], self.native.groups), dict(text=greedy[0], score=float(greedy[1])))
_compat.publish('module3.adapted_v6_reader', globals())
import math as checksum_candidate_experiment__math
from iso6346 import validate as checksum_candidate_experiment__validate

def checksum_candidate_experiment__select(candidates, min_evidence=0.5, min_relative_probability=0.05, min_margin=2.0):
    if not candidates:
        return dict(raw=None, selected=None, reason='no_full_neural_candidate')
    raw = candidates[0]
    valid = [c for c in candidates if checksum_candidate_experiment__validate(c['text'])['check_digit_valid'] and c['evidence_score'] >= min_evidence and (sum((a != b for a, b in zip(c['text'], raw['text']))) <= 1) and (c['sequence_log_probability'] - raw['sequence_log_probability'] >= checksum_candidate_experiment__math.log(min_relative_probability))]
    if not valid:
        return dict(raw=raw, selected=None, reason='no_supported_valid_candidate')
    best = valid[0]
    if len(valid) > 1 and best['sequence_log_probability'] - valid[1]['sequence_log_probability'] < checksum_candidate_experiment__math.log(min_margin):
        return dict(raw=raw, selected=None, reason='ambiguous_valid_neural_candidates')
    return dict(raw=raw, selected=best, changed_from_raw=best['text'] != raw['text'], checksum_used_for_selection=True, reason='experimental_neural_candidate', automatic_clearance=False, confidence_calibrated=False)
_compat.publish('module3.checksum_candidate_experiment', globals())
import cv2 as text_rectification__cv2
import numpy as text_rectification__np

def text_rectification__rectify_quad(image, polygon, target_short_side=None, padding=0.0):
    points = text_rectification__np.asarray(polygon, text_rectification__np.float32)
    hull = text_rectification__cv2.convexHull(points).reshape(-1, 2)
    if len(hull) != 4:
        hull = text_rectification__cv2.boxPoints(text_rectification__cv2.minAreaRect(points))
    if text_rectification__cv2.contourArea(hull, oriented=True) < 0:
        hull = hull[::-1]
    lengths = text_rectification__np.linalg.norm(text_rectification__np.roll(hull, -1, axis=0) - hull, axis=1)
    pair = 0 if lengths[0] + lengths[2] <= lengths[1] + lengths[3] else 1
    choices = [pair, pair + 2]
    start = min(choices, key=lambda i: tuple(((hull[i] + hull[(i + 1) % 4]) / 2)[::-1]))
    source = text_rectification__np.roll(hull, -start, axis=0).astype(text_rectification__np.float32)
    width = max(4, round(float((lengths[start] + lengths[(start + 2) % 4]) / 2)))
    height = max(4, round(float((lengths[(start + 1) % 4] + lengths[(start + 3) % 4]) / 2)))
    scale = min(6.0, max(1.0, target_short_side / width)) if target_short_side else 1.0
    scale = min(scale, 3200 / height)
    pad = max(0, padding * width)
    w = max(4, round((width + pad * 2) * scale))
    h = max(4, round((height + pad * 2) * scale))
    lo = pad * scale
    target = text_rectification__np.asarray([[lo, lo], [w - 1 - lo, lo], [w - 1 - lo, h - 1 - lo], [lo, h - 1 - lo]], text_rectification__np.float32)
    return text_rectification__cv2.warpPerspective(image, text_rectification__cv2.getPerspectiveTransform(source, target), (w, h), flags=text_rectification__cv2.INTER_CUBIC, borderMode=text_rectification__cv2.BORDER_REPLICATE)

def text_rectification__grayscale_stacks(gray):
    """Preserve grayscale glyph pixels; threshold is used only for segmentation."""
    if gray.ndim == 3:
        gray = text_rectification__cv2.cvtColor(gray, text_rectification__cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    if h < 2.5 * w or w < 4:
        return []
    scale = max(1.0, 48 / w)
    if scale > 1:
        gray = text_rectification__cv2.resize(gray, None, fx=scale, fy=scale, interpolation=text_rectification__cv2.INTER_CUBIC)
    h, w = gray.shape
    _, light = text_rectification__cv2.threshold(gray, 0, 255, text_rectification__cv2.THRESH_BINARY + text_rectification__cv2.THRESH_OTSU)
    results = []
    for polarity, mask in [('light', light), ('dark', 255 - light)]:
        if not 0.02 < (mask > 0).mean() < 0.65:
            continue
        mask = mask.copy()
        n, components, stats, _ = text_rectification__cv2.connectedComponentsWithStats(mask)
        for i in range(1, n):
            x, y, cw, ch, area = stats[i]
            if ch > h * 0.45 and cw < w * 0.4 or area < 3:
                mask[components == i] = 0
        for fraction in [0.08, 0.16]:
            active = text_rectification__np.flatnonzero((mask > 0).sum(axis=1) >= max(2, w * fraction))
            if not len(active):
                continue
            breaks = text_rectification__np.flatnonzero(text_rectification__np.diff(active) > 1)
            starts = text_rectification__np.r_[active[0], active[breaks + 1]]
            ends = text_rectification__np.r_[active[breaks] + 1, active[-1] + 1]
            runs = [(int(a), int(b)) for a, b in zip(starts, ends) if 0.25 * w <= b - a <= 2.4 * w]
            if not 4 <= len(runs) <= 16:
                continue
            pieces = []
            for a, b in runs:
                columns = text_rectification__np.flatnonzero((mask[a:b] > 0).sum(axis=0))
                if not len(columns):
                    continue
                left = max(0, int(columns[0]) - 2)
                right = min(w, int(columns[-1]) + 3)
                piece = gray[max(0, a - 1):min(h, b + 1), left:right]
                if polarity == 'light':
                    piece = 255 - piece
                ph, pw = piece.shape
                piece = text_rectification__cv2.resize(piece, (max(5, round(48 * pw / ph)), 48), interpolation=text_rectification__cv2.INTER_CUBIC)
                pieces.append(text_rectification__cv2.copyMakeBorder(piece, 8, 8, 5, 5, text_rectification__cv2.BORDER_CONSTANT, value=255))
            if len(pieces) >= 4:
                results.append((f'gray_{polarity}_{fraction}', text_rectification__np.concatenate(pieces, axis=1), len(pieces)))
    return results

def text_rectification__iso_stacks(gray):
    """Eleven-cell DP reflow from the ISO grammar, not an expected identifier.

    The search balances inter-character whitespace and cell height. Original
    grayscale pixels are retained. Output is a hypothesis, never a valid read.
    """
    if gray.ndim == 3:
        gray = text_rectification__cv2.cvtColor(gray, text_rectification__cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    if h < 2.5 * w or h < 33:
        return []
    scale = min(3.0, max(1.0, 40 / w))
    if scale > 1:
        gray = text_rectification__cv2.resize(gray, None, fx=scale, fy=scale, interpolation=text_rectification__cv2.INTER_CUBIC)
    h, w = gray.shape
    _, light = text_rectification__cv2.threshold(gray, 0, 255, text_rectification__cv2.THRESH_BINARY + text_rectification__cv2.THRESH_OTSU)
    outputs = []
    for polarity, mask in [('light', light), ('dark', 255 - light)]:
        if not 0.02 < (mask > 0).mean() < 0.7:
            continue
        projection = (mask > 0).sum(axis=1).astype(float)
        projection = text_rectification__np.maximum(0, projection - text_rectification__np.percentile(projection, 10))
        occupied = text_rectification__np.flatnonzero(projection > max(1.0, w * 0.06))
        if not len(occupied):
            continue
        top, bottom = (int(occupied[0]), int(occupied[-1]) + 1)
        projection = projection[top:bottom]
        length = len(projection)
        average = length / 11
        if average < 3:
            continue
        cut_cost = text_rectification__np.convolve(projection, text_rectification__np.ones(3) / 3, mode='same') / max(1.0, projection.max())
        minimum = max(2, int(average * 0.45))
        maximum = max(minimum + 1, int(average * 1.8))
        dp = text_rectification__np.full((12, length + 1), text_rectification__np.inf)
        back = text_rectification__np.full((12, length + 1), -1, int)
        dp[0, 0] = 0
        for count in range(1, 12):
            for end in range(count * minimum, min(length, count * maximum) + 1):
                low = max(0, end - maximum)
                high = end - minimum
                positions = text_rectification__np.arange(low, high + 1)
                costs = dp[count - 1, positions] + 0.16 * ((end - positions - average) / average) ** 2
                pick = int(text_rectification__np.argmin(costs))
                if text_rectification__np.isfinite(costs[pick]):
                    dp[count, end] = costs[pick] + (float(cut_cost[end]) if end < length else 0)
                    back[count, end] = int(positions[pick])
        if not text_rectification__np.isfinite(dp[11, length]):
            continue
        cuts = [length]
        end = length
        for count in range(11, 0, -1):
            end = int(back[count, end])
            cuts.append(end)
        cuts = cuts[::-1]
        pieces = []
        for a, b in zip(cuts, cuts[1:]):
            y0, y1 = (top + a, top + b)
            ink = mask[y0:y1]
            rows = text_rectification__np.flatnonzero((ink > 0).sum(1) > max(1, w * 0.06))
            columns = text_rectification__np.flatnonzero((ink > 0).sum(0) > 0)
            if not len(rows) or not len(columns):
                break
            y0 += int(rows[0])
            y1 = top + a + int(rows[-1]) + 1
            left = max(0, int(columns[0]) - 1)
            right = min(w, int(columns[-1]) + 2)
            piece = gray[y0:y1, left:right]
            if polarity == 'light':
                piece = 255 - piece
            ph, pw = piece.shape
            piece = text_rectification__cv2.resize(piece, (max(5, round(pw * 48 / ph)), 48), interpolation=text_rectification__cv2.INTER_CUBIC)
            pieces.append(text_rectification__cv2.copyMakeBorder(piece, 8, 8, 5, 5, text_rectification__cv2.BORDER_CONSTANT, value=255))
        if len(pieces) == 11:
            outputs.append((f'iso11_{polarity}', text_rectification__np.concatenate(pieces, axis=1)))
            spaced = []
            for piece in pieces:
                padding = max(0, 64 - piece.shape[1])
                left = padding // 2
                spaced.append(text_rectification__cv2.copyMakeBorder(piece, 0, 0, left, padding - left, text_rectification__cv2.BORDER_CONSTANT, value=255))
            outputs.append((f'iso11_{polarity}_spaced', text_rectification__np.concatenate(spaced, axis=1)))
    return outputs
_compat.publish('module3.text_rectification', globals())
import cv2 as neural_text_reader__cv2
import numpy as neural_text_reader__np
from ctc_iso_decoder import NeuralISOReader as neural_text_reader__NeuralISOReader, decode_iso as neural_text_reader__decode_iso
from text_rectification import grayscale_stacks as neural_text_reader__grayscale_stacks

def neural_text_reader__crop_bounds(box, width, height, padding=0.1):
    x1, y1, x2, y2 = map(float, box)
    if not neural_text_reader__np.isfinite([x1, y1, x2, y2, padding]).all() or padding < 0 or x2 <= x1 or (y2 <= y1):
        raise ValueError('Invalid predicted text box')
    px = (x2 - x1) * padding
    py = (y2 - y1) * padding
    bounds = (max(0, int(neural_text_reader__np.floor(x1 - px))), max(0, int(neural_text_reader__np.floor(y1 - py))), min(width, int(neural_text_reader__np.ceil(x2 + px))), min(height, int(neural_text_reader__np.ceil(y2 + py))))
    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
        raise ValueError('Box outside image')
    return bounds

def neural_text_reader__recognition_views(crop):
    gray = neural_text_reader__cv2.cvtColor(crop, neural_text_reader__cv2.COLOR_BGR2GRAY) if crop.ndim == 3 else crop
    if not gray.size:
        return []
    views = [(f'rotation_{k * 90}', neural_text_reader__np.ascontiguousarray(neural_text_reader__np.rot90(gray, k))) for k in range(4)]
    for k in (0, 2):
        for name, view, count in neural_text_reader__grayscale_stacks(neural_text_reader__np.ascontiguousarray(neural_text_reader__np.rot90(gray, k))):
            views.append((f'{k}_{name}_{count}', view))
    return views

def neural_text_reader__elongated_crop_bounds(box, width, height, short_padding=0.25, long_padding=0.02):
    """Keep side strokes while limiting neighboring text along a long code column."""
    neural_text_reader__crop_bounds(box, width, height, 0.0)
    x1, y1, x2, y2 = map(float, box)
    bw = x2 - x1
    bh = y2 - y1
    if max(bw, bh) < 2.5 * min(bw, bh):
        return neural_text_reader__crop_bounds(box, width, height, 0.1)
    px = bw * (short_padding if bh > bw else long_padding)
    py = bh * (long_padding if bh > bw else short_padding)
    return neural_text_reader__crop_bounds((x1 - px, y1 - py, x2 + px, y2 + py), width, height, 0.0)

class neural_text_reader__PredictedCropReader:

    def __init__(self, engine):
        self.reader = neural_text_reader__NeuralISOReader(engine)

    def read(self, crop):
        hypotheses = []
        for name, view in neural_text_reader__recognition_views(crop):
            p, greedy = self.reader.probabilities(view)
            hypotheses.append(dict(view=name, greedy=greedy, constrained=neural_text_reader__decode_iso(p)))
        full = [h for h in hypotheses if h['constrained']]
        chosen = max(full, key=lambda h: h['constrained']['evidence_score']) if full else None
        return dict(selected=chosen, hypotheses=hypotheses, annotations_used=False, confidence_calibrated=False, automatic_clearance=False)
_compat.publish('module3.neural_text_reader', globals())
from neural_text_reader import recognition_views as bounded_neural_reader__recognition_views
from ctc_iso_decoder import NeuralISOReader as bounded_neural_reader__NeuralISOReader, decode_iso_candidates as bounded_neural_reader__decode_iso_candidates
from checksum_candidate_experiment import select as bounded_neural_reader__select

class bounded_neural_reader__BoundedReader:

    def __init__(self, engine):
        self.reader = bounded_neural_reader__NeuralISOReader(engine)

    def read(self, crop, deskew=False):
        views = [(name, view, False) for name, view in bounded_neural_reader__recognition_views(crop)]
        if deskew:
            from component_deskew import views as component_views
            views.extend(((name, view, True) for name, view in component_views(crop)))
        hypotheses = []
        for name, view, is_deskew in views:
            p, greedy = self.reader.probabilities(view)
            hypotheses.append(dict(view=name, is_deskew=is_deskew, greedy=greedy, **bounded_neural_reader__select(bounded_neural_reader__decode_iso_candidates(p, beam_size=64))))

        def best(items):
            valid = [r['selected'] for r in items if r['selected']]
            return max(valid, key=lambda r: r['sequence_log_probability']) if valid else None
        return dict(baseline=best([r for r in hypotheses if not r['is_deskew']]), with_deskew=best(hypotheses) if deskew else None, hypotheses=hypotheses, checksum_used_for_selection=True, annotations_used=False, automatic_clearance=False)
_compat.publish('module3.bounded_neural_reader', globals())
import math as component_deskew__math
import cv2 as component_deskew__cv2
import numpy as component_deskew__np
from rapid_ocr_engine import rotate_bound as component_deskew__rotate_bound
from text_rectification import grayscale_stacks as component_deskew__grayscale_stacks

def component_deskew__views(crop):
    gray = component_deskew__cv2.cvtColor(crop, component_deskew__cv2.COLOR_BGR2GRAY) if crop.ndim == 3 else crop
    h, w = gray.shape
    if min(h, w) < 5:
        return []
    _, mask = component_deskew__cv2.threshold(gray, 0, 255, component_deskew__cv2.THRESH_BINARY + component_deskew__cv2.THRESH_OTSU)
    angles = []
    output = []
    for polarity, ink in [('light', mask), ('dark', 255 - mask)]:
        if not 0.005 < (ink > 0).mean() < 0.65:
            continue
        n, _, stats, centers = component_deskew__cv2.connectedComponentsWithStats(ink)
        keep = [i for i in range(1, n) if stats[i, 4] >= 3 and stats[i, 2] < w * 0.8 and (stats[i, 3] < h * 0.8) and (stats[i, 4] < h * w * 0.2)]
        if len(keep) < 4:
            continue
        points = centers[keep]
        centered = points - points.mean(0)
        _, s, v = component_deskew__np.linalg.svd(centered, full_matrices=False)
        if len(s) < 2 or s[0] < 3 * max(s[1], 1.0):
            continue
        angle = component_deskew__math.degrees(component_deskew__math.atan2(v[0, 1], v[0, 0])) % 180
        if any((abs(angle - a) < 2 for a in angles)):
            continue
        angles.append(angle)
        for extra in (0, 180):
            output.append((f'components_{polarity}_horizontal_{extra}', component_deskew__rotate_bound(gray, angle + extra)))
        upright = component_deskew__rotate_bound(gray, angle - 90)
        for k in (0, 2):
            for name, view, count in component_deskew__grayscale_stacks(component_deskew__np.ascontiguousarray(component_deskew__np.rot90(upright, k))):
                output.append((f'components_{polarity}_stack_{k}_{name}_{count}', view))
    return output
_compat.publish('module3.component_deskew', globals())
from collections import Counter as prepare_text_crops__Counter
import hashlib as prepare_text_crops__hashlib
import json as prepare_text_crops__json
from pathlib import Path as prepare_text_crops__Path
import random as prepare_text_crops__random
import numpy as prepare_text_crops__np
from PIL import Image as prepare_text_crops__Image
import yaml as prepare_text_crops__yaml
from prepare_dataset import ROOT as prepare_text_crops__ROOT, OUT as prepare_text_crops__FULL
from crop_geometry import crop_bounds as prepare_text_crops__crop_bounds, project_box as prepare_text_crops__project_box, yolo_to_xyxy as prepare_text_crops__yolo_to_xyxy
prepare_text_crops__OUT = prepare_text_crops__ROOT / 'datasets/mod3/prepared/trudi_text_crops_v1'

def prepare_text_crops__read_rows(path):
    return [list(map(float, line.split())) for line in _compat.read_text(path).splitlines() if line.strip()]

def prepare_text_crops__prepare(train_cap=512, val_cap=192, seed=42):
    if prepare_text_crops__OUT.exists():
        raise FileExistsError(f'Preserving existing crop experiment: {prepare_text_crops__OUT}')
    records, split_stats = ([], {})
    for split, cap in [('train', train_cap), ('val', val_cap)]:
        rng = prepare_text_crops__random.Random(seed + (0 if split == 'train' else 1))
        parents = []
        for path in sorted((prepare_text_crops__FULL / 'labels' / split).glob('*.txt')):
            image = prepare_text_crops__FULL / 'images' / split / (path.stem + '.jpg')
            with prepare_text_crops__Image.open(image) as im:
                width, height = im.size
            rows = prepare_text_crops__read_rows(path)
            texts = prepare_text_crops__yolo_to_xyxy(rows, width, height, {3})
            candidates = []
            for index, cls, box in prepare_text_crops__yolo_to_xyxy(rows, width, height, {0, 1, 2}):
                bounds = prepare_text_crops__crop_bounds(box, width, height)
                if min(bounds[2] - bounds[0], bounds[3] - bounds[1]) < 32:
                    continue
                intersected = [(i, prepare_text_crops__project_box(t, bounds)) for i, _, t in texts if prepare_text_crops__project_box(t, bounds) is not None]
                candidates.append(dict(parent=path.stem, unit_index=index, unit_class=cls, bounds=bounds, texts=intersected, source_image=str(image.relative_to(prepare_text_crops__ROOT)), source_label_sha256=prepare_text_crops__hashlib.sha256(_compat.read_bytes(path)).hexdigest()))
            positives = [c for c in candidates if c['texts']]
            negatives = [c for c in candidates if not c['texts']]
            rng.shuffle(positives)
            rng.shuffle(negatives)
            prefer_negative = rng.random() < 0.2 and bool(negatives)
            ordered = negatives[:1] + positives + negatives[1:] if prefer_negative else positives + negatives
            if ordered:
                parents.append(ordered)
        rng.shuffle(parents)
        selected = []
        depth = 0
        while len(selected) < cap:
            batch = [p[depth] for p in parents if len(p) > depth]
            if not batch:
                break
            selected.extend(batch[:cap - len(selected)])
            depth += 1
        for folder in ['images', 'labels']:
            (prepare_text_crops__OUT / folder / split).mkdir(parents=True, exist_ok=True)
        by_parent = {}
        for c in selected:
            by_parent.setdefault(c['parent'], []).append(c)
        boxes, empty = (0, 0)
        short_sides = []
        for parent, items in by_parent.items():
            with prepare_text_crops__Image.open(prepare_text_crops__ROOT / items[0]['source_image']) as source:
                source = source.convert('RGB')
                for c in items:
                    stem = f'{parent}_u{c['unit_index']:04d}'
                    bounds = c['bounds']
                    crop = source.crop(bounds)
                    crop.save(prepare_text_crops__OUT / 'images' / split / (stem + '.jpg'), quality=95)
                    width, height = crop.size
                    lines, visibility = ([], [])
                    for original_index, (b, fraction) in c['texts']:
                        x0, y0, x1, y1 = b
                        lines.append('0 ' + ' '.join((f'{v:.8f}' for v in [(x0 + x1) / 2 / width, (y0 + y1) / 2 / height, (x1 - x0) / width, (y1 - y0) / height])))
                        visibility.append(dict(original_text_index=original_index, visible_bbox_fraction=float(fraction)))
                        short_sides.append(min(x1 - x0, y1 - y0) * 384 / max(width, height))
                    text = '\n'.join(lines) + ('\n' if lines else '')
                    label = prepare_text_crops__OUT / 'labels' / split / (stem + '.txt')
                    label.write_text(text, encoding='utf-8', newline='\n')
                    boxes += len(lines)
                    empty += not bool(lines)
                    records.append({k: v for k, v in c.items() if k != 'texts'} | dict(split=split, crop_stem=stem, crop_size=[width, height], text_boxes=len(lines), visibility=visibility, label_sha256=prepare_text_crops__hashlib.sha256(_compat.read_bytes(label)).hexdigest()))
        split_stats[split] = dict(crops=len(selected), parent_images=len(by_parent), text_boxes=boxes, empty_text_crops=empty, median_text_box_short_side_at_384px=float(prepare_text_crops__np.median(short_sides)) if short_sides else None)
    (prepare_text_crops__OUT / 'data.yaml').write_text(prepare_text_crops__yaml.safe_dump(dict(path=prepare_text_crops__OUT.as_posix(), train='images/train', val='images/val', names={0: 'id_text'}), sort_keys=False))
    (prepare_text_crops__OUT / 'provenance.json').write_text(prepare_text_crops__json.dumps(records, indent=2))
    report = dict(status='passed', seed=seed, splits=split_stats, padding_fraction=0.05, minimum_crop_side_px=32, training_image_size=384, test_crops_created=False, policy='Fixed parent-first pilot sample, with ~20% preference for empty-text units when available; all positive-area text intersections retained.', cautions=['Conditional crop validation uses ground-truth unit boxes and is not an end-to-end score.', 'Text may be partial at crop boundaries; visibility is recorded. No OCR ground truth is invented.', 'Sampling changes the population. Compare full-image strategies separately on all 147 validation images.', 'Different class count, image scale and training budget prevent attribution solely to cropping.'])
    (prepare_text_crops__OUT / 'validation.json').write_text(prepare_text_crops__json.dumps(report, indent=2))
    (prepare_text_crops__OUT / 'ATTRIBUTION.md').write_text('TRUDI © 2025 Emre Gülsoylu, CC BY-SA 4.0. https://github.com/egulsoylu/trudi\nChanges: padded unit crops, coordinate translation/clipping, single ID-text class, fixed pilot sampling. Original files unchanged.\n')
    print(prepare_text_crops__json.dumps(report, indent=2))
    return report

def prepare_text_crops__cli():
    prepare_text_crops__prepare()
_compat.publish('module3.prepare_text_crops', globals())
from collections import Counter as evaluate_text_pipeline__Counter
import json as evaluate_text_pipeline__json
from pathlib import Path as evaluate_text_pipeline__Path
import time as evaluate_text_pipeline__time
import numpy as evaluate_text_pipeline__np
from train_yolo import ROOT as evaluate_text_pipeline__ROOT, runtime as evaluate_text_pipeline__runtime, sha as evaluate_text_pipeline__sha, write as evaluate_text_pipeline__write
from prepare_dataset import OUT as evaluate_text_pipeline__DATA
from prepare_text_crops import read_rows as evaluate_text_pipeline__read_rows
from crop_geometry import yolo_to_xyxy as evaluate_text_pipeline__yolo_to_xyxy, crop_bounds as evaluate_text_pipeline__crop_bounds, unproject_boxes as evaluate_text_pipeline__unproject_boxes

def evaluate_text_pipeline__ious(box, boxes):
    boxes = evaluate_text_pipeline__np.asarray(boxes, dtype=float).reshape(-1, 4)
    if not len(boxes):
        return evaluate_text_pipeline__np.empty(0)
    left = evaluate_text_pipeline__np.maximum(box[:2], boxes[:, :2])
    right = evaluate_text_pipeline__np.minimum(box[2:], boxes[:, 2:])
    area = evaluate_text_pipeline__np.maximum(0, right - left).prod(axis=1)
    union = evaluate_text_pipeline__np.prod(evaluate_text_pipeline__np.maximum(0, evaluate_text_pipeline__np.asarray(box[2:]) - box[:2])) + evaluate_text_pipeline__np.maximum(0, boxes[:, 2:] - boxes[:, :2]).prod(axis=1) - area
    return area / evaluate_text_pipeline__np.maximum(union, 1e-12)

def evaluate_text_pipeline__score_predictions(items, confidence=0.25):
    n_gt = sum((len(g) for g, _ in items))
    outcomes = []
    for ground_truth, predictions in items:
        used = set()
        for row in sorted(predictions, key=lambda r: -r[4]):
            overlaps = evaluate_text_pipeline__ious(evaluate_text_pipeline__np.asarray(row[:4]), ground_truth)
            available = [i for i, v in enumerate(overlaps) if v >= 0.5 and i not in used]
            match = max(available, key=lambda i: overlaps[i]) if available else None
            if match is not None:
                used.add(match)
            outcomes.append((float(row[4]), int(match is not None)))
    outcomes.sort(key=lambda x: -x[0])
    tp = evaluate_text_pipeline__np.cumsum([o[1] for o in outcomes], dtype=float)
    fp = evaluate_text_pipeline__np.cumsum([1 - o[1] for o in outcomes], dtype=float)
    recall = tp / max(n_gt, 1)
    precision = tp / evaluate_text_pipeline__np.maximum(tp + fp, 1)
    ap = float(evaluate_text_pipeline__np.mean([evaluate_text_pipeline__np.max(precision[recall >= r], initial=0) for r in evaluate_text_pipeline__np.linspace(0, 1, 101)])) if n_gt else None
    selected = [o for o in outcomes if o[0] >= confidence]
    true = sum((v for _, v in selected))
    return dict(images=len(items), gt_text_boxes=n_gt, predictions=len(outcomes), AP50_101=ap, precision_at_025=true / max(len(selected), 1), recall_at_025=true / max(n_gt, 1), true_positives_at_025=true, predictions_at_025=len(selected))

def evaluate_text_pipeline__suppress(predictions, threshold=0.7, cap=1000):
    import torch
    from torchvision.ops import nms
    p = evaluate_text_pipeline__np.asarray(predictions, dtype=evaluate_text_pipeline__np.float32).reshape(-1, 5)
    if not len(p):
        return []
    selected = nms(torch.tensor(p[:, :4]), torch.tensor(p[:, 4]), threshold)[:cap].numpy()
    return p[selected].tolist()

def evaluate_text_pipeline__infer_crops(model, image, units):
    crops, bounds = ([], [])
    height, width = image.shape[:2]
    seen = set()
    for unit in units:
        b = evaluate_text_pipeline__crop_bounds(unit, width, height)
        if min(b[2] - b[0], b[3] - b[1]) < 32 or b in seen:
            continue
        seen.add(b)
        bounds.append(b)
        crops.append(image[b[1]:b[3], b[0]:b[2]])
    predictions = []
    for start in range(0, len(crops), 8):
        results = model.predict(crops[start:start + 8], device='cpu', imgsz=384, rect=False, conf=0.001, iou=0.7, max_det=100, verbose=False)
        for index, result in enumerate(results, start):
            boxes = evaluate_text_pipeline__unproject_boxes(result.boxes.xyxy.numpy(), bounds[index])
            predictions.extend(evaluate_text_pipeline__np.column_stack([boxes, result.boxes.conf.numpy()]).tolist())
    return (evaluate_text_pipeline__suppress(predictions), len(crops))

def evaluate_text_pipeline__evaluate(checkpoint, out):
    import cv2
    YOLO = evaluate_text_pipeline__runtime()
    full_checkpoint = evaluate_text_pipeline__ROOT / 'module3/outputs/training/yolov8n_baseline_v1/weights/best.pt'
    full, text = (YOLO(str(full_checkpoint)), YOLO(str(checkpoint)))
    if text.names != {0: 'id_text'}:
        raise ValueError('Expected the dedicated single-class text model')
    out.mkdir(parents=True, exist_ok=True)
    items = {k: [] for k in ['full_frame_baseline', 'oracle_unit_crops', 'predicted_unit_crops']}
    crop_counts = evaluate_text_pipeline__Counter()
    details = []
    started = evaluate_text_pipeline__time.monotonic()
    files = sorted((evaluate_text_pipeline__DATA / 'images/val').glob('*.jpg'))
    for i, path in enumerate(files, 1):
        image = cv2.imread(str(path))
        height, width = image.shape[:2]
        rows = evaluate_text_pipeline__read_rows(evaluate_text_pipeline__DATA / 'labels/val' / (path.stem + '.txt'))
        gt = [b for _, _, b in evaluate_text_pipeline__yolo_to_xyxy(rows, width, height, {3})]
        oracle = [b for _, _, b in evaluate_text_pipeline__yolo_to_xyxy(rows, width, height, {0, 1, 2})]
        result = full.predict(image, device='cpu', imgsz=640, conf=0.001, iou=0.7, max_det=1000, verbose=False)[0]
        detections = evaluate_text_pipeline__np.column_stack([result.boxes.xyxy.numpy(), result.boxes.conf.numpy(), result.boxes.cls.numpy()])
        baseline = evaluate_text_pipeline__suppress([r[:5] for r in detections if int(r[5]) == 3])
        predicted = sorted([r for r in detections if int(r[5]) in {0, 1, 2} and r[4] >= 0.25], key=lambda r: -r[4])[:50]
        predicted_units = [r[:4] for r in predicted]
        oracle_pred, n_oracle = evaluate_text_pipeline__infer_crops(text, image, oracle)
        predicted_pred, n_predicted = evaluate_text_pipeline__infer_crops(text, image, predicted_units)
        for name, pred in [('full_frame_baseline', baseline), ('oracle_unit_crops', oracle_pred), ('predicted_unit_crops', predicted_pred)]:
            items[name].append((gt, pred))
        crop_counts['oracle'] += n_oracle
        crop_counts['predicted'] += n_predicted
        details.append(dict(image=path.name, gt_text_boxes=len(gt), oracle_crops=n_oracle, predicted_crops=n_predicted, full_frame_predictions=len(baseline), oracle_predictions=len(oracle_pred), pipeline_predictions=len(predicted_pred)))
        if i % 10 == 0 or i == len(files):
            print(f'Full-image text comparison: {i}/{len(files)}, elapsed {evaluate_text_pipeline__time.monotonic() - started:.1f}s', flush=True)
        evaluate_text_pipeline__write(out / 'progress.json', dict(status='running', completed_images=i, total_images=len(files)))
    summary = dict(status='complete', split='validation', test_images_evaluated=False, full_model_sha256=evaluate_text_pipeline__sha(full_checkpoint), crop_model_sha256=evaluate_text_pipeline__sha(checkpoint), strategies={k: evaluate_text_pipeline__score_predictions(v) for k, v in items.items()}, crop_counts=dict(crop_counts), elapsed_seconds=round(evaluate_text_pipeline__time.monotonic() - started, 2), protocol=dict(min_text_confidence=0.001, operating_confidence=0.25, match_iou=0.5, global_nms_iou=0.7, max_per_crop=100, max_per_frame=1000, unit_confidence=0.25, max_predicted_units_per_frame=50, crop_image_size=384, full_image_size=640, padding=0.05, minimum_crop_side=32), limitations=['Oracle unit crops use ground truth and are not deployable; predicted-unit results count first-stage misses.', 'Conditional crop mAP is not comparable directly to full-image AP; this report uses all original-image text labels.', 'Different class counts/resolution/training sets and budgets mean this is a strategy comparison, not a crop-only causal ablation.', 'Short single-seed validation experiment; test and scene-independent validation remain pending.', 'AP50_101 uses the documented evaluator, not a claim of exact Ultralytics AP equivalence.'])
    evaluate_text_pipeline__write(out / 'comparison.json', summary)
    evaluate_text_pipeline__write(out / 'per_image_counts.json', details)
    evaluate_text_pipeline__write(out / 'progress.json', dict(status='complete', completed_images=len(files), total_images=len(files)))
    print(evaluate_text_pipeline__json.dumps(summary, indent=2))
    return summary

def evaluate_text_pipeline__cli():
    import argparse as evaluate_text_pipeline__argparse
    evaluate_text_pipeline__p = evaluate_text_pipeline__argparse.ArgumentParser()
    evaluate_text_pipeline__p.add_argument('--checkpoint', type=evaluate_text_pipeline__Path, default=evaluate_text_pipeline__ROOT / 'module3/outputs/training/yolov8n_text_crops_v1/weights/best.pt')
    evaluate_text_pipeline__p.add_argument('--out', type=evaluate_text_pipeline__Path, default=evaluate_text_pipeline__ROOT / 'module3/outputs/text_comparison_v1')
    evaluate_text_pipeline__a = evaluate_text_pipeline__p.parse_args()
    evaluate_text_pipeline__evaluate(evaluate_text_pipeline__a.checkpoint, evaluate_text_pipeline__a.out)
_compat.publish('module3.evaluate_text_pipeline', globals())
import argparse as detect_tiled_text__argparse
import json as detect_tiled_text__json
from pathlib import Path as detect_tiled_text__Path
import cv2 as detect_tiled_text__cv2
import numpy as detect_tiled_text__np
from train_yolo import ROOT as detect_tiled_text__ROOT, runtime as detect_tiled_text__runtime, sha as detect_tiled_text__sha
from evaluate_text_pipeline import suppress as detect_tiled_text__suppress

def detect_tiled_text__starts(length, size, step):
    if length <= size:
        return [0]
    values = list(range(0, length - size + 1, step))
    if values[-1] != length - size:
        values.append(length - size)
    return values

def detect_tiled_text__tiled_detect(image_path, out, checkpoint, scales=(768, 1536), imgsz=640, operating_confidence=0.25):
    image = detect_tiled_text__cv2.imread(str(image_path))
    if image is None:
        raise ValueError('Unreadable source image')
    height, width = image.shape[:2]
    model = detect_tiled_text__runtime()(str(checkpoint))
    if model.names != {0: 'id_text'}:
        raise ValueError('Expected ID-text checkpoint')
    bounds = []
    for size in scales:
        for y in detect_tiled_text__starts(height, size, size // 2):
            for x in detect_tiled_text__starts(width, size, size // 2):
                b = (x, y, min(width, x + size), min(height, y + size))
                if b not in bounds:
                    bounds.append(b)
    predictions = []
    for start in range(0, len(bounds), 8):
        batch = bounds[start:start + 8]
        crops = [image[b[1]:b[3], b[0]:b[2]] for b in batch]
        results = model.predict(crops, imgsz=imgsz, device='cpu', conf=0.01, iou=0.7, max_det=300, verbose=False, rect=False)
        for b, result in zip(batch, results):
            boxes = result.boxes.xyxy.numpy().copy()
            boxes[:, [0, 2]] += b[0]
            boxes[:, [1, 3]] += b[1]
            predictions.extend(detect_tiled_text__np.column_stack((boxes, result.boxes.conf.numpy())).tolist())
    predictions = detect_tiled_text__suppress(predictions, threshold=0.7, cap=2000)
    shown = [p for p in predictions if p[4] >= operating_confidence]
    out.mkdir(parents=True, exist_ok=True)
    record = dict(image=str(image_path.resolve()), image_sha256=detect_tiled_text__sha(image_path), annotations_used=False, stage1_checkpoint_sha256='not_used', stage2_checkpoint_sha256=detect_tiled_text__sha(checkpoint), predicted_units=[], id_text_detections=[dict(bbox_xyxy=r[:4], confidence=r[4]) for r in shown], text_detection_strategy='full_frame_overlapping_tiles', protocol=dict(scales=list(scales), overlap=0.5, inference_size=imgsz, tile_count=len(bounds), raw_floor=0.01, operating_confidence=operating_confidence, global_nms=0.7, proposal_cap=2000), container_id=None, gate_clearance='not_evaluated')
    (out / 'detections.json').write_text(detect_tiled_text__json.dumps(record, indent=2))
    (out / 'all_proposals.json').write_text(detect_tiled_text__json.dumps(predictions))
    return record

def detect_tiled_text__cli():
    detect_tiled_text__p = detect_tiled_text__argparse.ArgumentParser()
    detect_tiled_text__p.add_argument('--image', type=detect_tiled_text__Path, required=True)
    detect_tiled_text__p.add_argument('--out', type=detect_tiled_text__Path, required=True)
    detect_tiled_text__p.add_argument('--checkpoint', type=detect_tiled_text__Path, default=detect_tiled_text__ROOT / 'module3/outputs/training/yolov8n_text_crops_20e_v1/weights/best.pt')
    detect_tiled_text__a = detect_tiled_text__p.parse_args()
    detect_tiled_text__r = detect_tiled_text__tiled_detect(detect_tiled_text__a.image, detect_tiled_text__a.out, detect_tiled_text__a.checkpoint)
    print(detect_tiled_text__json.dumps(dict(tiles=detect_tiled_text__r['protocol']['tile_count'], regions=len(detect_tiled_text__r['id_text_detections'])), indent=2))
_compat.publish('module3.detect_tiled_text', globals())
import hashlib as download_plate_model__hashlib
import json as download_plate_model__json
import requests as download_plate_model__requests
from prepare_dataset import ROOT as download_plate_model__ROOT
download_plate_model__MODEL = download_plate_model__ROOT / 'module3/models/plates/yolov8n_plate.onnx'
download_plate_model__SHA256 = '85d236280a1301ad98907947d284951dd2b20c23a6786ff50f7e6a8ec515bd50'
download_plate_model__URL = 'https://huggingface.co/ml-debi/yolov8-license-plate-detection/resolve/main/best.onnx'

def download_plate_model__main():
    download_plate_model__MODEL.parent.mkdir(parents=True, exist_ok=True)
    if not download_plate_model__MODEL.exists() or download_plate_model__hashlib.sha256(_compat.read_bytes(download_plate_model__MODEL)).hexdigest() != download_plate_model__SHA256:
        partial = download_plate_model__MODEL.with_suffix('.onnx.part')
        with download_plate_model__requests.get(download_plate_model__URL, stream=True, timeout=60) as response:
            response.raise_for_status()
            with partial.open('wb') as stream:
                for chunk in response.iter_content(1024 * 1024):
                    stream.write(chunk)
        if download_plate_model__hashlib.sha256(_compat.read_bytes(partial)).hexdigest() != download_plate_model__SHA256:
            raise ValueError('Upstream plate model hash mismatch')
        partial.replace(download_plate_model__MODEL)
    record = dict(url=download_plate_model__URL, sha256=download_plate_model__SHA256, upstream_sha256_verified=True, bytes=download_plate_model__MODEL.stat().st_size, model='Community YOLOv8n plate detector, ONNX', model_card='https://huggingface.co/ml-debi/yolov8-license-plate-detection', author_config='https://huggingface.co/ml-debi/yolov8-license-plate-detection/blob/main/config.yaml', declared_model_card_license='MIT', embedded_onnx_license='AGPL-3.0 https://ultralytics.com/license', project_training_performed=False, local_real_camera_validation=False, training_data_not_independently_audited=True)
    download_plate_model__MODEL.with_suffix('.source.json').write_text(download_plate_model__json.dumps(record, indent=2))
    print(download_plate_model__json.dumps(record, indent=2))

def download_plate_model__cli():
    download_plate_model__main()
_compat.publish('module3.download_plate_model', globals())
import math as neural_view_vote__math
from iso6346 import normalize as neural_view_vote__normalize, validate as neural_view_vote__validate
from evaluate_ocr import distance as neural_view_vote__distance

def neural_view_vote__choose(groups, threshold=0.7, minimum_views=2):
    support = {}
    for group_id, hypotheses in groups:
        for h in hypotheses:
            greedy = neural_view_vote__normalize(h['greedy']['text'])
            for field in ('raw', 'selected'):
                candidate = h.get(field)
                if not candidate or candidate['evidence_score'] < threshold:
                    continue
                code = candidate['text']
                if not neural_view_vote__validate(code)['freight_container_candidate'] or neural_view_vote__distance(code, greedy) > 2:
                    continue
                key = (str(group_id), h['view'])
                bucket = support.setdefault(code, {})
                bucket[key] = max(bucket.get(key, 0.0), candidate['evidence_score'])
    qualified = [(len(v), sum((neural_view_vote__math.log(max(x, 1e-12)) for x in v.values())) / len(v), code) for code, v in support.items() if len(v) >= minimum_views]
    qualified.sort(reverse=True)
    if not qualified:
        return []
    if len(qualified) > 1 and qualified[0][0] == qualified[1][0]:
        return []
    return [qualified[0][2]]
_compat.publish('module3.neural_view_vote', globals())
from datetime import datetime as manifest_verification__datetime, timezone as manifest_verification__timezone
import re as manifest_verification__re
from iso6346 import normalize as manifest_verification__normalize, validate as manifest_verification__validate

def manifest_verification__plate_text(value):
    if not isinstance(value, str):
        raise ValueError('Plate must be text')
    text = manifest_verification__normalize(value)
    if not manifest_verification__re.fullmatch('[A-Z0-9]{4,10}', text, manifest_verification__re.ASCII):
        raise ValueError('Plate requires 4–10 ASCII letters/digits; no character repair')
    return text

def manifest_verification__utc_time(value):
    stamp = manifest_verification__datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError('Explicit timezone required')
    return stamp.astimezone(manifest_verification__timezone.utc)

def manifest_verification__read_manifest(document):
    if type(document.get('schema_version')) is not int or document['schema_version'] != 1:
        raise ValueError('Unsupported manifest schema')
    if document.get('data_status') not in {'synthetic', 'external_unverified'}:
        raise ValueError('Manifest must declare synthetic or external_unverified provenance')
    if not isinstance(document.get('entries'), list):
        raise ValueError('Manifest entries must be a list')
    rows = []
    seen = set()
    for item in document['entries']:
        if not isinstance(item, dict):
            raise ValueError('Manifest entries must be objects')
        booking = item.get('booking_id')
        if not isinstance(booking, str) or not booking or booking in seen:
            raise ValueError('Booking IDs must be nonempty and unique')
        seen.add(booking)
        code = manifest_verification__normalize(item.get('container_id', ''))
        if not manifest_verification__validate(code)['freight_container_candidate']:
            raise ValueError('Manifest container must be a checksum-valid U code')
        gate = item.get('gate_id')
        if not isinstance(gate, str) or not manifest_verification__re.fullmatch('[A-Za-z0-9_-]{1,40}', gate, manifest_verification__re.ASCII):
            raise ValueError('Invalid gate ID')
        if item.get('status') not in {'expected', 'cancelled', 'used'}:
            raise ValueError('Unknown booking status')
        start, end = (manifest_verification__utc_time(item['valid_from_utc']), manifest_verification__utc_time(item['valid_to_utc']))
        if end <= start:
            raise ValueError('Booking end must follow start')
        rows.append(item | dict(container_id=code, truck_plate=manifest_verification__plate_text(item['truck_plate']), start=start, end=end))
    return rows

def manifest_verification__evaluate_manifest(document, container_candidates, plate_candidates, event_utc, gate_id):
    rows = manifest_verification__read_manifest(document)
    stamp = manifest_verification__utc_time(event_utc)
    base = dict(data_status=document['data_status'], event_utc=stamp.isoformat(), gate_id=gate_id, gate_clearance='not_evaluated', owner_registration='not_checked', manifest_authority='not_verified', automatic_release=False)

    def result(reason, matched=False, booking=None):
        return base | dict(manifest_match=matched, booking_id=booking, reason=reason, decision=('synthetic_demo_match' if document['data_status'] == 'synthetic' else 'matched_requires_operator_review') if matched else 'hold_for_review', manifest_authorization='synthetic_match_only' if matched and document['data_status'] == 'synthetic' else 'not_verified')
    codes = sorted({manifest_verification__normalize(x) for x in container_candidates})
    if len(codes) != 1:
        return result('missing_container_read' if not codes else 'ambiguous_container_reads')
    code = codes[0]
    if not manifest_verification__validate(code)['freight_container_candidate']:
        return result('invalid_container_read')
    try:
        plates = sorted({manifest_verification__plate_text(x) for x in plate_candidates})
    except ValueError:
        return result('invalid_plate_read')
    if len(plates) != 1:
        return result('missing_plate_read' if not plates else 'ambiguous_plate_reads')
    matches = [r for r in rows if r['container_id'] == code]
    if not matches:
        return result('container_not_in_manifest')
    matches = [r for r in matches if r['gate_id'] == gate_id]
    if not matches:
        return result('gate_mismatch')
    expected = [r for r in matches if r['status'] == 'expected']
    if not expected:
        return result('booking_used_or_cancelled')
    current = [r for r in expected if r['start'] <= stamp <= r['end']]
    if not current:
        return result('outside_booking_window')
    if len(current) != 1:
        return result('ambiguous_active_bookings')
    booking = current[0]
    if booking['truck_plate'] != plates[0]:
        return result('truck_plate_mismatch')
    return result('exact_container_plate_gate_time_match', True, booking['booking_id'])
_compat.publish('module3.manifest_verification', globals())
import hashlib as manifest_store__hashlib
import json as manifest_store__json
from pathlib import Path as manifest_store__Path
import sqlite3 as manifest_store__sqlite3
from contextlib import contextmanager as manifest_store__contextmanager, closing as manifest_store__closing
from iso6346 import normalize as manifest_store__normalize
from manifest_verification import read_manifest as manifest_store__read_manifest, evaluate_manifest as manifest_store__evaluate_manifest

@manifest_store__contextmanager
def manifest_store__readonly(database):
    database = manifest_store__Path(database)
    if not database.is_file():
        raise FileNotFoundError(database)
    connection = manifest_store__sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True)
    connection.row_factory = manifest_store__sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()

def manifest_store__import_manifest(document, database):
    rows = manifest_store__read_manifest(document)
    digest = manifest_store__hashlib.sha256(manifest_store__json.dumps(document, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    database = manifest_store__Path(database)
    if database.exists():
        with manifest_store__readonly(database) as con:
            existing = dict(con.execute('SELECT key,value FROM manifest_metadata').fetchall())
        if existing.get('source_sha256') != digest:
            raise FileExistsError('Existing manifest differs; choose a new database path')
        return dict(status='existing_identical_manifest', database=str(database.resolve()), source_sha256=digest)
    database.parent.mkdir(parents=True, exist_ok=True)
    with manifest_store__closing(manifest_store__sqlite3.connect(database)) as con, con:
        con.executescript("\n            CREATE TABLE manifest_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);\n            CREATE TABLE bookings(\n              booking_id TEXT PRIMARY KEY,container_id TEXT NOT NULL,truck_plate TEXT NOT NULL,\n              gate_id TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('expected','cancelled','used')),\n              valid_from_utc TEXT NOT NULL,valid_to_utc TEXT NOT NULL);\n            CREATE INDEX booking_lookup ON bookings(container_id,gate_id,status);\n        ")
        con.executemany('INSERT INTO manifest_metadata VALUES (?,?)', [('schema_version', '1'), ('data_status', document['data_status']), ('source_sha256', digest), ('authority', 'not_verified')])
        con.executemany('INSERT INTO bookings VALUES (?,?,?,?,?,?,?)', [(r['booking_id'], r['container_id'], r['truck_plate'], r['gate_id'], r['status'], r['start'].isoformat(), r['end'].isoformat()) for r in rows])
    return dict(status='imported', database=str(database.resolve()), source_sha256=digest, records=len(rows))

def manifest_store__evaluate_sqlite(database, container_candidates, plate_candidates, event_utc, gate_id):
    codes = sorted({manifest_store__normalize(x) for x in container_candidates})
    with manifest_store__readonly(database) as con:
        meta = dict(con.execute('SELECT key,value FROM manifest_metadata').fetchall())
        if meta.get('schema_version') != '1' or meta.get('authority') != 'not_verified':
            raise ValueError('Unsupported/unrecognized manifest provenance')
        rows = [dict(r) for r in con.execute('SELECT * FROM bookings WHERE container_id=?', (codes[0],))] if len(codes) == 1 else []
    document = dict(schema_version=1, data_status=meta['data_status'], entries=rows)
    result = manifest_store__evaluate_manifest(document, container_candidates, plate_candidates, event_utc, gate_id)
    return result | dict(manifest_database=str(manifest_store__Path(database).resolve()), manifest_source_sha256=meta['source_sha256'])

def manifest_store__cli():
    import argparse as manifest_store__argparse
    manifest_store__p = manifest_store__argparse.ArgumentParser()
    manifest_store__p.add_argument('--manifest', type=manifest_store__Path, required=True)
    manifest_store__p.add_argument('--database', type=manifest_store__Path, required=True)
    manifest_store__a = manifest_store__p.parse_args()
    print(manifest_store__json.dumps(manifest_store__import_manifest(manifest_store__json.loads(_compat.read_text(manifest_store__a.manifest)), manifest_store__a.database), indent=2))
_compat.publish('module3.manifest_store', globals())
import hashlib as trudi_demo_manifest__hashlib
import json as trudi_demo_manifest__json
from prepare_dataset import ROOT as trudi_demo_manifest__ROOT
from iso6346 import validate as trudi_demo_manifest__validate
from manifest_store import import_manifest as trudi_demo_manifest__import_manifest, evaluate_sqlite as trudi_demo_manifest__evaluate_sqlite
trudi_demo_manifest__FOLDER = trudi_demo_manifest__ROOT / 'datasets/mod3/trudi_demo_manifest_v1'

def trudi_demo_manifest__build():
    if (trudi_demo_manifest__FOLDER / 'manifest.sqlite').exists():
        return trudi_demo_manifest__FOLDER / 'manifest.sqlite'
    codes = set()
    for cohort in ['consensus_holdout_40_v1', 'final_remaining_test_v1']:
        report = trudi_demo_manifest__json.loads(_compat.read_text(trudi_demo_manifest__ROOT / 'module3/outputs' / cohort / 'summary.json'))
        for item in report['items']:
            codes.update(item['consensus']['exact'])
            codes.update(item['consensus']['missed'])
    codes = sorted((c for c in codes if trudi_demo_manifest__validate(c)['freight_container_candidate']))
    entries = []
    for index, code in enumerate(codes):
        permitted = int(trudi_demo_manifest__hashlib.sha256(code.encode()).hexdigest(), 16) % 5 != 0
        entries.append(dict(booking_id=f'TRUDI-DEMO-{index:04d}', container_id=code, truck_plate=f'PT{index:06d}', gate_id='DEMO_TRUDI', status='expected' if permitted else 'cancelled', valid_from_utc='2026-01-01T00:00:00Z', valid_to_utc='2099-01-01T00:00:00Z'))
    document = dict(schema_version=1, data_status='synthetic', entries=entries, purpose='Demonstration bookings linked to TRUDI reference container IDs; fictional plates and permissions', container_id_source='Existing reference annotations, read only after OCR predictions were frozen; not used for model inference', pairing_source='Procedural fictional assignment; not observed in TRUDI', physical_pairing_verified=False, real_port_authority_verified=False, selection='Fixed SHA256 modulo 5: four buckets expected, one cancelled; independent of OCR success')
    trudi_demo_manifest__FOLDER.mkdir(parents=True, exist_ok=True)
    (trudi_demo_manifest__FOLDER / 'manifest.json').write_text(trudi_demo_manifest__json.dumps(document, indent=2))
    trudi_demo_manifest__import_manifest(document, trudi_demo_manifest__FOLDER / 'manifest.sqlite')
    return trudi_demo_manifest__FOLDER / 'manifest.sqlite'

def trudi_demo_manifest__assess(codes):
    database = trudi_demo_manifest__build()
    document = trudi_demo_manifest__json.loads(_compat.read_text(trudi_demo_manifest__FOLDER / 'manifest.json'))
    by_code = {r['container_id']: r for r in document['entries']}
    result = []
    for code in codes:
        booking = by_code.get(code)
        result.append(dict(container_id=code, expected_demo_plate=booking['truck_plate'] if booking else None, status='eligible_manual_check' if booking and booking['status'] == 'expected' else 'not_allowed', reason='Demo booking active; observed truck plate still required' if booking and booking['status'] == 'expected' else 'Demo booking cancelled' if booking else 'Container not in demo manifest', physical_pairing_verified=False, authorization_scope='synthetic_demo_only'))
    return (result, database)

def trudi_demo_manifest__check_pair(container, plate):
    return trudi_demo_manifest__evaluate_sqlite(trudi_demo_manifest__build(), [container], [plate], '2026-11-30T12:00:00Z', 'DEMO_TRUDI')

def trudi_demo_manifest__cli():
    import argparse as trudi_demo_manifest__argparse
    trudi_demo_manifest__p = trudi_demo_manifest__argparse.ArgumentParser()
    trudi_demo_manifest__p.add_argument('--container', required=True)
    trudi_demo_manifest__p.add_argument('--plate', required=True)
    trudi_demo_manifest__a = trudi_demo_manifest__p.parse_args()
    print(trudi_demo_manifest__json.dumps(trudi_demo_manifest__check_pair(trudi_demo_manifest__a.container, trudi_demo_manifest__a.plate)))
_compat.publish('module3.trudi_demo_manifest', globals())
import json as export_trudi_inspection__json
from pathlib import Path as export_trudi_inspection__Path
from prepare_dataset import ROOT as export_trudi_inspection__ROOT, OUT as export_trudi_inspection__DATA
from train_yolo import sha as export_trudi_inspection__sha
from PIL import Image as export_trudi_inspection__Image
from neural_view_vote import choose as export_trudi_inspection__choose
from trudi_demo_manifest import assess as export_trudi_inspection__assess

def export_trudi_inspection__crop_reads(image, original, codes, folder):
    base = export_trudi_inspection__json.loads(_compat.read_text(original / 'baseline/targeted_ocr.json'))
    old = export_trudi_inspection__json.loads(_compat.read_text(original / 'consensus_ocr.json'))
    fallback = {r['region']: r['result'] for r in old['fallback_results']}
    crops = []
    seen = set()
    with export_trudi_inspection__Image.open(image) as frame:
        for index, region in enumerate(base['regions']):
            read = region['recognition']['baseline']
            previous = fallback.get(index)
            groups = [('baseline', region['recognition']['hypotheses'])]
            if previous:
                groups.extend(((tuple(t['bounds']), t['hypotheses']) for t in previous['trials']))
            matched = set(previous['accepted'] if previous else [])
            if read and read['evidence_score'] >= 0.8:
                matched.add(read['text'])
            elif not matched:
                matched.update(export_trudi_inspection__choose(groups, threshold=0.8, minimum_views=1))
            for code in sorted(matched & set(codes)):
                if code in seen:
                    continue
                seen.add(code)
                boxes = [region['crop_bounds']]
                if previous:
                    boxes.extend((t['bounds'] for t in previous['trials']))
                bounds = [max(0, min((b[0] for b in boxes))), max(0, min((b[1] for b in boxes))), min(frame.width, max((b[2] for b in boxes))), min(frame.height, max((b[3] for b in boxes)))]
                folder.mkdir(parents=True, exist_ok=True)
                path = folder / f'{len(crops):03d}_{code}.png'
                frame.crop(tuple(map(int, bounds))).save(path)
                crops.append(dict(code=code, image=str(path.resolve()), bbox_xyxy=bounds, source_region=index, image_sha256=export_trudi_inspection__sha(path), annotations_used=False))
    return crops

def export_trudi_inspection__export(out, limit=121, progress=None):
    if not 1 <= limit <= 121:
        raise ValueError('Limit must be 1–121')
    out = export_trudi_inspection__Path(out)
    out.mkdir(parents=True, exist_ok=True)
    predictions = export_trudi_inspection__ROOT / 'module3/outputs/view_vote_retest_v3'
    selected = []
    reference_counts = {}
    for cohort in ['consensus_holdout_40_v1', 'final_remaining_test_v1']:
        folder = export_trudi_inspection__ROOT / 'module3/outputs' / cohort
        for item in export_trudi_inspection__json.loads(_compat.read_text(folder / 'summary.json'))['items']:
            reference_counts[item['image']] = len(set(item['consensus']['exact']) | set(item['consensus']['missed']))
        for item in export_trudi_inspection__json.loads(_compat.read_text(folder / 'frozen_policy.json'))['selected']:
            selected.append((item, folder / export_trudi_inspection__Path(item['image']).stem))
    rows = []
    for item, original in selected[:limit]:
        image = export_trudi_inspection__DATA / 'images/test' / item['image']
        stem = image.stem
        prediction = predictions / stem / 'predictions.json'
        record = export_trudi_inspection__json.loads(_compat.read_text(prediction))
        if export_trudi_inspection__sha(image) != item['sha256'] or export_trudi_inspection__sha(original / 'consensus_ocr.json') != record['source_result_sha256']:
            raise ValueError('TRUDI image or saved prediction receipt changed')
        crops = export_trudi_inspection__crop_reads(image, original, record['codes'], out / 'crops' / stem)
        assessments, manifest = export_trudi_inspection__assess(record['codes'])
        state = 'manual_review' if not assessments else 'not_allowed' if any((a['status'] == 'not_allowed' for a in assessments)) else 'eligible_manual_check'
        background = not record['codes'] and reference_counts[stem] == 0
        if background:
            state = 'no_identifier'
        rows.append(dict(sample_id='TRUDI-' + stem, image=str(image.resolve()), image_sha256=export_trudi_inspection__sha(image), ocr_crops=crops, container_ids=record['codes'], plates=[], plate_regions=0, status=state, container_assessments=assessments, dataset_reference_count=reference_counts[stem], recognition_status='OCR candidate recovered' if record['codes'] else 'No target ID annotated in dataset' if background else 'No complete code recovered — manual transcription required', plate_status='Not provided in TRUDI review', demo_manifest_database=str(manifest), reason='; '.join(sorted({a['reason'] for a in assessments})) if assessments else 'Dataset background / no target ID annotated; no port-entry decision' if background else 'No complete code recovered — manually inspect or transcribe the number', prediction_path=str(prediction.resolve()), prediction_sha256=export_trudi_inspection__sha(prediction), processing_seconds=None))
        summary = dict(status='complete' if len(rows) == min(limit, len(selected)) else 'running', data_status='real_TRUDI_images', recognition_mode='Preserved voting-profile OCR re-test predictions; not fresh inference', scope='Original supplied TRUDI container images; not linked to AIS gate passages', selected_images=min(limit, len(selected)), images_processed=len(rows), successful_images=len(rows), container_ids_read=sum((len(r['container_ids']) for r in rows)), plates_read=0, plate_regions_detected=0, plate_recognition_available=False, unique_container_ids=sorted({c for r in rows for c in r['container_ids']}), unique_plates=[], authorization_scope='synthetic_demo_only', demo_manifest_json=str(manifest.with_suffix('.json')), no_target_annotated=sum((r['status'] == 'no_identifier' for r in rows)), eligible_manual_check=sum((r['status'] == 'eligible_manual_check' for r in rows)), not_allowed=sum((r['status'] == 'not_allowed' for r in rows)), manual_review=sum((r['status'] == 'manual_review' for r in rows)), automatic_clearance=False, real_accuracy_validated=False, rows=rows)
        if progress:
            progress(summary)
    (out / 'inspection.json').write_text(export_trudi_inspection__json.dumps(summary, indent=2), encoding='utf-8')
    return summary
_compat.publish('module3.export_trudi_inspection', globals())
import cv2 as predicted_text_geometry__cv2
import numpy as predicted_text_geometry__np
from rapid_ocr_engine import RapidLocalOCR as predicted_text_geometry__RapidLocalOCR
from text_rectification import rectify_quad as predicted_text_geometry__rectify_quad
from neural_text_reader import recognition_views as predicted_text_geometry__recognition_views

class predicted_text_geometry__PredictedTextGeometry:

    def __init__(self):
        self.engine = predicted_text_geometry__RapidLocalOCR(rec_variant='mobile').engine
        self.engine.cfg.Det.limit_side_len = 1536

    def views(self, crop):
        result = self.engine(crop, use_det=True, use_cls=False, use_rec=False)
        if result.boxes is None:
            return ([], [])
        boxes = predicted_text_geometry__np.asarray(result.boxes, dtype=predicted_text_geometry__np.float32)
        order = sorted(range(len(boxes)), key=lambda i: predicted_text_geometry__cv2.contourArea(boxes[i]), reverse=True)
        candidates = []
        for i in order:
            w, h = predicted_text_geometry__cv2.minAreaRect(boxes[i])[1]
            if min(w, h) >= 3 and max(w, h) >= 2 * min(w, h):
                candidates.append((f'word_{i}', boxes[i]))
            if len(candidates) == 4:
                break
        if 2 <= len(boxes) <= 12:
            centers = boxes.mean(1)
            centered = centers - centers.mean(0)
            _, s, _ = predicted_text_geometry__np.linalg.svd(centered, full_matrices=False)
            if len(s) > 1 and s[0] > 3 * max(s[1], 1.0):
                candidates.append(('collinear_group', predicted_text_geometry__cv2.boxPoints(predicted_text_geometry__cv2.minAreaRect(boxes.reshape(-1, 2)))))
        views = []
        metadata = []
        for label, quad in candidates:
            warped = predicted_text_geometry__rectify_quad(crop, quad, target_short_side=48, padding=0.1)
            metadata.append(dict(label=label, predicted_polygon=quad.tolist()))
            views.extend(((f'db_{label}_{name}', image) for name, image in predicted_text_geometry__recognition_views(warped)))
        return (views, metadata)
_compat.publish('module3.predicted_text_geometry', globals())
import string as geometry_consensus_reader__string
from adapted_v6_reader import AdaptedV6Reader as geometry_consensus_reader__AdaptedV6Reader
from predicted_text_geometry import PredictedTextGeometry as geometry_consensus_reader__PredictedTextGeometry
from neural_text_reader import crop_bounds as geometry_consensus_reader__crop_bounds, recognition_views as geometry_consensus_reader__recognition_views
from ctc_iso_decoder import decode_iso_candidates as geometry_consensus_reader__decode_iso_candidates
from checksum_candidate_experiment import select as geometry_consensus_reader__select

class geometry_consensus_reader__GeometryConsensusReader:

    def __init__(self):
        self.reader = geometry_consensus_reader__AdaptedV6Reader()
        self.geometry = geometry_consensus_reader__PredictedTextGeometry()

    def read(self, image, box):
        height, width = image.shape[:2]
        trials = []
        for padding in (0.0, 0.2):
            bounds = geometry_consensus_reader__crop_bounds(box, width, height, padding)
            if any((tuple(t['bounds']) == bounds for t in trials)):
                continue
            x1, y1, x2, y2 = bounds
            crop = image[y1:y2, x1:x2]
            views = geometry_consensus_reader__recognition_views(crop)
            extra, polygons = self.geometry.views(crop)
            hypotheses = []
            for name, view in views + extra:
                probabilities, greedy = self.reader.probabilities(view)
                hypotheses.append(dict(view=name, greedy=greedy, **geometry_consensus_reader__select(geometry_consensus_reader__decode_iso_candidates(probabilities, beam_size=64))))
            reads = {}
            for hypothesis in hypotheses:
                read = hypothesis['selected']
                if read and read['evidence_score'] >= 0.8:
                    reads.setdefault(read['text'], []).append(read)
            trials.append(dict(padding=padding, bounds=bounds, reads=reads, hypotheses=hypotheses, predicted_polygons=polygons))
        common = set.intersection(*(set(t['reads']) for t in trials)) if len(trials) == 2 else set()
        accepted = sorted(common) if len(common) == 1 else []
        return dict(accepted=accepted, trials=trials, annotations_used=False, confidence_calibrated=False, automatic_clearance=False)

def geometry_consensus_reader__plausible(hypotheses):
    return any((sum((c in geometry_consensus_reader__string.ascii_letters + geometry_consensus_reader__string.digits for c in h['greedy']['text'])) >= 7 for h in hypotheses))
_compat.publish('module3.geometry_consensus_reader', globals())
import hashlib as plate_ocr__hashlib
import json as plate_ocr__json
from pathlib import Path as plate_ocr__Path
import cv2 as plate_ocr__cv2
import numpy as plate_ocr__np
from rapid_ocr_engine import RapidLocalOCR as plate_ocr__RapidLocalOCR
from manifest_verification import plate_text as plate_ocr__plate_text

def plate_ocr__read_plate_crop(path, out, minimum_confidence=0.8):
    image = plate_ocr__cv2.imread(str(path))
    if image is None:
        raise ValueError('Unreadable plate crop')
    reads = {}
    models = {}
    for variant in ['mobile', 'server']:
        engine = plate_ocr__RapidLocalOCR(rec_variant=variant)
        models[variant] = engine.provenance
        hypotheses = []
        for k in range(4):
            view = plate_ocr__np.ascontiguousarray(plate_ocr__np.rot90(image, k))
            output = engine.engine(view, use_det=False, use_cls=False, use_rec=True)
            for text, score in zip(output.txts or [], output.scores or []):
                try:
                    normalized = plate_ocr__plate_text(text)
                except ValueError:
                    normalized = None
                hypotheses.append(dict(raw_text=str(text), normalized=normalized, confidence=float(score), rotation_ccw=k * 90))
        valid = [h for h in hypotheses if h['normalized']]
        reads[variant] = dict(primary=max(valid, key=lambda h: h['confidence']) if valid else None, hypotheses=hypotheses)
    first, second = (reads['mobile']['primary'], reads['server']['primary'])
    agreed = bool(first and second and (first['normalized'] == second['normalized']) and (min(first['confidence'], second['confidence']) >= minimum_confidence))
    result = dict(source_image=str(path.resolve()), source_sha256=plate_ocr__hashlib.sha256(_compat.read_bytes(path)).hexdigest(), plate_candidates=[first['normalized']] if agreed else [], unconfirmed_suggestions=sorted({x['normalized'] for x in [first, second] if x} - ({first['normalized']} if agreed else set())), recognition=reads, models=models, minimum_confidence=minimum_confidence, confidence_calibrated=False, plate_localization='not_performed; supplied_crop', annotations_used=False, gate_clearance='not_evaluated', real_plate_accuracy_validated=False)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'plate_ocr.json').write_text(plate_ocr__json.dumps(result, indent=2))
    return result

def plate_ocr__cli():
    import argparse as plate_ocr__argparse
    plate_ocr__p = plate_ocr__argparse.ArgumentParser()
    plate_ocr__p.add_argument('--image', type=plate_ocr__Path, required=True)
    plate_ocr__p.add_argument('--out', type=plate_ocr__Path, required=True)
    plate_ocr__a = plate_ocr__p.parse_args()
    plate_ocr__r = plate_ocr__read_plate_crop(plate_ocr__a.image, plate_ocr__a.out)
    print(plate_ocr__json.dumps({k: plate_ocr__r[k] for k in ['plate_candidates', 'unconfirmed_suggestions', 'plate_localization']}, indent=2))
_compat.publish('module3.plate_ocr', globals())
import hashlib as plate_detector__hashlib
import json as plate_detector__json
from pathlib import Path as plate_detector__Path
import cv2 as plate_detector__cv2
import numpy as plate_detector__np
from download_plate_model import MODEL as plate_detector__MODEL, SHA256 as plate_detector__SHA256
from crop_geometry import crop_bounds as plate_detector__crop_bounds
from plate_ocr import read_plate_crop as plate_detector__read_plate_crop

def plate_detector__letterbox(image, size=640):
    height, width = image.shape[:2]
    gain = min(size / width, size / height)
    resized = plate_detector__cv2.resize(image, (round(width * gain), round(height * gain)))
    dx, dy = (size - resized.shape[1], size - resized.shape[0])
    left, top = (dx // 2, dy // 2)
    boxed = plate_detector__cv2.copyMakeBorder(resized, top, dy - top, left, dx - left, plate_detector__cv2.BORDER_CONSTANT, value=(114, 114, 114))
    tensor = plate_detector__np.ascontiguousarray(boxed[:, :, ::-1].transpose(2, 0, 1)[None], dtype=plate_detector__np.float32) / 255.0
    return (tensor, gain, (left, top))

def plate_detector__decode(output, shape, gain, padding, threshold=0.4):
    rows = plate_detector__np.asarray(output)[0].T
    if rows.shape[1] != 5:
        raise ValueError('Expected single-class YOLOv8 xywh + class-score output')
    rows = rows[plate_detector__np.isfinite(rows).all(axis=1) & (rows[:, 4] >= threshold)]
    if not len(rows):
        return []
    xy = rows[:, :2]
    half = rows[:, 2:4] / 2
    boxes = plate_detector__np.column_stack((xy - half, xy + half))
    boxes[:, [0, 2]] = (boxes[:, [0, 2]] - padding[0]) / gain
    boxes[:, [1, 3]] = (boxes[:, [1, 3]] - padding[1]) / gain
    boxes[:, [0, 2]] = plate_detector__np.clip(boxes[:, [0, 2]], 0, shape[1])
    boxes[:, [1, 3]] = plate_detector__np.clip(boxes[:, [1, 3]], 0, shape[0])
    keep = (boxes[:, 2] - boxes[:, 0] >= 2) & (boxes[:, 3] - boxes[:, 1] >= 2)
    boxes, scores = (boxes[keep], rows[keep, 4])
    if not len(boxes):
        return []
    xywh = plate_detector__np.column_stack((boxes[:, :2], boxes[:, 2:] - boxes[:, :2]))
    indices = plate_detector__np.asarray(plate_detector__cv2.dnn.NMSBoxes(xywh.tolist(), scores.tolist(), threshold, 0.45)).reshape(-1)
    return [dict(bbox_xyxy=boxes[int(i)].tolist(), confidence=float(scores[int(i)])) for i in indices[:8]]

def plate_detector__recognize_scene(image_path, out):
    import onnxruntime as ort
    if not plate_detector__MODEL.exists() or plate_detector__hashlib.sha256(_compat.read_bytes(plate_detector__MODEL)).hexdigest() != plate_detector__SHA256:
        raise ValueError('Missing/invalid plate model; run download_plate_model.py explicitly')
    image = plate_detector__cv2.imread(str(image_path))
    if image is None:
        raise ValueError('Unreadable scene')
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(plate_detector__MODEL), sess_options=options, providers=['CPUExecutionProvider'])
    tensor, gain, padding = plate_detector__letterbox(image)
    output = session.run(None, {session.get_inputs()[0].name: tensor})[0]
    detections = plate_detector__decode(output, image.shape, gain, padding)
    out.mkdir(parents=True, exist_ok=True)
    regions = []
    drawing = image.copy()
    for i, detection in enumerate(detections):
        b = plate_detector__crop_bounds(detection['bbox_xyxy'], image.shape[1], image.shape[0], 0.08)
        path = out / f'plate_{i}.png'
        plate_detector__cv2.imwrite(str(path), image[b[1]:b[3], b[0]:b[2]])
        recognized = plate_detector__read_plate_crop(path, out / f'ocr_{i}')
        regions.append(detection | dict(crop_bounds=b, ocr=recognized))
        plate_detector__cv2.rectangle(drawing, (b[0], b[1]), (b[2], b[3]), (0, 180, 0), 2)
    plate_detector__cv2.imwrite(str(out / 'plate_localization.jpg'), drawing)
    result = dict(source_image=str(image_path.resolve()), source_sha256=plate_detector__hashlib.sha256(_compat.read_bytes(image_path)).hexdigest(), model_source=plate_detector__json.loads(_compat.read_text(plate_detector__MODEL.with_suffix('.source.json'))), onnx_metadata=session.get_modelmeta().custom_metadata_map, detector_confidence_threshold=0.4, detector_confidence_calibrated=False, regions=regions, plate_candidates=sorted({code for r in regions for code in r['ocr']['plate_candidates']}), unconfirmed_suggestions=sorted({code for r in regions for code in r['ocr']['unconfirmed_suggestions']}), plate_localization='community_pretrained_YOLOv8n; local_ONNX_CPU', real_camera_accuracy_validated=False, annotations_used=False, gate_clearance='not_evaluated')
    (out / 'plate_scene.json').write_text(plate_detector__json.dumps(result, indent=2))
    return result

def plate_detector__cli():
    import argparse as plate_detector__argparse
    plate_detector__p = plate_detector__argparse.ArgumentParser()
    plate_detector__p.add_argument('--image', type=plate_detector__Path, required=True)
    plate_detector__p.add_argument('--out', type=plate_detector__Path, required=True)
    plate_detector__a = plate_detector__p.parse_args()
    plate_detector__r = plate_detector__recognize_scene(plate_detector__a.image, plate_detector__a.out)
    print(plate_detector__json.dumps(dict(detections=len(plate_detector__r['regions']), plate_candidates=plate_detector__r['plate_candidates']), indent=2))
_compat.publish('module3.plate_detector', globals())
import argparse as run_targeted_gate_ocr__argparse
import json as run_targeted_gate_ocr__json
from pathlib import Path as run_targeted_gate_ocr__Path
import cv2 as run_targeted_gate_ocr__cv2
from prepare_dataset import ROOT as run_targeted_gate_ocr__ROOT
from train_yolo import sha as run_targeted_gate_ocr__sha
from detect_tiled_text import tiled_detect as run_targeted_gate_ocr__tiled_detect
from neural_text_reader import crop_bounds as run_targeted_gate_ocr__crop_bounds
from adapted_v6_reader import AdaptedV6Reader as run_targeted_gate_ocr__AdaptedV6Reader
from bounded_neural_reader import BoundedReader as run_targeted_gate_ocr__BoundedReader
from iso6346 import validate as run_targeted_gate_ocr__validate

class run_targeted_gate_ocr__TargetedReader(run_targeted_gate_ocr__BoundedReader):

    def __init__(self):
        self.reader = run_targeted_gate_ocr__AdaptedV6Reader()

def run_targeted_gate_ocr__merge_proposals(records, width, height):
    merged = {}
    for name, record in records.items():
        for proposal in record['id_text_detections']:
            bounds = run_targeted_gate_ocr__crop_bounds(proposal['bbox_xyxy'], width, height)
            if bounds not in merged:
                merged[bounds] = dict(proposal=proposal, detector_sources=[name])
            elif name not in merged[bounds]['detector_sources']:
                merged[bounds]['detector_sources'].append(name)
    return [(bounds, item) for bounds, item in merged.items()]

def run_targeted_gate_ocr__run(image_path, out, minimum_evidence=0.8, detector_policy='ensemble'):
    if not 0.5 <= minimum_evidence <= 1.0:
        raise ValueError('Review evidence threshold must be between 0.5 and 1')
    training = run_targeted_gate_ocr__ROOT / 'module3/outputs/training/yolov8n_inference_tiles_v2'
    report = run_targeted_gate_ocr__json.loads(_compat.read_text(training / 'summary.json'))
    checkpoint = training / 'weights/best.pt'
    if report['status'] != 'complete' or run_targeted_gate_ocr__sha(checkpoint) != report['best_checkpoint_sha256']:
        raise ValueError('Incomplete or changed detector training')
    if detector_policy not in {'baseline', 'finetuned', 'ensemble'}:
        raise ValueError('Unknown detector policy')
    baseline = run_targeted_gate_ocr__ROOT / 'module3/outputs/training/yolov8n_text_crops_20e_v1/weights/best.pt'
    if run_targeted_gate_ocr__sha(baseline) != report['warm_start_sha256']:
        raise ValueError('Changed baseline detector')
    selected = {'baseline': baseline, 'finetuned': checkpoint} if detector_policy == 'ensemble' else {detector_policy: baseline if detector_policy == 'baseline' else checkpoint}
    records = {name: run_targeted_gate_ocr__tiled_detect(image_path, out / 'detector' / name, path, operating_confidence=0.1) for name, path in selected.items()}
    image = run_targeted_gate_ocr__cv2.imread(str(image_path))
    h, w = image.shape[:2]
    reader = run_targeted_gate_ocr__TargetedReader()
    regions = []
    suggestions = {}
    proposals = run_targeted_gate_ocr__merge_proposals(records, w, h)
    for index, (bounds, item) in enumerate(proposals):
        proposal = item['proposal']
        x1, y1, x2, y2 = bounds
        recognized = reader.read(image[y1:y2, x1:x2])
        read = recognized['baseline']
        regions.append(dict(proposal=proposal, crop_bounds=bounds, detector_sources=item['detector_sources'], recognition=recognized))
        if read:
            suggestions.setdefault(read['text'], []).append(dict(evidence_score=read['evidence_score'], bbox=proposal['bbox_xyxy']))
        if (index + 1) % 20 == 0:
            print(f'Targeted OCR {index + 1}/{len(proposals)}', flush=True)
    eligible = {code: reads for code, reads in suggestions.items() if max((r['evidence_score'] for r in reads)) >= minimum_evidence}
    source_files = ['run_targeted_gate_ocr.py', 'adapted_v6_reader.py', 'bounded_neural_reader.py', 'ctc_iso_decoder.py', 'checksum_candidate_experiment.py', 'neural_text_reader.py', 'text_rectification.py', 'detect_tiled_text.py', 'train_v6_domain.py']
    result = dict(schema_version=2, status='complete', experimental=True, image=str(image_path.resolve()), image_sha256=run_targeted_gate_ocr__sha(image_path), detector_model_hashes={name: run_targeted_gate_ocr__sha(path) for name, path in selected.items()}, detector_policy=detector_policy, policy_hashes={name: run_targeted_gate_ocr__sha(run_targeted_gate_ocr__ROOT / 'module3' / name) for name in source_files}, recognizer_sha256=run_targeted_gate_ocr__sha(run_targeted_gate_ocr__ROOT / 'module3/outputs/v6_domain_v1/recognizer.pth'), unconfirmed_suggestions=sorted(eligible), weak_suggestions=sorted(set(suggestions) - set(eligible)), support=suggestions, regions=regions, minimum_review_evidence=minimum_evidence, iso6346_results={code: run_targeted_gate_ocr__validate(code) for code in eligible}, annotations_used=False, checksum_used_for_selection=True, confidence_calibrated=False, container_id=None, gate_clearance='not_evaluated', decision='manual_review_required', container_truck_physical_association='not_verified', real_gate_accuracy_validated=False)
    (out / 'targeted_ocr.json').write_text(run_targeted_gate_ocr__json.dumps(result, indent=2))
    return result

def run_targeted_gate_ocr__cli():
    run_targeted_gate_ocr__p = run_targeted_gate_ocr__argparse.ArgumentParser()
    run_targeted_gate_ocr__p.add_argument('--image', type=run_targeted_gate_ocr__Path, required=True)
    run_targeted_gate_ocr__p.add_argument('--out', type=run_targeted_gate_ocr__Path, default=run_targeted_gate_ocr__ROOT / 'module3/outputs/targeted_gate_ocr')
    run_targeted_gate_ocr__p.add_argument('--minimum-evidence', type=float, default=0.8, help='Uncalibrated evidence threshold, not an accuracy percentage')
    run_targeted_gate_ocr__p.add_argument('--detector-policy', choices=['baseline', 'finetuned', 'ensemble'], default='ensemble')
    run_targeted_gate_ocr__a = run_targeted_gate_ocr__p.parse_args()
    run_targeted_gate_ocr__r = run_targeted_gate_ocr__run(run_targeted_gate_ocr__a.image, run_targeted_gate_ocr__a.out, run_targeted_gate_ocr__a.minimum_evidence, run_targeted_gate_ocr__a.detector_policy)
    print(run_targeted_gate_ocr__json.dumps({k: v for k, v in run_targeted_gate_ocr__r.items() if k not in {'regions', 'support'}}, indent=2))
_compat.publish('module3.run_targeted_gate_ocr', globals())
import json as run_consensus_gate_ocr__json
import cv2 as run_consensus_gate_ocr__cv2
from prepare_dataset import ROOT as run_consensus_gate_ocr__ROOT
from train_yolo import sha as run_consensus_gate_ocr__sha
from run_targeted_gate_ocr import run as run_consensus_gate_ocr__baseline_run
from geometry_consensus_reader import GeometryConsensusReader as run_consensus_gate_ocr__GeometryConsensusReader, plausible as run_consensus_gate_ocr__plausible

def run_consensus_gate_ocr__run(image_path, out):
    out.mkdir(parents=True, exist_ok=True)
    baseline_path = out / 'baseline/targeted_ocr.json'
    if baseline_path.exists():
        baseline = run_consensus_gate_ocr__json.loads(_compat.read_text(baseline_path))
        if baseline['image_sha256'] != run_consensus_gate_ocr__sha(image_path):
            raise ValueError('Changed baseline image')
    else:
        baseline = run_consensus_gate_ocr__baseline_run(image_path, out / 'baseline', minimum_evidence=0.8, detector_policy='ensemble')
    image = run_consensus_gate_ocr__cv2.imread(str(image_path))
    reader = run_consensus_gate_ocr__GeometryConsensusReader()
    codes = set(baseline['unconfirmed_suggestions'])
    fallbacks = []
    for index, region in enumerate(baseline['regions']):
        recognition = region['recognition']
        read = recognition['baseline']
        if read and read['evidence_score'] >= 0.8 or not run_consensus_gate_ocr__plausible(recognition['hypotheses']):
            continue
        cache = out / f'fallback_{index}.json'
        if cache.exists():
            result = run_consensus_gate_ocr__json.loads(_compat.read_text(cache))
        else:
            result = reader.read(image, region['proposal']['bbox_xyxy'])
            cache.write_text(run_consensus_gate_ocr__json.dumps(result, indent=2))
        codes.update(result['accepted'])
        fallbacks.append(dict(region=index, result=result))
    result = dict(status='complete', image_sha256=run_consensus_gate_ocr__sha(image_path), baseline_suggestions=baseline['unconfirmed_suggestions'], unconfirmed_suggestions=sorted(codes), fallback_results=fallbacks, minimum_review_evidence=0.8, annotations_used=False, container_id=None, decision='manual_review_required', confidence_calibrated=False, real_gate_accuracy_validated=False, automatic_clearance=False, policy_hashes={n: run_consensus_gate_ocr__sha(run_consensus_gate_ocr__ROOT / 'module3' / n) for n in ['run_consensus_gate_ocr.py', 'geometry_consensus_reader.py', 'predicted_text_geometry.py']})
    (out / 'consensus_ocr.json').write_text(run_consensus_gate_ocr__json.dumps(result, indent=2))
    return result
_compat.publish('module3.run_consensus_gate_ocr', globals())
import argparse as run_vote_gate_ocr__argparse
import json as run_vote_gate_ocr__json
from pathlib import Path as run_vote_gate_ocr__Path
from prepare_dataset import ROOT as run_vote_gate_ocr__ROOT
from train_yolo import sha as run_vote_gate_ocr__sha, write as run_vote_gate_ocr__write
from run_consensus_gate_ocr import run as run_vote_gate_ocr__original_run
from neural_view_vote import choose as run_vote_gate_ocr__choose
run_vote_gate_ocr__REPORT = run_vote_gate_ocr__ROOT / 'module3/outputs/view_vote_retest_v3/summary.json'

def run_vote_gate_ocr__enhance(current, base, parameters):
    codes = set(current['unconfirmed_suggestions'])
    details = []
    fallback = {v['region']: v['result'] for v in current['fallback_results']}
    for index, region in enumerate(base['regions']):
        read = region['recognition']['baseline']
        previous = fallback.get(index)
        if read and read['evidence_score'] >= 0.8 or (previous and previous['accepted']):
            continue
        groups = [('baseline', region['recognition']['hypotheses'])]
        if previous:
            groups.extend(((tuple(t['bounds']), t['hypotheses']) for t in previous['trials']))
        accepted = run_vote_gate_ocr__choose(groups, **parameters)
        codes.update(accepted)
        if accepted:
            details.append(dict(region=index, unconfirmed_codes=accepted))
    return (sorted(codes), details)

def run_vote_gate_ocr__run(image, out, cached=None):
    report = run_vote_gate_ocr__json.loads(_compat.read_text(run_vote_gate_ocr__REPORT))
    pooled = report['results']['pooled121']
    if pooled['recovery'] < 0.75 or pooled['reference_match_precision'] < 0.75:
        raise ValueError('Overall benchmark profile does not qualify')
    current_folder = run_vote_gate_ocr__Path(cached) if cached else out / 'current'
    if cached:
        current = run_vote_gate_ocr__json.loads(_compat.read_text(current_folder / 'consensus_ocr.json'))
        if current['image_sha256'] != run_vote_gate_ocr__sha(image):
            raise ValueError('Cached image differs')
    else:
        current = run_vote_gate_ocr__original_run(image, current_folder)
    base = run_vote_gate_ocr__json.loads(_compat.read_text(current_folder / 'baseline/targeted_ocr.json'))
    if base['image_sha256'] != run_vote_gate_ocr__sha(image):
        raise ValueError('Wrong baseline image')
    codes, details = run_vote_gate_ocr__enhance(current, base, report['parameters'])
    out.mkdir(parents=True, exist_ok=True)
    result = dict(status='complete', image_sha256=run_vote_gate_ocr__sha(image), unconfirmed_suggestions=codes, original_suggestions=current['unconfirmed_suggestions'], vote_additions=details, container_id=None, decision='manual_review_required', automatic_clearance=False, annotations_used=False, profile='view_vote_manual_review', parameters=report['parameters'], benchmark_scope='121 previously evaluated uncropped TRUDI images; validation-selected retest', benchmark_recovery=pooled['recovery'], benchmark_reference_match_precision=pooled['reference_match_precision'], benchmark_fresh_independent=False, latest_81_recovery=report['results']['final81']['recovery'], strict_all_cohort_gate_met=report['minimum_met'], operational_accuracy_validated=False, source_hashes={n: run_vote_gate_ocr__sha(run_vote_gate_ocr__ROOT / 'module3' / n) for n in ['run_vote_gate_ocr.py', 'neural_view_vote.py']}, benchmark_report_sha256=run_vote_gate_ocr__sha(run_vote_gate_ocr__REPORT))
    run_vote_gate_ocr__write(out / 'vote_ocr.json', result)
    return result

def run_vote_gate_ocr__cli():
    run_vote_gate_ocr__parser = run_vote_gate_ocr__argparse.ArgumentParser()
    run_vote_gate_ocr__parser.add_argument('--image', type=run_vote_gate_ocr__Path, required=True)
    run_vote_gate_ocr__parser.add_argument('--out', type=run_vote_gate_ocr__Path, required=True)
    run_vote_gate_ocr__parser.add_argument('--cached', type=run_vote_gate_ocr__Path)
    run_vote_gate_ocr__args = run_vote_gate_ocr__parser.parse_args()
    run_vote_gate_ocr__result = run_vote_gate_ocr__run(run_vote_gate_ocr__args.image, run_vote_gate_ocr__args.out, run_vote_gate_ocr__args.cached)
    print(run_vote_gate_ocr__json.dumps({k: v for k, v in run_vote_gate_ocr__result.items() if k != 'source_hashes'}, indent=2))
_compat.publish('module3.run_vote_gate_ocr', globals())
import argparse as run_paired_gate__argparse
import json as run_paired_gate__json
from pathlib import Path as run_paired_gate__Path
import sys as run_paired_gate__sys
import time as run_paired_gate__time
from uuid import uuid4 as run_paired_gate__uuid4
from run_vote_gate_ocr import run as run_paired_gate__read_container
from plate_detector import recognize_scene as run_paired_gate__recognize_scene
from manifest_store import evaluate_sqlite as run_paired_gate__evaluate_sqlite
from manifest_verification import utc_time as run_paired_gate__utc_time
from train_yolo import sha as run_paired_gate__sha, write as run_paired_gate__write
run_paired_gate__ROOT = run_paired_gate__Path(str(_root / 'module3\\run_paired_gate.py')).resolve().parents[1]
if str(run_paired_gate__ROOT) not in run_paired_gate__sys.path:
    run_paired_gate__sys.path.insert(0, str(run_paired_gate__ROOT))

def run_paired_gate__run(image, out, gate_id, event_utc, plate_scene=None, manifest_db=None, database=None):
    if not isinstance(gate_id, str) or not gate_id.strip():
        raise ValueError('Gate ID required')
    stamp = run_paired_gate__utc_time(event_utc).isoformat()
    image = run_paired_gate__Path(image)
    out = run_paired_gate__Path(out)
    scene = run_paired_gate__Path(plate_scene) if plate_scene else image
    if not image.is_file() or not scene.is_file():
        raise ValueError('Both scene images must exist')
    started = run_paired_gate__time.perf_counter()
    containers = run_paired_gate__read_container(image, out / 'container')
    plates = run_paired_gate__recognize_scene(scene, out / 'plate')
    codes = containers['unconfirmed_suggestions']
    candidates = plates['plate_candidates']
    result = dict(schema_version=1, module='gate_verification', gate_event_id=str(run_paired_gate__uuid4()), gate_event_timestamp_utc=stamp, gate_id=gate_id, timestamp_source='operator_provided', container_id=None, vehicle_plate=None, container_id_candidates=codes, unconfirmed_suggestions=codes, vehicle_registration_candidates=candidates, plate_unconfirmed_suggestions=plates['unconfirmed_suggestions'], plate_recognition=plates, container_recognition=containers, source_images=dict(container_sha256=run_paired_gate__sha(image), plate_sha256=run_paired_gate__sha(scene)), same_source_image=run_paired_gate__sha(image) == run_paired_gate__sha(scene), container_truck_physical_association='not_verified', decision='manual_review_required', automatic_clearance=False, gate_clearance='not_evaluated', manifest_authorization='not_checked', annotations_used=False, evidence_status='image_only_unvalidated_gate_inference', real_paired_accuracy_validated=False)
    if manifest_db:
        result['manifest_verification'] = run_paired_gate__evaluate_sqlite(run_paired_gate__Path(manifest_db), codes, candidates, stamp, gate_id)
        result['manifest_authorization'] = result['manifest_verification']['manifest_authorization']
    result['processing_seconds'] = run_paired_gate__time.perf_counter() - started
    out.mkdir(parents=True, exist_ok=True)
    run_paired_gate__write(out / 'verification.json', result)
    if database:
        from module4.store import Store
        store = Store(run_paired_gate__Path(database))
        try:
            store.gate(result)
        finally:
            store.close()
    return result

def run_paired_gate__cli():
    run_paired_gate__p = run_paired_gate__argparse.ArgumentParser(description=__doc__)
    for run_paired_gate__name in ['image', 'out']:
        run_paired_gate__p.add_argument('--' + run_paired_gate__name, type=run_paired_gate__Path, required=True)
    run_paired_gate__p.add_argument('--gate-id', required=True)
    run_paired_gate__p.add_argument('--event-utc', required=True)
    run_paired_gate__p.add_argument('--plate-scene', type=run_paired_gate__Path)
    run_paired_gate__p.add_argument('--manifest-db', type=run_paired_gate__Path)
    run_paired_gate__p.add_argument('--database', type=run_paired_gate__Path)
    run_paired_gate__a = run_paired_gate__p.parse_args()
    run_paired_gate__r = run_paired_gate__run(**vars(run_paired_gate__a))
    print(run_paired_gate__json.dumps({k: run_paired_gate__r[k] for k in ['container_id_candidates', 'vehicle_registration_candidates', 'decision', 'processing_seconds']}, indent=2))
_compat.publish('module3.run_paired_gate', globals())
import argparse as run_gate_inspection_batch__argparse
import json as run_gate_inspection_batch__json
from pathlib import Path as run_gate_inspection_batch__Path
from run_paired_gate import run as run_gate_inspection_batch__run
from prepare_dataset import ROOT as run_gate_inspection_batch__ROOT
from train_yolo import sha as run_gate_inspection_batch__sha

def run_gate_inspection_batch__disposition(result):
    match = result.get('manifest_verification', {})
    if not result['container_id_candidates'] or not result['vehicle_registration_candidates']:
        return ('manual_review', 'Missing or unreadable identifier')
    if match.get('manifest_match'):
        return ('eligible_manual_check', 'Synthetic booking matches; manual verification required')
    return ('not_allowed', match.get('reason', 'manifest_not_checked'))

def run_gate_inspection_batch__inspect(out, limit=6, progress=None):
    dataset = run_gate_inspection_batch__ROOT / 'datasets/mod3/synthetic_gate_pairs_v1'
    samples = run_gate_inspection_batch__json.loads(_compat.read_text(dataset / 'samples.json'))
    selected = []
    for scenario in ['match', 'wrong_plate', 'unknown_container', 'expired', 'wrong_gate', 'cancelled']:
        selected.append(next((r for r in samples if r['split'] == 'test' and r['scenario'] == scenario and (r['appearance'] == 'clean'))))
    selected.extend((r for r in samples if r['split'] == 'test' and r['sample_id'] not in {s['sample_id'] for s in selected}))
    selected = selected[:limit]
    out = run_gate_inspection_batch__Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, sample in enumerate(selected):
        source = dataset / sample['image']
        folder = out / sample['sample_id']
        try:
            if run_gate_inspection_batch__sha(source) != sample['image_sha256']:
                raise ValueError('Dataset image hash mismatch')
            result = run_gate_inspection_batch__run(source, folder, sample['gate_id'], sample['event_utc'], manifest_db=dataset / 'manifest.sqlite')
            state, reason = run_gate_inspection_batch__disposition(result)
            row = dict(sample_id=sample['sample_id'], image=str(source.resolve()), image_sha256=run_gate_inspection_batch__sha(source), container_ids=result['container_id_candidates'], plates=result['vehicle_registration_candidates'], plate_regions=len(result['plate_recognition']['regions']), status=state, reason=reason, verification_path=str((folder / 'verification.json').resolve()), processing_seconds=result['processing_seconds'])
        except Exception as error:
            row = dict(sample_id=sample['sample_id'], image=str(source.resolve()), container_ids=[], plates=[], plate_regions=0, status='processing_error', reason=str(error), processing_seconds=None)
        rows.append(row)
        summary = dict(status='complete' if len(rows) == len(selected) else 'running', data_status='synthetic', scope='Separate synthetic gate-image batch; not matched to historical AIS voyages', selected_images=len(selected), images_processed=len(rows), successful_images=sum((r['status'] != 'processing_error' for r in rows)), container_ids_read=sum((len(r['container_ids']) for r in rows)), plates_read=sum((len(r['plates']) for r in rows)), plate_regions_detected=sum((r['plate_regions'] for r in rows)), unique_container_ids=sorted({c for r in rows for c in r['container_ids']}), unique_plates=sorted({p for r in rows for p in r['plates']}), eligible_manual_check=sum((r['status'] == 'eligible_manual_check' for r in rows)), not_allowed=sum((r['status'] == 'not_allowed' for r in rows)), manual_review=sum((r['status'] in {'manual_review', 'processing_error'} for r in rows)), automatic_clearance=False, real_accuracy_validated=False, rows=rows)
        (out / 'inspection.json').write_text(run_gate_inspection_batch__json.dumps(summary, indent=2), encoding='utf-8')
        if progress:
            progress(summary)
    return summary

def run_gate_inspection_batch__cli():
    run_gate_inspection_batch__p = run_gate_inspection_batch__argparse.ArgumentParser()
    run_gate_inspection_batch__p.add_argument('--out', type=run_gate_inspection_batch__Path, required=True)
    run_gate_inspection_batch__p.add_argument('--limit', type=int, default=121)
    run_gate_inspection_batch__p.add_argument('--source', choices=['trudi', 'synthetic'], default='trudi')
    run_gate_inspection_batch__a = run_gate_inspection_batch__p.parse_args()
    if not 1 <= run_gate_inspection_batch__a.limit <= 121:
        run_gate_inspection_batch__p.error('Limit must be 1–121')
    run_gate_inspection_batch__callback = lambda r: print(run_gate_inspection_batch__json.dumps({k: v for k, v in r.items() if k != 'rows'}), flush=True)
    if run_gate_inspection_batch__a.source == 'trudi':
        from export_trudi_inspection import export as run_gate_inspection_batch__export
        run_gate_inspection_batch__export(run_gate_inspection_batch__a.out, run_gate_inspection_batch__a.limit, run_gate_inspection_batch__callback)
    else:
        run_gate_inspection_batch__inspect(run_gate_inspection_batch__a.out, min(run_gate_inspection_batch__a.limit, 120), run_gate_inspection_batch__callback)
_compat.publish('module3.run_gate_inspection_batch', globals())

if __name__ == '__main__': _compat.component_main('module3')
