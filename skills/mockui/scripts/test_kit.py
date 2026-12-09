#!/usr/bin/env python3
"""The checks for kit.py: inline, fonts and photos. Run: python3 scripts/test_kit.py"""
import base64
import json
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

KIT = Path(__file__).with_name('kit.py')
sys.path.insert(0, str(KIT.parent))
import kit  # noqa: E402


def run(root, *args):
    done = subprocess.run([sys.executable, str(KIT), '--root', str(root), *args], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def png(width, height, orientation=None):
    """A photo-like PNG: noise, so nothing compresses it away. With an EXIF orientation when given."""
    noise = random.Random(1)
    rows = b''.join(b'\0' + bytes(noise.randrange(256) for _ in range(width * 3)) for _ in range(height))
    chunk = lambda tag, data: struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    exif = struct.pack('>2sHIHHHIHHI', b'MM', 42, 8, 1, 0x0112, 3, 1, orientation or 1, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + (chunk(b'eXIf', exif) if orientation else b'')
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / 'a.png').write_bytes(b'\x89PNG' + b'a' * 300)
    (root / 'b.png').write_bytes(b'\x89PNG' + b'b' * 300)
    (root / 'part.css').write_text('.x{background:url(embed:a.png)}', encoding='utf-8')
    (root / 'src.html').write_text(
        '<html><head><style>/*embed:@mockui/board.css*/</style><style>/*embed:part.css*/'
        '.y{background:url(embed:a.png) center/cover}.z{background:url("embed:b.png")}</style></head>'
        '<body><i style="background-image:url(embed:a.png)"></i><img src="embed:b.png">'
        '<script>/*embed:@mockui/board.js*/</script></body></html>', encoding='utf-8')
    said = run(root, 'inline', str(root / 'src.html'), str(root / 'out.html'))
    out = (root / 'out.html').read_text(encoding='utf-8')
    a = base64.b64encode((root / 'a.png').read_bytes()).decode()
    b = base64.b64encode((root / 'b.png').read_bytes()).decode()
    assert 'embed:' not in out, 'an embed was left unresolved'
    assert out.count(a) == 1, 'an image used three times must be embedded once'
    assert out.count('var(--mk-e0)') == 3, 'every use must read the shared property'
    assert out.count(b) == 2, 'one url() and one src: nothing to share'
    assert '.mk-page' in out and 'mk-modes' in out, 'the chrome must come from the skill assets'
    assert out.index('--mk-e0:url(data:') < out.index('</head>')
    assert 'fonts 0, images 1,' in said, 'the weight is reported by part: ' + said
    print('kit.py inline: ok')

    # A font as WOFF holds the same tables, byte for byte.
    tables = {b'glyf': b'g' * 4000 + b'xyz', b'head': bytes(range(54))}
    sfnt, at = struct.pack('>4sHHHH', b'OTTO', 2, 32, 1, 0), 12 + 16 * 2
    for tag in sorted(tables):
        sfnt += struct.pack('>4sIII', tag, 7, at, len(tables[tag]))
        at += (len(tables[tag]) + 3) & ~3
    sfnt += b''.join(tables[tag] + b'\0' * (-len(tables[tag]) % 4) for tag in sorted(tables))
    packed = kit.woff(sfnt)
    assert packed[:8] == b'wOFFOTTO' and struct.unpack('>I', packed[8:12])[0] == len(packed) < len(sfnt)
    for i in range(2):
        tag, offset, size, length, _ = struct.unpack('>4sIIII', packed[44 + 20 * i:64 + 20 * i])
        body = packed[offset:offset + size]
        assert (zlib.decompress(body) if size < length else body) == tables[tag], tag
    (root / 'f.otf').write_bytes(sfnt)
    run(root, 'fonts', 'Face:700=f.otf')
    assert "font-family:'Face';font-weight:700;src:url(data:font/woff;base64," in (
        root / '.claude/mockui/fonts.css').read_text(encoding='utf-8')
    print('kit.py fonts: ok')

    if not shutil.which('cwebp') or not shutil.which('sips'):
        print('kit.py photos: not checked, it needs sips and cwebp')
        sys.exit()
    (root / 'big.png').write_bytes(png(64, 48))
    run(root, 'photos', '32', 'one=big.png')
    photo = root / '.claude/mockui/photos/one.webp'
    assert photo.read_bytes()[8:12] == b'WEBP' and photo.stat().st_size < (root / 'big.png').stat().st_size
    # A photo stored on its side comes out upright: 64 x 48 turned is 48 x 64, then 30 wide.
    (root / 'side.png').write_bytes(png(64, 48, orientation=6))
    assert kit.turned(root / 'side.png') == 90 and kit.turned(root / 'big.png') == 0
    run(root, 'photos', '30', 'up=side.png')
    sides = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(photo.with_name('up.webp'))],
                           capture_output=True, text=True).stdout.split()
    assert sides[-3] == '30' and sides[-1] == '40', sides
    # A source lighter than its copy stays as it is, and replaces the earlier build of that name.
    subprocess.run(['cwebp', '-quiet', '-q', '5', str(root / 'big.png'), '-o', str(root / 'light.webp')], check=True)
    (root / '.claude/mockui/photos/two.jpg').write_bytes(b'an earlier build')
    said = run(root, 'photos', '64', 'two=light.webp')
    kept = root / '.claude/mockui/photos/two.webp'
    assert kept.read_bytes() == (root / 'light.webp').read_bytes(), said
    assert not (root / '.claude/mockui/photos/two.jpg').exists(), 'the earlier build must go'
    stamped = json.loads((root / '.claude/mockui/kit.json').read_text())['pieces']['photos']['sources']
    assert set(stamped) == {'big.png', 'side.png', 'light.webp'}, stamped
    print('kit.py photos: ok')
