"""Prepare portable paths in our Blender 5.3 / FBX 7400 exports and remove
the Blender File field in PNG metadata. All work is staged outside outputs.
Run portable_proof.py in Blender before using the --install option.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import sys
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK / 'deps'))
import zstandard as zstd

ROOT = WORK.parent
OUT = ROOT / 'outputs'
STAGE = WORK / 'portableClean'
SAVE = WORK / 'originalMetadata'
MANIFEST = STAGE / 'changes.json'
PROOF = STAGE / 'checked.json'
HOME = re.compile(rb'[A-Za-z]:[\\/]Users[\\/]')
U32 = struct.Struct('<I')
NODE = struct.Struct('<IIIB')


def digest(f):
    with f.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def relative(text, source, blender):
    path = text.decode('utf8').replace('\\', '/')
    if path.endswith('/Documents'):
        assert blender
        return b'//'
    match = re.search(r'/(outputs|work)/(.+)$', path)
    if not match:
        raise ValueError(f'Unknown file location in {source.name}')
    category, suffix = match.groups()
    target = ROOT / category / suffix
    assert target.resolve().is_relative_to(ROOT)
    if category == 'outputs':
        assert target.is_file(), target.name
    else:
        # Only weak append provenance or packed maps may refer to build folders.
        assert suffix.startswith(('studio/Flight16_Stack/Coast/', 'starbase/revstages/', 'tower/stages/'))
    new = Path(os.path.relpath(target, source.parent)).as_posix()
    return (('//' if blender else '') + new).encode('utf8')


def blend(source, dest):
    """Keep every non-path byte at its original offset, including all packed assets."""
    dec = zstd.ZstdDecompressor()
    enc = zstd.ZstdCompressor(level=5)
    with source.open('rb') as file:
        file.seek(-9, 2)
        footer = file.read(9)
        n, flag, magic = struct.unpack('<IBI', footer)
        assert not flag and magic == 0x8f92eab1
        file.seek(-(17 + 8 * n), 2)
        header = file.read(8)
        assert struct.unpack('<II', header) == (0x184d2a5e, 8 * n + 9)
        chunks = list(struct.iter_unpack('<II', file.read(8 * n)))
        assert sum(c for c, _ in chunks) == source.stat().st_size - 17 - n * 8
        file.seek(0)
        data = bytearray()
        for c, size in chunks:
            block = dec.decompress(file.read(c), max_output_size=size)
            assert len(block) == size
            data.extend(block)
        assert data.startswith(b'BLENDER') and b'0503' in data[:20]
        changes = []
        for m in HOME.finditer(data):
            start = m.start()
            end = data.index(0, start, start + 1024)
            new = relative(data[start:end], source, True)
            assert len(new) <= end - start and (not changes or start > changes[-1][1])
            changes.append((start, end, new))
        if not changes:
            return 0
        for start, end, new in changes:
            data[start:end] = new.ljust(end - start, b'\0')
        assert not HOME.search(data)
        pos = 0
        frames = []
        file.seek(0)
        with dest.open('wb') as output:
            for c, size in chunks:
                block = file.read(c)
                expected = memoryview(data)[pos:pos + size]
                if dec.decompress(block, max_output_size=size) != expected:
                    block = enc.compress(expected)
                    assert dec.decompress(block, max_output_size=size) == expected
                output.write(block)
                frames.append(struct.pack('<II', len(block), size))
                pos += size
            assert pos == len(data)
            output.write(header)
            output.writelines(frames)
            output.write(footer)
        return len(changes)


def fbx(source, dest):
    """Rewrite affected string properties and the resulting record lengths only."""
    original = source.read_bytes()
    if not HOME.search(original):
        return 0
    assert original.startswith(b'Kaydara FBX Binary')
    assert U32.unpack_from(original, 23)[0] == U32.unpack_from(original, -140)[0] == 7400
    result = bytearray(original[:27])
    count = 0

    def visit(i):
        nonlocal count
        start = len(result)
        end, props, length, name_length = NODE.unpack_from(original, i)
        i += NODE.size + name_length
        result.extend(original[i - NODE.size - name_length:i])
        if end == 0:
            assert props == length == name_length == 0
            return i
        assert i + length <= end <= len(original)
        block = bytearray(original[i:i + length])
        if b'Users' in block:
            for match in reversed(list(HOME.finditer(block))):
                k = match.start()
                assert k >= 5 and block[k - 5] == ord('S')
                size = U32.unpack_from(block, k - 4)[0]
                assert k + size <= len(block)
                new = relative(block[k:k + size], source, False)
                block[k - 4:k + size] = U32.pack(len(new)) + new
                count += 1
        result.extend(block)
        i += length
        while i < end:
            i = visit(i)
        assert i == end
        struct.pack_into('<III', result, start, len(result), props, len(block))
        return end

    i = 27
    while U32.unpack_from(original, i)[0]:
        i = visit(i)
    i = visit(i)
    assert original[i + 20:-140] == bytes(16 - (i + 20) % 16)
    result.extend(original[i:i + 20])
    result.extend(bytes(16 - len(result) % 16))
    result.extend(original[-140:])
    assert not HOME.search(result)
    dest.write_bytes(result)
    return count


def render_header(source, dest):
    """Drop only absolute File text records. Preserve the original IDAT stream."""
    data = source.read_bytes()
    if not HOME.search(data):
        return 0
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    result = bytearray(data[:8])
    i = 8
    removed = 0
    while i < len(data):
        n = int.from_bytes(data[i:i + 4], 'big')
        chunk = data[i:i + n + 12]
        assert len(chunk) == n + 12
        if chunk[4:13] == b'tEXtFile\0' and HOME.search(chunk[13:-4]):
            removed += 1
        else:
            result.extend(chunk)
        i += n + 12
    assert not HOME.search(result)
    if removed:
        dest.write_bytes(result)
    return removed


def entry(f, staged, count):
    return dict(file=f.relative_to(OUT).as_posix(), paths=count,
                before=digest(f), after=digest(staged),
                oldSize=f.stat().st_size, newSize=staged.stat().st_size)


def registers(changes):
    """Propagate checksums to validation registers, including nested reports."""
    reports = sorted(f for f in OUT.rglob('*') if f.suffix in ('.json', '.md', '.csv')
                     and f.name != 'File_index.csv')
    pending = list(changes)
    modified = {}
    for _ in range(5):
        updated = []
        for f in reports:
            new = STAGE / f.relative_to(OUT)
            data = (new if f in modified else f).read_bytes()
            old = data
            for row in pending:
                key = row['before'].encode()
                if key not in data:
                    continue
                if f.suffix == '.json':
                    size = str(row['oldSize']).encode()
                    pattern = rb'("(?:bytes|size)"\s*:\s*)' + size + rb'(?=\s*[,}])'
                    data = re.sub(pattern, lambda m: m[1] + str(row['newSize']).encode(), data)
                data = data.replace(key, row['after'].encode())
            if data != old:
                if f.suffix == '.json':
                    json.loads(data.decode('utf-8-sig'))
                new.parent.mkdir(exist_ok=True, parents=True)
                new.write_bytes(data)
                changed = entry(f, new, 0)
                modified[f] = changed
                updated.append(dict(changed, before=hashlib.sha256(old).hexdigest(), oldSize=len(old)))
        pending = updated
        if not pending:
            changes.extend(modified.values())
            return
    raise ValueError('Circular validation registers')


def stage():
    STAGE.mkdir(parents=True, exist_ok=True)
    changes = []
    handlers = {'.fbx': fbx, '.blend': blend, '.png': render_header}
    for f in sorted(OUT.rglob('*')):
        if f.suffix not in handlers:
            continue
        new = STAGE / f.relative_to(OUT)
        new.parent.mkdir(exist_ok=True, parents=True)
        count = handlers[f.suffix](f, new)
        if count:
            changes.append(entry(f, new, count))
            if f.suffix != '.png':
                print(f.name, count, flush=True)
        elif f.parent.name == 'Textures':
            shutil.copyfile(f, new)
    registers(changes)
    print('Changed files', Counter(Path(row['file']).suffix for row in changes))
    MANIFEST.write_text(json.dumps(changes, indent=2), encoding='utf8')


def install():
    assert json.loads(PROOF.read_text('utf8'))['verified'] == digest(MANIFEST)
    rows = json.loads(MANIFEST.read_text('utf8'))
    for row in rows:
        rel = row['file']
        assert (OUT / rel).resolve().is_relative_to(OUT)
        assert digest(OUT / rel) == row['before'] and digest(STAGE / rel) == row['after']
        saved = SAVE / rel
        saved.parent.mkdir(exist_ok=True, parents=True)
        if not saved.exists():
            shutil.copy2(OUT / rel, saved)
        assert digest(saved) == row['before']
    for row in rows:
        rel = row['file']
        assert digest(OUT / rel) == row['before']
        temp = (OUT / rel).with_suffix('.portable.tmp')
        assert not temp.exists()
        shutil.copyfile(STAGE / rel, temp)
        assert digest(temp) == row['after']
        os.replace(temp, OUT / rel)
    print('Installed verified portable assets and updated registers', len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', action='store_true')
    if not __debug__:
        raise RuntimeError('Checks must stay enabled')
    if parser.parse_args().install:
        install()
    else:
        stage()
