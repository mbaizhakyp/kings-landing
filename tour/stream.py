"""Reversible spatial partition of the release mesh for static hosting."""
from collections import defaultdict
from hashlib import sha256
from struct import unpack_from
from zlib import compress, decompress


def split_mesh(source, model, folder):
    raw = decompress(source.read_bytes())
    assert len(raw) == model["raw"]
    (vertices, faces, matrices), (quick, middle, end) = model["streams"]
    groups = defaultdict(list)
    groups["overview"].extend([(0, vertices), (quick, end)])
    groups["common"].append((matrices, quick))
    rows = {row[0]: row for row in model["draw"]}
    ordered = sorted(rows.values())
    for i, row in enumerate(ordered):
        vo, nv, io, offset, count, *_, origin, span, near, far, cat, speed, reach = row
        # A shared instance library has no single geographic address.
        key = "common"
        if count == 1:
            matrix = unpack_from('<12f', raw, offset)
            center = [a+b/2 for a, b in zip(origin, span)] + [1]
            x, y = (sum(a*b for a, b in zip(matrix[j:j+4], center)) for j in (0, 4))
            key = (int(x//640), int(y//640))
        nv_start, ni_start = (ordered[i+1][0], ordered[i+1][2]) if i+1 < len(ordered) else (faces, matrices)
        groups[key].extend([(vo, nv_start), (io, ni_start)])
    regions = sorted(r for ranges in groups.values() for r in ranges)
    assert regions[0][0] == 0 and regions[-1][1] == end
    assert all(a < b and b == c for (a, b), (c, _) in zip(regions, regions[1:]))
    manifest = []
    for key, ranges in groups.items():
        spans = []
        for a, b in sorted(ranges):
            if spans and spans[-1][1] == a:
                spans[-1][1] = b
            else:
                spans.append([a, b])
        while spans:
            parts, size = [], 0
            while spans and size < 6*1024**2:
                a, b = spans.pop(0)
                stop = min(b, a+6*1024**2-size)
                parts.append([a, stop-a])
                size += stop-a
                if stop < b:
                    spans.insert(0, [stop, b])
            data = compress(b''.join(raw[a:a+n] for a,n in parts), 6)
            name = 'city-' + sha256(data).hexdigest()[:16] + '.bin'
            (folder/name).write_bytes(data)
            manifest.append([key, name, parts, len(data)])
    return manifest
