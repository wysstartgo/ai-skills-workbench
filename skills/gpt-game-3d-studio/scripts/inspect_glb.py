"""Read GLB 2.0 metadata without decoding assets or calling a service."""
import argparse
import json
from pathlib import Path
import struct
import sys


def inspect(path):
    size = path.stat().st_size
    with path.open('rb') as stream:
        magic, version, length, n, kind = struct.unpack('<4sIII4s', stream.read(20))
        if (magic, version, kind) != (b'glTF', 2, b'JSON') or length != size:
            raise ValueError('Invalid GLB 2.0 header or file length')
        if not n or n % 4 or n > size - 20:
            raise ValueError('Invalid JSON chunk length')
        doc = json.loads(stream.read(n))
    if doc['asset']['version'] != '2.0':
        raise ValueError('Expected glTF 2.0')
    primitives = [p for m in doc.get('meshes', []) for p in m['primitives']]
    triangles = 0
    for p in primitives:
        index = p['indices'] if 'indices' in p else p['attributes']['POSITION']
        count = doc['accessors'][index]['count']
        mode = p.get('mode', 4)
        triangles += count // 3 if mode == 4 else max(0, count - 2) if mode in (5, 6) else 0
    joints = [len(s['joints']) for s in doc.get('skins', [])]
    clips = [{'name': a.get('name'), 'channels': len(a['channels'])}
             for a in doc.get('animations', [])]
    warnings = []
    if not primitives:
        warnings.append('No mesh primitives')
    if joints and not clips:
        warnings.append('Skin without embedded clips. Check external or procedural motion.')
    external = sum(1 for k in ('buffers', 'images') for item in doc.get(k, [])
                   if item.get('uri') and not item['uri'].startswith('data:'))
    if external:
        warnings.append('Check packaging of external buffers or images.')
    return dict(file=path.name, bytes=size, meshes=len(doc.get('meshes', [])),
                mesh_triangles_before_instancing=triangles,
                materials=len(doc.get('materials', [])), images=len(doc.get('images', [])),
                joints_per_skin=joints, clips=clips, external_resources=external,
                required_extensions=doc.get('extensionsRequired', []), warnings=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    parser.add_argument('--require-animated', action='store_true',
                        help='Require a skinned model with an embedded animation channel')
    args = parser.parse_args()
    failed = False
    for path in args.files:
        try:
            result = inspect(path)
            if args.require_animated and not (result['meshes'] and any(result['joints_per_skin'])
                                              and any(a['channels'] for a in result['clips'])):
                result['warnings'].append('Expected mesh, skin and embedded motion together')
                failed = True
            print(json.dumps(result, ensure_ascii=False))
        except (OSError, ValueError, struct.error, IndexError, KeyError, TypeError, AttributeError) as error:
            print(f'{path.name}: {error}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
