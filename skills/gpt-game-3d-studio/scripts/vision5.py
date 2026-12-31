"""Technical checks on real captures and blinded presentation for aesthetic review."""
import argparse
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageOps

IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.avif', '.bmp', '.gif'}
VIDEOS = {'.mp4', '.webm', '.mov', '.mkv', '.m4v'}
CAPTURE = re.compile(r'^(level|moved)-(\d+)\.png$')


def _open(path):
    with Image.open(path) as raw:
        if min(raw.size) < 48 or raw.width * raw.height > 40000000:
            raise ValueError(f'{path.name}: unsupported image dimensions')
        im = ImageOps.exif_transpose(raw)
        if 'A' in im.getbands() or 'transparency' in im.info:
            rgba = im.convert('RGBA')
            im = Image.new('RGB', im.size, (16, 16, 16))
            im.paste(rgba, mask=rgba.getchannel('A'))
        return im.convert('RGB')


def _pixels(im):
    im.thumbnail((512, 320), Image.Resampling.BOX)
    return np.asarray(im, dtype=np.int16)


def _core(rgb):
    h, w = rgb.shape[:2]
    return rgb[h//8:h-h//8, w//16:w-w//16]


def _metrics(rgb):
    # Code-value luma, not absolute luminance or a perceptual quality score.
    y = _core(rgb).astype(np.float32) @ np.array([.213, .715, .072], np.float32)
    edges = np.maximum(np.abs(y[1:,1:]-y[1:,:-1]), np.abs(y[1:,1:]-y[:-1,1:]))
    spread = float(y.std())
    edge_density = float(np.mean(edges > 7))
    black, white = float(np.mean(y < 8)), float(np.mean(y > 247))
    return dict(mean=round(float(y.mean()), 2), contrast=round(spread, 2),
                dark=round(black, 5), bright=round(white, 5), edges=round(edge_density, 5),
                blank=bool(spread < 2 or edge_density < .00025 or max(black, white) > .992))


def _change(a, b):
    diff = np.abs(a-b).max(axis=2)
    region = _core(diff)
    return dict(mean=round(float(region.mean()), 4),
                changed=round(float(np.mean(region >= 12)), 6),
                whole=round(float(np.mean(diff >= 12)), 6))


def _paths(folder):
    pairs = collections.defaultdict(dict)
    for path in sorted(Path(folder).glob('*.png')):
        match = CAPTURE.fullmatch(path.name)
        if match:
            name, number = match.groups()
            pairs[number][name] = path
    return pairs


def assess(folder: Path):
    pairs = _paths(folder)
    issues, warnings, frames, changes, seen = [], [], {}, {}, {}
    if not pairs:
        issues.append('Missing level-N.png and moved-N.png captures')
    for num in sorted(pairs, key=int):
        pix = {}
        for step in ('level', 'moved'):
            name = f'{step}-{num}.png'
            if step not in pairs[num]:
                issues.append(f'Missing {name}')
                continue
            try:
                im = _open(pairs[num][step])
            except (ValueError, OSError, Image.DecompressionBombError) as exc:
                issues.append(f'{name}: decode failed ({exc})')
                continue
            size = list(im.size)
            pix[step] = _pixels(im)
            key = hashlib.sha256(pix[step].tobytes()).hexdigest()
            if key in seen:
                warnings.append(f'{name}: repeats {seen[key]}')
            seen[key] = name
            stats = frames[name] = dict(size=size, **_metrics(pix[step]))
            if stats['blank']:
                issues.append(f'{name}: blank or featureless play area')
            elif max(stats['dark'], stats['bright']) > .22 or not 27 < stats['mean'] < 230:
                warnings.append(f'{name}: inspect shadow/highlight detail')
            elif stats['contrast'] < 14:
                warnings.append(f'{name}: low contrast, check readability')
        if len(pix) != 2:
            continue
        if frames[f'level-{num}.png']['size'] != frames[f'moved-{num}.png']['size']:
            issues.append(f'Pair {num}: viewport mismatch')
            continue
        change = changes[num] = _change(pix['level'], pix['moved'])
        if change['changed'] < .0004:
            issues.append(f'Pair {num}: frozen or no visible movement in play area')
        elif change['changed'] < .0015:
            warnings.append(f'Pair {num}: very limited motion, inspect the actor')
        elif change['changed'] > .68:
            warnings.append(f'Pair {num}: large image jump, check camera and exposure')
    return dict(kind='vision5', issues=issues, warnings=warnings, frames=frames, changes=changes)


def _ffmpeg():
    binary = os.getenv('STUDIO_FFMPEG') or shutil.which('ffmpeg')
    if binary:
        return binary
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def video(file):
    # Sample live-action footage only. Title cards and transitions may legitimately hold.
    args = [_ffmpeg(), '-nostdin', '-v', 'error', '-xerror', '-protocol_whitelist', 'file,pipe',
            '-format_whitelist', 'mov,matroska,webm,mov,mp4,m4a,3gp,3g2,mj2',
            '-i', str(Path(file).resolve(strict=True)), '-map', '0:v:0', '-an',
            '-vf', 'fps=4:round=up,scale=256:144:flags=area', '-frames:v', '480',
            '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    proc = subprocess.run(args, capture_output=True, timeout=100)
    if proc.returncode or not proc.stdout:
        raise ValueError('Video decode failed: '+proc.stderr.decode(errors='replace')[-240:])
    pixels = np.frombuffer(proc.stdout, dtype=np.uint8).reshape((-1,144,256,3))
    issues, warnings, stills, jumps, blanks = [], [], [], [], []
    run = 0
    previous = None
    peak = 0
    for i, frame in enumerate(pixels):
        frame = frame.astype(np.int16)
        if _metrics(frame)['blank']:
            blanks.append(i / 4)
        if previous is not None:
            ch = _change(previous, frame)
            peak = max(peak, ch['changed'])
            run = run+1 if ch['changed'] < .0004 else 0
            if run == 4:
                stills.append((i-4)/4)
            if ch['changed'] > .88 and ch['mean'] > 58:
                jumps.append(i/4)
        previous = frame
    if len(blanks) == len(pixels):
        issues.append('No resolved play image in video samples')
    if len(pixels) >= 4 and peak < .0004:
        issues.append('Entire sample sequence appears static')
    if blanks:
        warnings.append('Blank samples: inspect fades, black frames and titles')
    if stills:
        warnings.append('Long holds: check for stalls or intentional stills')
    if jumps:
        warnings.append('Large changes: inspect cuts and camera jumps')
    return dict(kind='video5', issues=issues, warnings=warnings, samples=len(pixels),
                holds_s=stills, jumps_s=jumps, blanks_s=blanks, sample_limit_reached=len(pixels)==480)


def _structured(row):
    if not isinstance(row, dict) or row.get('issues') != []:
        return False
    def positive(k):
        x = row.get(k)
        return type(x) in (float, int) and x > 0 and math.isfinite(x)
    if row.get('status')=='verified' and positive('steps'):
        checks, levels = row.get('assertions'), row.get('levels')
        return (isinstance(checks, list) and bool(checks) and
                all(isinstance(s, str) and s.strip() for s in checks) and
                isinstance(levels, list) and bool(levels) and
                all(isinstance(stage, dict) and 'stage' in stage and
                    all(type(stage.get(k)) in (int,float) and math.isfinite(stage[k])
                        and stage[k] > 0 for k in ('steps','draws','triangles','ms95'))
                    for stage in levels))
    if row.get('kind') == 'vision5':
        return bool(row.get('frames') and row.get('changes')
                    and all(not m.get('blank', True) for m in row['frames'].values())
                    and all(m.get('changed', 0) >= .0004 for m in row['changes'].values()))
    if row.get('kind') == 'video5':
        return positive('samples') and 'holds_s' in row and 'blanks_s' in row
    if positive('frames') and positive('seconds') and positive('expected_fps'):
        return abs(row['seconds'] * row['expected_fps'] - row['frames']) < 1 and bool(row.get('size'))
    if row.get('mode') and positive('width') and positive('height'):
        if positive('count') and positive('ms95') and positive('ms99'):
            return True
        return row.get('status') in ('replayed','asserted') and positive('inputEvents') and bool(row.get('shots'))
    return False


def validate_evidence(paths):
    """Raise ValueError for unsupported files, corrupt media and unrecognized records."""
    if not isinstance(paths, (tuple,list)) or not paths:
        raise ValueError('Non-empty evidence list required')
    for name in paths:
        try:
            path = Path(name).resolve(strict=True)
            if not path.is_file() or Path.cwd() not in path.parents or path.stat().st_size == 0:
                raise ValueError('Expected a non-empty local project file')
            ext = path.suffix.lower()
            if ext in IMAGES:
                if _metrics(_pixels(_open(path)))['blank']:
                    raise ValueError('Blank or featureless image')
            elif ext in VIDEOS:
                issues = video(path)['issues']
                if issues:
                    raise ValueError(', '.join(issues))
            elif ext == '.json':
                obj = json.loads(path.read_text(encoding='utf-8'))
                items = obj if isinstance(obj, list) else [obj]
                if not items or not all(_structured(x) for x in items):
                    raise ValueError('Expected structured QA results with no blocking issues')
            else:
                raise ValueError('Expected captured image, video or supported QA JSON')
        except (ValueError, OSError, RuntimeError, TypeError, AttributeError, ImportError,
                OverflowError, Image.DecompressionBombError, subprocess.TimeoutExpired) as exc:
            raise ValueError(f'{name}: {exc}') from exc


def blind(left, right, dest):
    """Make paired, shuffled review sheets. Only share the sheets/ directory."""
    left, right, dest = map(Path,(left,right,dest))
    def captures(src):
        if src.is_file():
            return {'image': src}
        return {p.name:p for p in src.glob('*.png') if CAPTURE.fullmatch(p.name)}
    a,b = captures(left), captures(right)
    if not a or set(a)!=set(b):
        raise ValueError('Expected two images or folders with matching level-N and moved-N captures')
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'sheets').mkdir()
    key, rng = {}, random.SystemRandom()
    names = sorted(a)
    rng.shuffle(names)
    for i,name in enumerate(names,1):
        order=[a[name],b[name]]
        rng.shuffle(order)
        im1,im2=map(_open,order)
        if im1.size != im2.size:
            raise ValueError('Render both candidates at the same viewport')
        w,h=im1.size
        scale=min(1.,960/w,840/h)
        w,h=round(w*scale),round(h*scale)
        sheet=Image.new('RGB',(2*w+24,h+42),'#181b20')
        draw=ImageDraw.Draw(sheet)
        for label,x,im in [('A',8,im1),('B',w+16,im2)]:
            draw.text((x+3,6),label,fill='white',font_size=18)
            sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,34))
        file=f'pair-{i:03}.png'
        sheet.save(dest/'sheets'/file)
        key[file]={'A':str(order[0]),'B':str(order[1])}
    (dest/'key.json').write_text(json.dumps(key,ensure_ascii=False,indent=2))
    return dict(sheets=len(key), review=str(dest/'sheets'))


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    sub.add_parser('assess').add_argument('folder',type=Path)
    sub.add_parser('video').add_argument('file',type=Path)
    sub.add_parser('evidence').add_argument('paths',nargs='+')
    ab=sub.add_parser('blind')
    for k in ('left','right','dest'):
        ab.add_argument(k,type=Path)
    a=p.parse_args()
    if a.mode=='blind':
        result=blind(a.left,a.right,a.dest)
    elif a.mode=='assess':
        result=assess(a.folder)
    elif a.mode=='video':
        result=video(a.file)
    else:
        validate_evidence(a.paths)
        result={'accepted':len(a.paths)}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(bool(result.get('issues')))


if __name__=='__main__':
    try:
        sys.exit(cli())
    except (ValueError, OSError, ImportError, RuntimeError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
