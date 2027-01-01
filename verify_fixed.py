# Verify the rebuilt APK: zip integrity, entry-equality with original, v2 signature + digest, alignment.
import sys, struct, zlib, hashlib, zipfile
sys.path.insert(0, 'vendor')
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography import x509

SRC = 'Discord_351.11 - Stable.apk'
DST = 'Discord_351.11 - Stable.fixed.apk'
a = zipfile.ZipFile(SRC)
b = zipfile.ZipFile(DST)
print('testzip dst:', b.testzip())
na = {i.filename: i for i in a.infolist()}
nb = {i.filename: i for i in b.infolist()}
dropped = set(na) - set(nb)
added = set(nb) - set(na)
print('dropped:', len(dropped), 'entries; added:', len(added), 'entries')
diff = []
for name in na:
    if name in dropped: continue
    da = a.read(name)
    db = b.read(name)
    if da != db: diff.append((name, len(da), len(db)))
print('content diffs:', len(diff))
import glob as _glob, os as _os
old_prefix = next(n[:-len('bootstrap.js')] for n in na if n.startswith('assets/') and n.endswith('/bootstrap.js'))
expected_dropped = {n for n in na if n.startswith(old_prefix)} | {'META-INF/MANIFEST.MF', 'META-INF/PUBLIC.SF', 'META-INF/PUBLIC.RSA'}
expected_added = {'assets/tancrypt/injection.json', 'assets/tancrypt/bootstrap.js'} | {
    'assets/tancrypt/i18n/' + _os.path.basename(p) for p in _glob.glob('tancrypt/i18n_fixed/*.json')}
expected = {'assets/index.android.bundle'} | {
    _os.path.basename(p) for p in _glob.glob('dex_fixed/classes*.dex')}
got = {d[0] for d in diff}
ok = True
def check(cond, label):
    global ok
    print(('OK  ' if cond else 'FAIL'), label)
    if not cond:
        ok = False
check(got == expected, 'content diff set matches expected (%d)' % len(expected))
check(dropped == expected_dropped, 'old runtime assets dropped (%d)' % len(expected_dropped))
check(added == expected_added, 'tancrypt assets added (%d)' % len(expected_added))
if got != expected:
    print('  unexpected:', sorted(got - expected))
    print('  missing:', sorted(expected - got))

raw = open(DST, 'rb').read()
eocd = raw.rfind(b'PK\x05\x06')
sig, d1, d2, nd, nt, cdsz, cdoff, clen = struct.unpack_from('<4sHHHHIIH', raw, eocd)
print('eocd entries', nt, 'cd', cdsz, cdoff, 'end ok', eocd + 22 + clen == len(raw))
print('cd end == eocd:', cdoff + cdsz == eocd)
magic = raw[cdoff-16:cdoff]
print('magic ok:', magic == b'APK Sig Block 42')
size_tail = struct.unpack_from('<Q', raw, cdoff - 24)[0]
sb = cdoff - (size_tail + 8)
size_head = struct.unpack_from('<Q', raw, sb)[0]
print('block start/end', sb, cdoff, 'head/tail', size_head, size_tail, 'head==tail', size_head == size_tail)
print('entries end == block start:', sb == cdoff - (size_tail + 8))
# parse pairs
p = sb + 8
end = cdoff - 24
pairs = {}
while p < end:
    ln, pid = struct.unpack_from('<QI', raw, p)
    val = raw[p+12:p+8+ln]
    pairs[pid] = val
    print('pair', hex(pid), 'len', len(val))
    p += 8 + ln
v2 = pairs[0x7109871a]
def get_lp(buf, off):
    l = struct.unpack_from('<I', buf, off)[0]
    return buf[off+4:off+4+l], off+4+l
signers, _ = get_lp(v2, 0)
signer, _ = get_lp(signers, 0)
signed_data, off = get_lp(signer, 0)
signatures, off = get_lp(signer, off)
pubkey = signer[off+4:off+4+struct.unpack_from('<I', signer, off)[0]]
sig_entry, _ = get_lp(signatures, 0)
sig_algo, sig_len = struct.unpack_from('<II', sig_entry, 0)
sig_bytes = sig_entry[8:8+sig_len]
print('algo', hex(sig_algo), 'sig len', len(sig_bytes))
pk = serialization.load_der_public_key(pubkey)
pk.verify(sig_bytes, signed_data, padding.PKCS1v15(), hashes.SHA256())
print('RSA signature over signed_data: OK')
digests, off = get_lp(signed_data, 0)
certs, off = get_lp(signed_data, off)
attrs, off = get_lp(signed_data, off)
d_entry, _ = get_lp(digests, 0)
d_algo, d_len = struct.unpack_from('<II', d_entry, 0)
digest = d_entry[8:8+d_len]
print('digest algo', hex(d_algo), 'len', d_len, 'expect sha256 32')
c_entry, _ = get_lp(certs, 0)
cert = x509.load_der_x509_certificate(c_entry)
cert_pub = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
print('cert pubkey matches:', cert_pub == pubkey, 'cert CN:', cert.subject.get_attributes_for_oid(x509.NameOID.COMMON_NAME)[0].value)
# chunked digest
def chunked(sections):
    cds = b''
    cnt = 0
    for sec in sections:
        mv = memoryview(sec)
        o = 0
        while o < len(mv):
            ch = mv[o:o+1048576]
            h = hashlib.sha256(); h.update(b'\xa5'); h.update(struct.pack('<I', len(ch))); h.update(ch)
            cds += h.digest(); cnt += 1; o += len(ch)
    h = hashlib.sha256(); h.update(b'\x5a'); h.update(struct.pack('<I', cnt)); h.update(cds)
    return h.digest()
# entries = raw[0:sb] (signing block starts at sb)
# central dir = raw[cdoff:cdoff+cdsz]
# eocd with cd offset replaced by sb
eocd_mod = bytearray(raw[eocd:eocd+22+clen]); struct.pack_into('<I', eocd_mod, 16, sb)
calc = chunked([raw[:sb], raw[cdoff:cdoff+cdsz], bytes(eocd_mod)])
print('content digest match:', calc == digest)
if calc != digest: print(calc.hex(), digest.hex())
# check alignment of stored .so and resources.arsc
import re
bad = 0
for info in b.infolist():
    if info.compress_type == 0 and (info.filename.endswith('.so') or info.filename == 'resources.arsc'):
        lo = info.header_offset
        nlen, elen = struct.unpack_from('<HH', raw, lo + 26)
        d = lo + 30 + nlen + elen
        if d % 16384: bad += 1; print('misaligned', info.filename, d % 16384)
print('misaligned stored entries:', bad)
# bootstrap patched content check
check(b.read('assets/tancrypt/bootstrap.js') == open('tancrypt/bootstrap.fixed.js','rb').read(), 'bootstrap matches patched file')
check(b.read('assets/index.android.bundle') == open('apk_assets/index.android.bundle.fixed','rb').read(), 'bundle matches patched file')
check(b.read('assets/tancrypt/injection.json') == open('apk_assets/injection.fixed.json','rb').read(), 'injection matches patched file')
for p in sorted(_glob.glob('dex_fixed/classes*.dex')):
    check(b.read(_os.path.basename(p)) == open(p, 'rb').read(), _os.path.basename(p) + ' matches fixed dex')
for p in sorted(_glob.glob('tancrypt/i18n_fixed/*.json')):
    n = 'assets/tancrypt/i18n/' + _os.path.basename(p)
    check(b.read(n) == open(p, 'rb').read(), n + ' matches fixed i18n')
# no old branding left in the packed runtime entries (standalone token, not words like French "survenus")
import re as _re
brand = _re.compile(rb'(?<![A-Za-z])venus(?![A-Za-z])', _re.I)
leftovers = []
for info in b.infolist():
    if info.filename.startswith('assets/tancrypt/') or info.filename.endswith('.dex') or info.filename == 'assets/index.android.bundle':
        raw = b.read(info.filename)
        if brand.search(raw):
            leftovers.append((info.filename, len(brand.findall(raw))))
check(not leftovers, 'no venus tokens in runtime assets/dex/bundle ' + str(leftovers[:5]))
print('RESULT:', 'ALL PASS' if ok else 'FAILURES PRESENT')
if not ok:
    sys.exit(1)
