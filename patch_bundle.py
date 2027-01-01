# Rebuild the HBC98 prelude inside assets/index.android.bundle from patched runtime chunks.
# The runtime actually executed at boot is the prelude bytecode, not the bundled bootstrap.js asset.
import struct, zipfile, json, hashlib, hbc, bisect, os, sys
from prelude_lib import Prelude

SRC_APK = 'Discord_351.11 - Stable.apk'
OUT_BUNDLE = 'apk_assets/index.android.bundle.fixed'
OUT_INJ = 'apk_assets/injection.fixed.json'

apk = zipfile.ZipFile(SRC_APK)
b = apk.read('assets/index.android.bundle')
apk_inj_name = next(n for n in apk.namelist() if n.startswith('assets/') and n.endswith('/injection.json'))
inj = json.loads(apk.read(apk_inj_name))

# --- HBC tables ---
hdr = dict(zip(hbc.HEADER, struct.unpack_from('<20I', b, 32)))
H = hbc.HBC.__new__(hbc.HBC); H.b = b; H._s = {}; H.h = hdr
table = 128 + hdr['functionCount'] * 12 + hdr['stringKindCount'] * 4 + hdr['identifierCount'] * 4
off = table; off += hdr['stringCount'] * 4; off += hdr['overflowStringCount'] * 8
strStore = off
storageSize = hdr['storageSize'] if 'storageSize' in hdr else struct.unpack_from('<I', b, 60)[0]
storage = b[strStore:strStore + storageSize]
H.strTab = table; H.ovfTab = table + hdr['stringCount'] * 4; H.strStore = strStore
strings = lambda sid: H.string(sid)

# candidate strings: ASCII, len 1..64, not UTF-16 flag, first id wins
cand = {}
for sid in range(hdr['stringCount']):
    entry = struct.unpack_from('<I', b, table + sid * 4)[0]
    if entry & 1:
        continue
    length = entry >> 24
    if length == 0 or length == 255 or length > 64:
        continue
    start = (entry >> 1) & 0x7fffff
    if start + length > storageSize:
        continue
    raw = storage[start:start + length]
    if max(raw) >= 128:
        continue
    if raw not in cand:
        cand[raw] = sid
print('candidate strings', len(cand))

pl = Prelude(b, strings)
old_texts = pl.texts
new_chunks = [
    open('core.fixed.js', encoding='utf-8').read(),
    open('code_b.fixed.js', encoding='utf-8').read(),
]
old_chunks = old_texts[1:]
assert old_texts[0].startswith('(function($vc0,$vc1){')
assert len(new_chunks) == 2

def diff_edits(old, new):
    """Return list of (old_start, old_end, new_bytes) from bytes diff."""
    no, nn = len(old), len(new)
    oi = ni = 0
    edits = []
    while oi < no or ni < nn:
        if oi < no and ni < nn and old[oi] == new[ni]:
            lo, hi = 0, min(no - oi, nn - ni)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if old[oi:oi + mid] == new[ni:ni + mid]:
                    lo = mid
                else:
                    hi = mid - 1
            oi += lo; ni += lo
            if oi >= no and ni >= nn:
                break
        if oi < no and ni < nn and old[oi] == new[ni]:
            continue
        # mismatch: align from the end of both remaining tails
        lo, hi = 0, min(no - oi, nn - ni)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if old[no - mid:no] == new[nn - mid:nn]:
                lo = mid
            else:
                hi = mid - 1
        suffix = lo
        oe = no - suffix
        ne = nn - suffix
        if oe == oi and ne == ni:
            raise Exception('diff made no progress')
        edits.append((oi, oe, new[ni:ne]))
        oi = oe; ni = ne
    # verify
    rebuilt = bytearray()
    p = 0
    for s, e, nb in edits:
        rebuilt += old[p:s] + nb
        p = e
    rebuilt += old[p:]
    assert bytes(rebuilt) == new, 'diff reconstruction mismatch'
    return edits

def tile_window(win, cand):
    n = len(win)
    cost = [1 << 30] * (n + 1)
    nlen = [0] * n
    nid = [-1] * n
    cost[n] = 0
    for i in range(n - 1, -1, -1):
        best = 1 << 30; bl = 0; bi = -1
        maxL = min(64, n - i)
        for L in range(1, maxL + 1):
            sid = cand.get(win[i:i + L])
            if sid is not None:
                c = (9 if sid < 65536 else 11) + cost[i + L]
                if c < best:
                    best = c; bl = L; bi = sid
        if bi < 0:
            raise Exception('untileable byte at %d: %r' % (i, win[i:i + 8]))
        cost[i] = best; nlen[i] = bl; nid[i] = bi
    ids = []
    pos = 0
    while pos < n:
        ids.append(nid[pos]); pos += nlen[pos]
    assert pos == n
    return ids

def retile(old_parts, new_text):
    old_text = ''.join(strings(sid) for sid in old_parts)
    old_b = old_text.encode('ascii')
    new_b = new_text.encode('ascii')
    # piece boundaries in old bytes
    bounds = [0]
    for sid in old_parts:
        bounds.append(bounds[-1] + len(strings(sid).encode('ascii')))
    assert bounds[-1] == len(old_b)
    edits = diff_edits(old_b, new_b)
    print('  edits', len(edits))
    # cumulative delta for map_pos
    deltas = [(s, e, len(nb) - (e - s)) for s, e, nb in edits]
    def map_pos(p, before_insert=False):
        d = 0
        for s, e, dl in deltas:
            if e < p or (e == p and not (s == e and before_insert)):
                d += dl
            else:
                break
        return p + d
    spans = []
    for s, e, nb in edits:
        # pieces overlapping [s, e): piece i has [bounds[i], bounds[i+1])
        pi0 = bisect.bisect_right(bounds, s) - 1
        if pi0 == len(old_parts): pi0 -= 1
        pi1 = bisect.bisect_right(bounds, e - 1) - 1
        if e == s:  # pure insertion at s: re-tile the piece that starts at/contains s
            pi0 = bisect.bisect_right(bounds, s) - 1
            if pi0 < 0: pi0 = 0
            if pi0 >= len(old_parts): pi0 = len(old_parts) - 1
            pi1 = pi0
        if pi1 < pi0: pi1 = pi0
        if spans and pi0 <= spans[-1][1] + 1:
            spans[-1] = (spans[-1][0], max(spans[-1][1], pi1))
        else:
            spans.append((pi0, pi1))
    out = []
    prev = 0
    for a, c in spans:
        out.extend(old_parts[prev:a])
        o0 = bounds[a]; o1 = bounds[c + 1]
        n0 = map_pos(o0, True); n1 = map_pos(o1)
        win = new_b[n0:n1]
        ids = tile_window(win, cand)
        out.extend(ids)
        prev = c + 1
    out.extend(old_parts[prev:])
    # verify tiling
    got = b''.join(strings(sid).encode('ascii') for sid in out)
    if got != new_b:
        k = 0
        while k < len(got) and k < len(new_b) and got[k] == new_b[k]:
            k += 1
        print('  TILE MISMATCH at', k, 'got len', len(got), 'want', len(new_b))
        print('  got :', got[max(0, k - 60):k + 120])
        print('  want:', new_b[max(0, k - 60):k + 120])
    assert got == new_b
    return out

seg_flat = lambda s: [sid for blk in pl.segments[s] for sid in blk]
# Segment 0 is the boot prelude itself (the code that builds `settings` and calls core/B).
# It embeds its own copy of the settings JSON, so the new default key must be added there too.
prelude_anchor = '\\"badgesGamesAtOnce\\":2'
assert old_texts[0].count(prelude_anchor) == 1, old_texts[0].count(prelude_anchor)
new_prelude_text = old_texts[0].replace(
    prelude_anchor,
    '\\"badgesGamesAtOnce\\":2,\\"badgesPermanent\\":false',
).replace('__venusPatches', '__tancryptPatches')
print('retile segment 0 old len', len(old_texts[0]), 'new len', len(new_prelude_text))
old_parts0 = seg_flat(0)
parts0 = retile(old_parts0, new_prelude_text)
print('  pieces', len(old_parts0), '->', len(parts0))
new_segments = [[parts0]]
for idx in range(2):
    print('retile segment', idx + 1, 'old len', len(old_chunks[idx]), 'new len', len(new_chunks[idx]))
    old_parts = seg_flat(idx + 1)
    parts = retile(old_parts, new_chunks[idx])
    print('  pieces', len(old_parts), '->', len(parts))
    new_segments.append([parts])

new_prelude, jmp_pos, handler_pos = pl.build_bytes(new_segments)
# verify rebuilt prelude reproduces original when given original segments (sanity)
chk, chk_j, chk_h = pl.build_bytes(pl.segments)
assert chk == b[pl.co:pl.co + pl.pre], 'build_bytes regression'
print('new prelude size', len(new_prelude), 'was', pl.pre)

co = pl.co
orig_global = b[co + pl.pre: co + pl.pre + pl.orig]
head = b[:co]
old_nh = (((struct.unpack_from('<I', b, 132)[0] >> 14) & 255) << 24) | (struct.unpack_from('<I', b, 128)[0] & 0x1ffffff)
hdr40 = bytearray(b[old_nh:old_nh + 40])
out = bytearray()
out += head
out += new_prelude
out += orig_global
while len(out) % 4:
    out += b'\x00'
new_nh = len(out)
struct.pack_into('<I', hdr40, 0, co)
struct.pack_into('<I', hdr40, 12, len(new_prelude) + pl.orig)
out += hdr40
out += struct.pack('<IIII', 1, 0, jmp_pos, handler_pos)
assert len(out) % 4 == 0
final_len = len(out) + 20
# main HBC fileLength field at offset 32
struct.pack_into('<I', out, 32, final_len)
# small header pointer at 128
struct.pack_into('<I', out, 128, new_nh & 0xffffff)
struct.pack_into('<I', out, 132, ((new_nh >> 24) & 0xff) << 14)
# Dead atom left in the old string pool: same-length swap keeps table offsets intact.
_vc = out.count(b'Venus')
if _vc:
    out = out.replace(b'Venus', b'Tancr')
    print('scrubbed dead string pool atoms', _vc)
out += hashlib.sha1(out).digest()
assert len(out) == final_len
print('new bundle', len(out), 'was', len(b), 'newHeader', new_nh, 'tail', out[new_nh:new_nh + 56].hex())

with open(OUT_BUNDLE, 'wb') as f:
    f.write(out)
new_inj = dict(inj)
new_inj['prefixSize'] = len(new_prelude)
new_inj['codeOffset'] = co
new_inj['originalCodeSize'] = pl.orig
with open(OUT_INJ, 'w', encoding='utf-8') as f:
    json.dump(new_inj, f, separators=(',', ':'))
print('injection', new_inj)

# verify new prelude text
new_texts = [
    ''.join(strings(sid) for sid in new_segments[0][0]),
    ''.join(strings(sid) for sid in new_segments[1][0]),
    ''.join(strings(sid) for sid in new_segments[2][0]),
]
assert new_texts[0] == new_prelude_text
assert 'badgesPermanent' in new_texts[0]
assert new_texts[1] == new_chunks[0]
assert new_texts[2] == new_chunks[1]
assert 'tancrypt' in new_texts[1] and "'tancrypt'" in new_texts[1]
for _seg in new_texts:
    assert 'venus' not in _seg.lower(), 'leftover venus in prelude segment'
print('new prelude branding check:'
      ' seg1 tancrypt', new_texts[1].count('tancrypt'),
      '| seg2 tancrypt', new_texts[2].count('tancrypt'),
      '| venus total', sum(t.lower().count('venus') for t in new_texts))
