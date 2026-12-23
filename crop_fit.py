"""Plan an exact aspect ratio crop without reading media files."""
import argparse
import json
from math import gcd
import re
import sys

__version__ = '1.0.0'


def numbers(text, separator, length):
    parts = text.split(separator)
    if len(parts) != length or not all(re.fullmatch('[0-9]{1,6}', p) for p in parts):
        raise ValueError('Use unsigned integers from 0 to 999999 in each field.')
    return tuple(map(int, parts))


def axis(size, extent, start, end):
    """Nearest even origin in [end - extent, start], breaking ties left/up."""
    lo = (max(0, end - extent) + 1) // 2 * 2
    hi = min(size - extent, start) // 2 * 2
    if lo > hi:
        return None
    return min(hi, max(lo, ((size - extent + 1) // 4) * 2))


def plan(source, target, boxes):
    width, height = source
    a, b = target
    if min(width, height, a, b) < 1:
        raise ValueError('Dimensions and aspect terms must be positive.')
    if width % 2 or height % 2:
        raise ValueError('Source dimensions must be even.')
    divisor = gcd(a, b)
    a, b = a // divisor, b // divisor
    scale = min(width // a, height // b) // 2 * 2
    if not scale:
        raise ValueError('No positive even crop has this exact ratio.')
    cw, ch = a * scale, b * scale
    if not 1 <= len(boxes) <= 128:
        raise ValueError('Supply 1 to 128 protected rectangles.')
    for x, y, w, h in boxes:
        if min(x, y) < 0 or min(w, h) < 1 or x+w > width or y+h > height:
            raise ValueError('A protected rectangle is empty or outside the source.')

    def fit(group):
        left = min(x for x, y, w, h in group)
        top = min(y for x, y, w, h in group)
        right = max(x+w for x, y, w, h in group)
        bottom = max(y+h for x, y, w, h in group)
        x = axis(width, cw, left, right)
        y = axis(height, ch, top, bottom)
        if x is None or y is None:
            return None
        return f'crop={cw}:{ch}:{x}:{y}'

    combined = fit(boxes)
    singles = [fit([box]) for box in boxes]
    decision = 'fit' if combined else 'relayout' if None in singles else 'separate'
    return {'decision': decision, 'size': [cw, ch], 'filter': combined,
            'individual_filters': singles}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', action='version', version=__version__)
    parser.add_argument('source', metavar='WIDTHxHEIGHT')
    parser.add_argument('target', metavar='W:H')
    parser.add_argument('protect', metavar='X,Y,W,H', nargs='+')
    args = parser.parse_args(argv)
    try:
        result = plan(numbers(args.source, 'x', 2), numbers(args.target, ':', 2),
                      [numbers(item, ',', 4) for item in args.protect])
    except ValueError as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result))
    return 0 if result['filter'] else 1


if __name__ == '__main__':
    sys.exit(main())
