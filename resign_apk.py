# Repack Discord_351.11 - Stable.apk with the tancrypt runtime/assets and sign with APK Signature Scheme v2.
# Pure Python + cryptography. Output: Discord_351.11 - Stable.fixed.apk
import sys, os, struct, zlib, hashlib, time, secrets, io, glob
from datetime import datetime, timezone, timedelta
sys.path.insert(0, 'vendor')
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography import x509
from cryptography.x509.oid import NameOID

SRC = 'Discord_351.11 - Stable.apk'
DST = 'Discord_351.11 - Stable.fixed.apk'
PATCH_FILES = {
    b'assets/index.android.bundle': 'apk_assets/index.android.bundle.fixed',
}
for _p in sorted(glob.glob('dex_fixed/classes*.dex')):
    PATCH_FILES[os.path.basename(_p).encode('utf-8')] = _p.replace('\\', '/')
NEW_ASSETS = {
    'assets/tancrypt/injection.json': open('apk_assets/injection.fixed.json', 'rb').read(),
    'assets/tancrypt/bootstrap.js': open('tancrypt/bootstrap.fixed.js', 'rb').read(),
}
for _p in sorted(glob.glob('tancrypt/i18n_fixed/*.json')):
    NEW_ASSETS['assets/tancrypt/i18n/' + os.path.basename(_p)] = open(_p, 'rb').read()
PAGE = 16384
ALIGN_TAG = 0xD935

data = open(SRC, 'rb').read()
n = len(data)
eocd_pos = data.rfind(b'PK\x05\x06')
assert eocd_pos >= 0
sig, d1, d2, ent_disk, ent_total, cd_size, cd_off, com_len = struct.unpack_from('<4sHHHHIIH', data, eocd_pos)
assert sig == b'PK\x05\x06' and ent_disk == ent_total and com_len == 0
assert cd_off + cd_size == eocd_pos, 'signing block already present; handle stripping'
print('entries', ent_total, 'cd', cd_off, cd_size)

# parse central directory
records = []
p = cd_off
for i in range(ent_total):
    assert data[p:p+4] == b'PK\x01\x02'
    (ver_made, ver_need, flags, method, mtime, mdate, crc, csize, usize, nlen, elen, clen,
     disk_start, int_attr, ext_attr, local_off) = struct.unpack_from('<HHHHHHIIIHHHHHII', data, p + 4)
    name = data[p+46:p+46+nlen]
    extra = data[p+46+nlen:p+46+nlen+elen]
    comment = data[p+46+nlen+elen:p+46+nlen+elen+clen]
    records.append(dict(ver_made=ver_made, ver_need=ver_need, flags=flags, method=method, mtime=mtime,
                        mdate=mdate, crc=crc, csize=csize, usize=usize, name=name, extra=extra,
                        comment=comment, int_attr=int_attr, ext_attr=ext_attr, local_off=local_off,
                        disk_start=disk_start))
    p += 46 + nlen + elen + clen
assert p == cd_off + cd_size, (p, cd_off + cd_size)

patch_map = {name: open(path, 'rb').read() for name, path in PATCH_FILES.items()}
old_asset_prefix = None
for _r in records:
    if _r['name'].startswith(b'assets/') and _r['name'].endswith(b'/bootstrap.js'):
        old_asset_prefix = _r['name'][:-len(b'bootstrap.js')]
assert old_asset_prefix is not None, 'runtime asset prefix not found in base APK'

def deflate_raw(b):
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    out = co.compress(b) + co.flush()
    return out

def build_local_extra(orig_extra, start_offset, name_len, align):
    """Return extra bytes so data starts on `align` boundary. Keeps orig_extra bytes, adds a valid padding field."""
    if not align:
        return orig_extra
    base = start_offset + 30 + name_len
    need = (-base) % align  # data offset = base + len(extra) must be 0 mod align
    total = need
    if total < len(orig_extra):
        total += ((len(orig_extra) - total + align - 1) // align) * align
    if total == len(orig_extra):
        # orig extra already gives the right alignment
        return orig_extra
    pad = total - len(orig_extra)
    if pad < 4:
        total += align
        pad = total - len(orig_extra)
    # append a proper Android alignment extra field header with zeros
    field = struct.pack('<HH', ALIGN_TAG, pad - 4) + b'\x00' * (pad - 4)
    return orig_extra + field

out = bytearray()
new_meta = []
skip_existing_sig = {b'META-INF/MANIFEST.MF', b'META-INF/PUBLIC.SF', b'META-INF/PUBLIC.RSA'}
for r in records:
    name = r['name']
    if name in skip_existing_sig:
        print('dropping old v1 signature entry', name.decode())
        continue
    if name.startswith(old_asset_prefix):
        continue
    loc = r['local_off']
    assert data[loc:loc+4] == b'PK\x03\x04', name
    (lver, lflags, lmethod, lmtime, lmdate, lcrc, lcsize, lusize, lnlen, lelen) = struct.unpack_from('<HHHHHIIIHH', data, loc + 4)
    lname = data[loc+30:loc+30+lnlen]
    lextra = data[loc+30+lnlen:loc+30+lnlen+lelen]
    assert lname == name, (lname, name)
    dstart = loc + 30 + lnlen + lelen
    payload = data[dstart:dstart + r['csize']]
    method = r['method']; crc = r['crc']; csize = r['csize']; usize = r['usize']
    if name in patch_map:
        patch_bytes = patch_map[name]
        if name == b'assets/index.android.bundle':
            payload = patch_bytes
            method = 0
            crc = zlib.crc32(patch_bytes) & 0xffffffff
            csize = len(payload)
            usize = len(patch_bytes)
        else:
            payload = deflate_raw(patch_bytes)
            method = 8
            crc = zlib.crc32(patch_bytes) & 0xffffffff
            csize = len(payload)
            usize = len(patch_bytes)
        print('patched', name.decode(), 'usize', usize, 'csize', csize)
    # align stored native libraries and resources.arsc to 16KB; keep index.android.bundle stored 4-byte aligned
    align = 0
    if method == 0 and name == b'assets/index.android.bundle':
        align = 4
    elif method == 0 and (name.endswith(b'.so') or name == b'resources.arsc'):
        align = PAGE
    new_local_off = len(out)
    extra_local = lextra
    if align:
        extra_local = build_local_extra(lextra, new_local_off, len(name), align)
    lh = struct.pack('<4sHHHHHIIIHH', b'PK\x03\x04', lver, lflags, method, lmtime, lmdate, crc, csize, usize, len(name), len(extra_local))
    out += lh + name + extra_local
    if align:
        pass
    # ensure payload matches local deflate expectations
    out += payload
    nr = dict(r)
    nr.update(crc=crc, csize=csize, usize=usize, method=method, local_off=new_local_off, extra_local=extra_local)
    new_meta.append(nr)

for name_str, data_b in NEW_ASSETS.items():
    name = name_str.encode('utf-8')
    payload = deflate_raw(data_b)
    crc = zlib.crc32(data_b) & 0xffffffff
    new_local_off = len(out)
    lh = struct.pack('<4sHHHHHIIIHH', b'PK\x03\x04', 20, 0, 8, 0, 0x21, crc, len(payload), len(data_b), len(name), 0)
    out += lh + name + payload
    new_meta.append(dict(ver_made=20, ver_need=20, flags=0, method=8, mtime=0, mdate=0x21, crc=crc,
                         csize=len(payload), usize=len(data_b), name=name, extra=b'', comment=b'',
                         int_attr=0, ext_attr=0, local_off=new_local_off, disk_start=0, extra_local=b''))
    print('added', name_str, 'usize', len(data_b), 'csize', len(payload))

entries_end = len(out)
print('entries bytes', entries_end)

# central directory
cd = bytearray()
for r in new_meta:
    name = r['name']
    extra = r['extra_local'] if (r['method'] == 0 and (name.endswith(b'.so') or name == b'resources.arsc' or name == b'assets/index.android.bundle')) else r['extra']
    ch = struct.pack('<4sHHHHHHIIIHHHHHII', b'PK\x01\x02', r['ver_made'], r['ver_need'], r['flags'], r['method'],
                     r['mtime'], r['mdate'], r['crc'], r['csize'], r['usize'], len(name), len(extra), len(r['comment']),
                     r['disk_start'], r['int_attr'], r['ext_attr'], r['local_off'])
    cd += ch + name + extra + r['comment']
cd = bytes(cd)
cd_size_new = len(cd)
cd_offset_new = entries_end  # the CD will be placed after the signing block; offset in final EOCD set later
print('cd size', cd_size_new)

# EOCD builder
def make_eocd(cd_offset, cd_size):
    n = len(new_meta)
    return struct.pack('<4sHHHHIIH', b'PK\x05\x06', 0, 0, n, n, cd_size, cd_offset, 0)

# --- v2 signing ---
# generate key + self-signed cert
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, 'ID'),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, 'tancrypt'),
    x509.NameAttribute(NameOID.COMMON_NAME, 'tancrypt'),
])
cert = (x509.CertificateBuilder()
        .subject_name(subject).issuer_name(issuer).public_key(key.public_key())
        .serial_number(secrets.randbits(120) + 1)
        .not_valid_before(datetime.now(timezone.utc) - timedelta(days=1))
        .not_valid_after(datetime.now(timezone.utc) + timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .sign(key, hashes.SHA256()))
cert_der = cert.public_bytes(serialization.Encoding.DER)
pub_der = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
open('signing-cert.der', 'wb').write(cert_der)
print('cert der', len(cert_der), 'pub', len(pub_der))

ALGO = 0x0103  # RSASSA-PKCS1-v1_5 with SHA-256

def chunked_digest(sections):
    chunk_digests = b''
    count = 0
    for sec in sections:
        mv = memoryview(sec)
        off = 0
        while off < len(mv):
            chunk = mv[off:off + 1048576]
            h = hashlib.sha256()
            h.update(b'\xa5')
            h.update(struct.pack('<I', len(chunk)))
            h.update(chunk)
            chunk_digests += h.digest()
            count += 1
            off += len(chunk)
    h = hashlib.sha256()
    h.update(b'\x5a')
    h.update(struct.pack('<I', count))
    h.update(chunk_digests)
    return h.digest()

# For digesting, EOCD is built with cd offset replaced by signing block offset (entries_end)
eocd_for_digest = make_eocd(entries_end, cd_size_new)
sections = [bytes(out), cd, eocd_for_digest]
digest = chunked_digest(sections)
print('apk digest', digest.hex())

def lp(b):
    return struct.pack('<I', len(b)) + b

# digests sequence
digest_entry = struct.pack('<II', ALGO, len(digest)) + digest
digests_seq = lp(lp(digest_entry))
# certificates sequence
certs_seq = lp(lp(cert_der))
# attributes sequence (empty)
attrs_seq = lp(b'')
signed_data = digests_seq + certs_seq + attrs_seq
signature = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
sig_entry = struct.pack('<II', ALGO, len(signature)) + signature
signatures_seq = lp(lp(sig_entry))
public_key_field = lp(pub_der)
signer = lp(signed_data) + signatures_seq + public_key_field
signers_seq = lp(lp(signer))
v2_value = signers_seq

# APK Signing Block: uint64 size | pairs | uint64 size | "APK Sig Block 42"
# size counts everything after the first size field: pairs + trailing size (8) + magic (16)
MAGIC = b'APK Sig Block 42'
pairs = struct.pack('<QI', 4 + len(v2_value), 0x7109871a) + v2_value
size_field = len(pairs) + 8 + len(MAGIC)
block = struct.pack('<Q', size_field) + pairs + struct.pack('<Q', size_field) + MAGIC
print('signing block size', len(block), 'v2 value', len(v2_value))

final = bytes(out) + block + cd + make_eocd(entries_end + len(block), cd_size_new)
open(DST, 'wb').write(final)
print('wrote', DST, len(final))
