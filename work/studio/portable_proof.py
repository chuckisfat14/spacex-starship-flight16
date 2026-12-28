"""Compare the original and staged models using Blender's actual file readers.
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python portable_proof.py
"""
from pathlib import Path
import hashlib
import json
import re
import struct
import bpy
import numpy as np
from io_scene_fbx import parse_fbx

WORK = Path(__file__).resolve().parents[1]
OUT = WORK.parent / 'outputs'
STAGE = WORK / 'portableClean'
MANIFEST = STAGE / 'changes.json'
PROOF = STAGE / 'checked.json'


def digest(f):
    with f.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def fbx_signature(f, staged):
    """Check all FBX nodes, variable length properties and decompressed arrays."""
    root, version = parse_fbx.parse(str(f))
    sha = hashlib.sha256()

    def add(b):
        sha.update(struct.pack('<Q', len(b)))
        sha.update(b)

    def compare(node):
        add(node.id)
        add(node.props_type)
        for prop in node.props:
            if isinstance(prop, bytes):
                if re.match(rb'[a-zA-Z]:[\\/]Users[\\/]', prop):
                    assert not staged
                    prop = prop.replace(b'\\', b'/').rsplit(b'/', 1)[-1]
                elif prop.lower().endswith((b'.png', b'.blend')):
                    if staged and prop.lower().endswith(b'.png') and node.id.lower() in (
                            b'filename', b'relativefilename'):
                        assert (f.parent / prop.decode()).is_file(), (f.name, prop)
                    prop = prop.replace(b'\\', b'/').rsplit(b'/', 1)[-1]
                add(prop)
            elif hasattr(prop, 'tobytes'):
                add(prop.tobytes())
            else:
                add(repr(prop).encode())
        add(struct.pack('<I', len(node.elems)))
        for child in node.elems:
            compare(child)
    compare(root)
    return version, sha.hexdigest()


def snapshot(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if f.suffix == '.blend':
        loaded = bpy.ops.wm.open_mainfile(filepath=str(f), load_ui=False, use_scripts=False)
    else:
        loaded = bpy.ops.wm.fbx_import(filepath=str(f), use_anim=False)
    assert 'FINISHED' in loaded and bpy.data.meshes and not bpy.data.libraries
    geom = hashlib.sha256()
    counts = [0, 0, 0, 0]
    for mesh in sorted(bpy.data.meshes, key=lambda m: m.name):
        geom.update(mesh.name.encode())
        counts[0] += len(mesh.vertices)
        counts[1] += len(mesh.polygons)
        counts[2] += len(mesh.loops) - 2 * len(mesh.polygons)
        counts[3] += len(mesh.uv_layers)
        for collection, field, dtype, width in [
            (mesh.vertices, 'co', np.float32, 3), (mesh.loops, 'vertex_index', np.int32, 1),
            (mesh.polygons, 'loop_start', np.int32, 1), (mesh.polygons, 'material_index', np.int32, 1),
            *((layer.uv, 'vector', np.float32, 2) for layer in mesh.uv_layers)
        ]:
            buf = np.empty(len(collection) * width, dtype=dtype)
            collection.foreach_get(field, buf)
            geom.update(buf)
    objects = hashlib.sha256()
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        row = (o.name, o.type, o.parent.name if o.parent else None,
               o.data.name if o.data else None, tuple(round(v, 6) for r in o.matrix_world for v in r))
        objects.update(repr(row).encode())
    maps = []
    for img in bpy.data.images:
        if img.source != 'FILE':
            continue
        packed = sorted(hashlib.sha256(v.packed_file.data).hexdigest() for v in img.packed_files)
        assert packed or Path(bpy.path.abspath(img.filepath)).is_file(), (f.name, img.name)
        maps.append([img.name, list(img.size), packed])
    return dict(objects=len(bpy.data.objects), meshes=len(bpy.data.meshes),
                counts=counts, packed=sum(len(m[-1]) for m in maps),
                materials=sorted(m.name for m in bpy.data.materials),
                maps=sorted(maps), geometry=geom.hexdigest(), transforms=objects.hexdigest())


def main():
    if not __debug__:
        raise RuntimeError('Checks must stay enabled')
    checked = {}
    rows = json.loads(MANIFEST.read_text('utf8'))
    for row in rows:
        rel = row['file']
        before, after = OUT / rel, STAGE / rel
        assert digest(before) == row['before'] and digest(after) == row['after']
        if before.suffix not in ('.fbx', '.blend'):
            continue
        if before.suffix == '.fbx':
            assert fbx_signature(before, False) == fbx_signature(after, True), rel
        a, b = snapshot(before), snapshot(after)
        differences = [k for k in a if a[k] != b[k]]
        if differences:
            for k in differences:
                print(k, str(a[k])[:150], str(b[k])[:150], flush=True)
            raise RuntimeError(f'{rel} changed fields {differences}')
        checked[rel] = {k: v for k, v in a.items() if k not in ('materials', 'maps')}
        print('MATCH', rel, a['objects'], 'objects', a['counts'][2], 'tris', a['packed'], 'packed', flush=True)
    PROOF.write_text(json.dumps(dict(verified=digest(MANIFEST), models=checked), indent=2), encoding='utf8')
    print('Verified', len(checked), 'models with Blender', bpy.app.version_string, flush=True)


if __name__ == '__main__':
    main()
