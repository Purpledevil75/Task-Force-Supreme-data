#!/usr/bin/env python3
"""Packs the per-port inner-harbour water (harbour/<LOCODE>.json) into one binary file the app ships with and reads offline.
  pack_harbour.py harbour_dir out.bin
Layout (little-endian): b'TFSH', u32 version (1), u32 index length, index JSON (utf-8):
  {"updated": "YYYY-MM-DD", "ports": {LOCODE: {"b": [w,s,e,n], "o": offset, "n": length}}}
then the port blobs, offsets from the end of the index. A blob is a stream of unsigned LEB128 varints:
  polygon count; per polygon: kind (0 river/open water, 1 dock/basin/harbour/lock, 2 lake), ring count;
  per ring: point count, then lon/lat as zig-zag deltas of round(deg * 1e5), the first point relative to the box's
  south-west corner; then lock count and the locks the same way; then land ring count and the rings (detailed OSM land near the port). (c) OpenStreetMap contributors, ODbL 1.0."""
import sys, os, json, struct, datetime

KIND = {'river': 0, 'canal': 0, 'water': 0, 'dock': 1, 'harbour': 1, 'basin': 1, 'lock': 1, 'lake': 2}

def uv(b, n):
    while n >= 0x80: b.append((n & 0x7f) | 0x80); n >>= 7
    b.append(n)
def zz(b, n): uv(b, (n << 1) if n >= 0 else ((-n) << 1) - 1)

def blob(d):
    b = bytearray(); x0 = round(d['b'][0] * 1e5); y0 = round(d['b'][1] * 1e5)
    uv(b, len(d['w']))
    for g in d['w']:
        uv(b, KIND.get(g['k'], 0)); uv(b, len(g['r']))
        for r in g['r']:
            n = len(r) // 2; uv(b, n); px, py = x0, y0
            for i in range(n):
                x = round(r[2 * i] * 1e5); y = round(r[2 * i + 1] * 1e5); zz(b, x - px); zz(b, y - py); px, py = x, y
    L = d.get('l') or []; uv(b, len(L)); px, py = x0, y0
    for x, y in L:
        x = round(x * 1e5); y = round(y * 1e5); zz(b, x - px); zz(b, y - py); px, py = x, y
    # detailed land near the port (coast.py; rings, even-odd), after the locks: readers of the first layout stop before it
    G = (d.get('land') or []) if os.environ.get('HB_LAND') == '1' else []; uv(b, len(G))   # the world coastline (coast_world.py) replaced it
    for r in G:
        n = len(r) // 2; uv(b, n); px, py = x0, y0
        for i in range(n):
            x = round(r[2 * i] * 1e5); y = round(r[2 * i + 1] * 1e5); zz(b, x - px); zz(b, y - py); px, py = x, y
    return bytes(b)

def main(src, out):
    index, body = {}, bytearray()
    for fn in sorted(os.listdir(src)):
        if not fn.endswith('.json') or fn == 'index.json': continue
        d = json.load(open(os.path.join(src, fn)))
        bl = blob(d); index[d['c']] = {'b': d['b'], 'o': len(body), 'n': len(bl)}; body += bl
        if d.get('land') and os.environ.get('HB_LAND') == '1': index[d['c']]['g'] = d.get('landPad', 0.08)   # the land reaches this far beyond the box
    ix = json.dumps({'updated': datetime.date.today().isoformat(), 'ports': index}, separators=(',', ':')).encode()
    with open(out, 'wb') as f:
        f.write(b'TFSH'); f.write(struct.pack('<II', 1, len(ix))); f.write(ix); f.write(body)
    print('packed', len(index), 'ports,', os.path.getsize(out), 'bytes')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
