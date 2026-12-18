#!/usr/bin/env python3
"""Split each SRT cue at commas and distribute its duration by visible text length."""
import argparse
import json
import re
from pathlib import Path

COMMAS = re.compile(r'[，,]')
REMOVE = re.compile(r'[，,。．.：:“”"「」『』‘’]')
STAMP = re.compile(r'^(\d{2}):(\d{2}):(\d{2}),([0-9]{3})$')

def milliseconds(stamp):
    m = STAMP.fullmatch(stamp)
    if not m:
        raise ValueError(f'Invalid SRT timecode: {stamp}')
    h, minute, second, milli = map(int, m.groups())
    return ((h * 60 + minute) * 60 + second) * 1000 + milli

def stamp(ms):
    h, rest = divmod(ms, 3600000)
    minute, rest = divmod(rest, 60000)
    second, milli = divmod(rest, 1000)
    return f'{h:02}:{minute:02}:{second:02},{milli:03}'

def split_srt(content, audio_boundaries=None):
    result = []
    for cue_no, block in enumerate(re.split(r'\n\s*\n', content.replace('\r\n', '\n').lstrip('\ufeff').strip()), 1):
        lines = block.splitlines()
        if len(lines) < 3 or '-->' not in lines[1]:
            raise ValueError(f'Invalid SRT block: {block[:60]!r}')
        start, end = (milliseconds(x.strip()) for x in lines[1].split('-->'))
        if end <= start:
            raise ValueError('SRT cue must have positive duration')
        raw = ' '.join(x.strip() for x in lines[2:]).strip()
        parts = [REMOVE.sub('', p).strip() for p in COMMAS.split(raw)]
        parts = [p for p in parts if p]
        if not parts:
            raise ValueError(f'SRT cue has no text: {lines[0]}')
        span = end - start
        if span < len(parts):
            raise ValueError('Too many comma parts for available milliseconds')
        weights = [len(re.sub(r'\s+', '', p)) for p in parts]
        total = sum(weights)
        # Cumulative boundaries keep the first and last source timestamps exact.
        if audio_boundaries is not None:
            supplied = audio_boundaries.get(str(cue_no), [])
            if len(supplied) != len(parts)-1:
                raise ValueError(f'Cue {cue_no}: expected {len(parts)-1} audio boundaries, got {len(supplied)}')
            boundaries = [start] + [round(float(x)*1000) for x in supplied] + [end]
        else:
            boundaries = [start]
            cumulative = 0
            for weight in weights[:-1]:
                cumulative += weight
                boundaries.append(start + round(span * cumulative / total))
            boundaries.append(end)
        if any(b <= a for a, b in zip(boundaries, boundaries[1:])):
            raise ValueError('Allocated subtitle shorter than 1 ms')
        result.extend((a, b, p) for a, b, p in zip(boundaries, boundaries[1:], parts))
    return '\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}'
                      for i, (a, b, text) in enumerate(result, 1)) + '\n', result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--boundaries', type=Path, help='JSON: original cue number -> speech-aligned split points in seconds')
    args = ap.parse_args()
    if args.source.resolve() == args.output.resolve():
        raise SystemExit('Use a separate output path, then replace the source after verifying it.')
    boundaries = json.loads(args.boundaries.read_text()) if args.boundaries else None
    content, cues = split_srt(args.source.read_text(encoding='utf-8-sig'), boundaries)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding='utf-8')
    print(f'{len(cues)} subtitles -> {args.output}')

if __name__ == '__main__':
    main()
