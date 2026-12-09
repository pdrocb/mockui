#!/usr/bin/env python3
"""mockui kit: the pieces every board of a project shares, each stamped with the
fingerprint of the source files it was built from.

Run from the project root (or pass --root). Standard library only; photos also needs sips
(macOS) and cwebp.

  kit.py check
      List every piece as fresh, stale or missing.
  kit.py fonts "Family[:weight[:style]]=path/to/font" ...
      Write fonts.css with the fonts embedded, and stamp it.
  kit.py photos <width> "name=path/to/photo" ...
      Write photos/<name>.webp, upright and <width> px wide, and stamp them.
  kit.py stamp [--add] <piece> <file-in-kit> <source> [<source> ...]
      Record that <file-in-kit> was built from these sources, as they are now.
  kit.py inline <source.html> <board.html>
      Write the self-contained board: resolve every embed:<path> in the source.

embed:<path> forms, with <path> relative to the project root, or @mockui/<file> for
the skill's own assets (the board's fixed chrome):
  /*embed:path*/       the file's text, inside a <style> or a <script>
  <!--embed:path-->    the file's text, inside the page (HTML or SVG)
  url(embed:path)      a data URI. An image used more than once is embedded once.
  src="embed:path"     a data URI, once per use
"""
import argparse
import base64
import hashlib
import json
import mimetypes
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from collections import Counter
from pathlib import Path

KIT = Path('.claude') / 'mockui'
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
MIME = {
    '.otf': 'font/otf', '.ttf': 'font/ttf', '.woff': 'font/woff', '.woff2': 'font/woff2',
    '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
    '.webp': 'image/webp', '.gif': 'image/gif', '.avif': 'image/avif',
}


def fail(message):
    print('kit: ' + message, file=sys.stderr)
    sys.exit(1)


def sha(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def load(root):
    manifest = root / KIT / 'kit.json'
    if not manifest.exists():
        return {'pieces': {}}
    return json.loads(manifest.read_text(encoding='utf-8'))


def save(root, data):
    (root / KIT).mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    (root / KIT / 'kit.json').write_text(text, encoding='utf-8')


def record(root, piece, kit_file, sources, add=False):
    if not (root / KIT / kit_file).exists():
        fail(f'{KIT.as_posix()}/{kit_file} does not exist; build the piece before stamping it')
    stamped = {}
    for source in sources:
        path = root / source
        if not path.is_file():
            fail(f'source not found: {source} (paths are relative to the project root)')
        stamped[Path(source).as_posix()] = sha(path)
    data = load(root)
    old = data['pieces'].get(piece, {}).get('sources', {}) if add else {}
    data['pieces'][piece] = {'file': kit_file, 'sources': {**old, **stamped}}
    save(root, data)
    print(f'stamped {piece}: {kit_file}, {len(data["pieces"][piece]["sources"])} sources')


def check(root):
    data = load(root)
    if not data['pieces']:
        print(f'no kit at {KIT.as_posix()}: build each piece the first time a board needs it')
        return
    for name, piece in sorted(data['pieces'].items()):
        if not (root / KIT / piece['file']).exists():
            print(f'missing {name}: {piece["file"]} is gone')
            continue
        changed = []
        for source, digest in piece['sources'].items():
            path = root / source
            if not path.is_file():
                changed.append(source + ' (gone)')
            elif sha(path) != digest:
                changed.append(source)
        if changed:
            print(f'stale   {name}: {piece["file"]}; changed: {", ".join(changed)}')
        else:
            print(f'fresh   {name}: {piece["file"]}')


def woff(sfnt):
    """An OTF or TTF as WOFF: the same font with each table deflated, about half the weight."""
    flavor, count = struct.unpack('>4sH', sfnt[:6])
    tables = [struct.unpack('>4sIII', sfnt[12 + 16 * i:28 + 16 * i]) for i in range(count)]
    entries, data, total = [], b'', 12 + 16 * count
    for tag, checksum, offset, length in sorted(tables, key=lambda table: table[2]):  # the font's own order
        raw = sfnt[offset:offset + length]
        packed = zlib.compress(raw, 9)
        body = packed if len(packed) < length else raw
        entries.append(struct.pack('>4sIIII', tag, 44 + 20 * count + len(data), len(body), length, checksum))
        data += body + b'\0' * (-len(body) % 4)
        total += (length + 3) & ~3
    size = 44 + 20 * count + len(data)
    head = struct.pack('>4s4sIHHIHHIIIII', b'wOFF', flavor, size, count, 0, total, 1, 0, 0, 0, 0, 0, 0)
    return head + b''.join(sorted(entries)) + data  # the directory goes by tag


def fonts(root, specs):
    rules, sources = [], []
    for spec in specs:
        if '=' not in spec:
            fail(f'font "{spec}" must be Family[:weight[:style]]=path')
        face, source = spec.rsplit('=', 1)
        parts = face.split(':')
        path = root / source
        if not path.is_file():
            fail(f'font not found: {source}')
        mime = MIME.get(path.suffix.lower())
        if not mime or not mime.startswith('font/'):
            fail(f'not a font file: {source}')
        rule = f"font-family:'{parts[0]}';"
        if len(parts) > 1 and parts[1]:
            rule += f'font-weight:{parts[1]};'
        if len(parts) > 2 and parts[2]:
            rule += f'font-style:{parts[2]};'
        data = path.read_bytes()
        if data[:4] in (b'\x00\x01\x00\x00', b'OTTO', b'true'):
            data, mime = woff(data), 'font/woff'
        encoded = base64.b64encode(data).decode()
        rules.append(f'@font-face{{{rule}src:url(data:{mime};base64,{encoded})}}')
        sources.append(source)
    (root / KIT).mkdir(parents=True, exist_ok=True)
    (root / KIT / 'fonts.css').write_text('\n'.join(rules) + '\n', encoding='utf-8')
    record(root, 'fonts', 'fonts.css', sources)


def turned(png):
    """Degrees clockwise a PNG written by sips must be turned to stand upright. A phone stores a
    photo as the sensor saw it and notes the turn in EXIF; WebP gets the pixels and not the note."""
    data, at = png.read_bytes(), 8
    while at < len(data):
        size, tag = struct.unpack('>I4s', data[at:at + 8])
        if tag == b'eXIf':
            tiff = data[at + 8:at + 8 + size]
            order = '<' if tiff[:2] == b'II' else '>'
            first = struct.unpack(order + 'I', tiff[4:8])[0]
            for i in range(struct.unpack(order + 'H', tiff[first:first + 2])[0]):
                entry = tiff[first + 2 + 12 * i:first + 14 + 12 * i]
                if struct.unpack(order + 'H', entry[:2])[0] == 0x0112:  # Orientation
                    # ponytail: mirrored orientations (2, 4, 5, 7) are left alone, cameras do not write them
                    return {3: 180, 6: 90, 8: 270}.get(struct.unpack(order + 'H', entry[8:10])[0], 0)
        at += 12 + size
    return 0


def photos(root, width, specs):
    """Each photo as WebP, upright and `width` px wide: a third to a half lighter than a JPEG that
    looks the same. A copy never weighs more than its source: when it would, the source is the photo."""
    sips, cwebp = shutil.which('sips'), shutil.which('cwebp')
    if not sips or not cwebp:
        fail('photos needs sips (macOS) and cwebp (brew install webp). Without them, write each photo '
             f'to {KIT.as_posix()}/photos/ by hand: WebP at quality 85, upright, {width} px wide, color '
             'profile kept (ImageMagick: magick in -auto-orient -resize ' + str(width) + ' -quality 85 '
             'out.webp). Then: kit.py stamp --add photos photos <source>...')
    folder = root / KIT / 'photos'
    folder.mkdir(parents=True, exist_ok=True)
    sources = []
    for spec in specs:
        name, _, source = spec.partition('=')
        src = root / source
        if not name or not src.is_file():
            fail(f'photo "{spec}" must be name=path, with the path relative to the project root')
        out = folder / (name + '.webp')
        with tempfile.TemporaryDirectory() as tmp:
            feed = Path(tmp) / 'photo.png'
            png = lambda *how: subprocess.run([sips, '-s', 'format', 'png', *how, str(src), '--out', str(feed)],
                                              capture_output=True, text=True)
            png('-Z', '64')  # a small copy first, only to read how the photo is turned
            sides = re.findall(r'pixel(?:Width|Height): (\d+)', subprocess.run(
                [sips, '-g', 'pixelWidth', '-g', 'pixelHeight', str(src)], capture_output=True, text=True).stdout)
            if not feed.is_file() or len(sides) != 2:
                fail(f'not a photo sips can read: {source}')
            turn = turned(feed)
            side, wide = ('Height', int(sides[1])) if turn in (90, 270) else ('Width', int(sides[0]))
            png(*([f'--resample{side}', str(width)] if wide > width else []))
            if turn:
                subprocess.run([sips, '-r', str(turn), str(feed)], capture_output=True)
            done = subprocess.run([cwebp, '-quiet', '-q', '85', '-m', '6', '-sharp_yuv', '-metadata', 'icc',
                                   str(feed), '-o', str(out)], capture_output=True, text=True)
        if done.returncode:
            fail(f'cwebp could not write {name}.webp: {done.stderr.strip()[:200]}')
        keep, heavier = out, out.stat().st_size >= src.stat().st_size
        if heavier and MIME.get(src.suffix.lower(), '').startswith('image/'):
            keep = folder / (name + src.suffix.lower())
            out.unlink()
            shutil.copyfile(src, keep)
        for old in folder.iterdir():
            if old.stem == name and old != keep:
                old.unlink()  # the same photo from an earlier build, in another format
        print(f'{keep.relative_to(root).as_posix()}: {keep.stat().st_size // 1024} KB'
              + (' (the source: its copy weighed more)' if heavier else ''))
        sources.append(source)
    record(root, 'photos', 'photos', sources, add=True)


TEXT = re.compile(r'/\*embed:(?P<css>[^*]+?)\*/|<!--embed:(?P<html>.+?)-->')
URL = re.compile(r'url\(\s*(["\']?)embed:([^\s)"\'<>]+)\1\s*\)')
DATA = re.compile(r'embed:(?P<data>[^\s)"\'<>]+)')


def where(root, raw):
    """The file an embed names: in the project, or in the skill's assets for @mockui/."""
    if raw.startswith('@mockui/'):
        return ASSETS / raw[len('@mockui/'):]
    return root / raw


def inline(root, source, board):
    text = Path(source).read_text(encoding='utf-8')
    missing, count, uses, outside = [], 0, Counter(), []

    def as_text(match):
        nonlocal count
        raw = (match.group('css') or match.group('html')).strip()
        path = where(root, raw)
        if not path.is_file():
            missing.append(raw)
            return match.group(0)
        count += 1
        return path.read_text(encoding='utf-8')

    def as_data(match):
        nonlocal count
        raw = match.group('data')
        path = where(root, raw)
        if not path.is_file():
            missing.append(raw)
            return match.group(0)
        mime = MIME.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0]
        if not mime:
            fail(f'unknown file type, cannot embed: {raw}')
        count += 1
        uses[raw] += 1
        in_kit = raw.startswith((KIT.as_posix() + '/', '@mockui/'))
        if not in_kit and mime.startswith('image/') and path.stat().st_size > 50_000:
            outside.append(f'{raw} ({path.stat().st_size // 1024} KB)')
        return f'data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}'

    # Twice, so an embedded file (a stylesheet) may itself point at files to embed.
    for _ in range(2):
        text = TEXT.sub(as_text, text)
    if missing:
        fail('nothing written; files not found: ' + ', '.join(sorted(set(missing))))

    # An image drawn in several frames is embedded once, as a custom property they all read.
    # A photo repeated four times is what takes a board from 2 MB to 6.
    shared = {}
    for raw, times in Counter(m.group(2) for m in URL.finditer(text)).items():
        path = where(root, raw)
        if times > 1 and path.is_file() and MIME.get(path.suffix.lower(), '').startswith('image/'):
            shared[raw] = f'--mk-e{len(shared)}'
    if shared:
        text = URL.sub(lambda m: f'var({shared[m.group(2)]})' if m.group(2) in shared else m.group(0), text)
        rules = ''.join(f'{name}:url(embed:{raw});' for raw, name in shared.items())
        style = f'<style>:root{{{rules}}}</style>\n'
        at = text.find('</head>')
        text = text[:at] + style + text[at:] if at >= 0 else style + text

    text = DATA.sub(as_data, text)
    if missing:
        fail('nothing written; files not found: ' + ', '.join(sorted(set(missing))))
    remote = re.findall(r'(?:src|href)=["\']https?://[^"\']+|url\(["\']?https?://[^)]+', text)
    out = Path(board)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')
    size = len(text.encode('utf-8'))
    weight = Counter()
    for kind, payload in re.findall(r'data:(font|image)/[\w.+-]+;base64,([A-Za-z0-9+/=]+)', text):
        weight[kind] += len(payload)
    rest = size - weight['font'] - weight['image']
    print(f'wrote {out} ({size // 1024} KB: fonts {weight["font"] // 1024}, images {weight["image"] // 1024}, '
          f'the rest {rest // 1024}; {count} files embedded)')
    if outside:
        print('note: images from outside the kit: ' + ', '.join(sorted(set(outside)))
              + '. A photo goes into the kit first (kit.py photos), so every board shares one light copy.')
    again = [f'{Path(raw).name} x{times}' for raw, times in uses.items()
             if times > 1 and where(root, raw).stat().st_size > 50_000]
    if again:
        print('note: embedded more than once: ' + ', '.join(again)
              + '. Drawn as a CSS background, url(...), a file is embedded once.')
    if size > 3_000_000:
        print('note: over 3 MB. Boards this heavy have failed to open in file panes and embedded browsers.')
    if remote:
        print(f'warning: {len(remote)} network references left, the board must have none:')
        for reference in sorted(set(remote))[:5]:
            print('  ' + reference[:120])


def main():
    parser = argparse.ArgumentParser(description='mockui kit')
    parser.add_argument('--root', default='.', help='project root (default: current folder)')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('check')
    font_parser = commands.add_parser('fonts')
    font_parser.add_argument('specs', nargs='+')
    photo_parser = commands.add_parser('photos')
    photo_parser.add_argument('width', type=int, help='px: twice the widest a board draws them')
    photo_parser.add_argument('specs', nargs='+')
    stamp_parser = commands.add_parser('stamp')
    stamp_parser.add_argument('--add', action='store_true', help='keep the sources already recorded')
    stamp_parser.add_argument('piece')
    stamp_parser.add_argument('file')
    stamp_parser.add_argument('sources', nargs='+')
    inline_parser = commands.add_parser('inline')
    inline_parser.add_argument('source')
    inline_parser.add_argument('board')
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if args.command == 'check':
        check(root)
    elif args.command == 'fonts':
        fonts(root, args.specs)
    elif args.command == 'photos':
        photos(root, args.width, args.specs)
    elif args.command == 'stamp':
        record(root, args.piece, args.file, args.sources, add=args.add)
    elif args.command == 'inline':
        inline(root, args.source, args.board)


if __name__ == '__main__':
    main()
