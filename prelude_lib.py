import struct, zipfile, json, hbc

class Prelude:
    """Parse and rebuild the HBC98 bytecode prelude injected by HbcPrelude.inject."""
    def __init__(self, bundle_bytes, strings, injection=None):
        self.b = bundle_bytes
        self.strings = strings
        self.injection = injection
        self.parse()

    def parse(self):
        b = self.b
        if self.injection is not None:
            inj = self.injection
        else:
            apk = zipfile.ZipFile('Discord_351.11 - Stable.apk')
            inj_name = next(n for n in apk.namelist() if n.startswith('assets/') and n.endswith('/injection.json'))
            inj = json.loads(apk.read(inj_name))
        self.co = inj['codeOffset']
        self.pre = inj['prefixSize']
        self.orig = inj['originalCodeSize']
        p = self.co
        self.start = p
        def r8():
            nonlocal p
            v = b[p]; p += 1; return v
        def r32():
            nonlocal p
            v = struct.unpack_from('<I', b, p)[0]; p += 4; return v
        def r16():
            nonlocal p
            v = struct.unpack_from('<H', b, p)[0]; p += 2; return v
        def rstr():
            nonlocal p
            op = r8()
            if op == 144:
                reg = r8(); sid = r16()
            elif op == 145:
                reg = r8(); sid = r32()
            else:
                raise Exception(('str op', op, hex(p - 1)))
            return reg, sid
        op = r8(); assert op == 61, op
        reg = r8(); assert reg == 10
        self.segments = [None, None, None]
        for s in (1, 2):
            op = r8(); assert op == 8, (op, hex(p - 1)); reg = r8(); assert reg == 14
            block_count = r16()
            blocks = []
            for block in range(block_count):
                op = r8(); assert op == 8, (op, hex(p - 1)); reg = r8(); assert reg == 11
                size = r16()
                pieces = []
                for index in range(size):
                    reg, sid = rstr()
                    assert reg == 12
                    pieces.append(sid)
                    op = r8()
                    if op == 90:
                        a = r8(); c = r8(); idx = r8()
                        assert a == 11 and c == 12 and idx == (index if index < 256 else -1), (a, c, idx, index)
                    elif op == 91:
                        a = r8(); c = r8(); lo = r8(); hi = r8()
                        assert a == 11 and c == 12 and (lo | (hi << 8)) == index, (a, c, lo, hi, index)
                    else:
                        raise Exception(('def op', op, hex(p - 1), index))
                op = r8(); assert op == 69, hex(p - 1)
                a = r8(); c = r8(); rd = r8(); lo = r8(); hi = r8()
                assert a == 12 and c == 11, (a, c)
                jid = lo | (hi << 8)
                if not hasattr(self, 'join_id'):
                    self.join_id = jid; self.reads = rd
                else:
                    assert jid == self.join_id
                reg, delim = rstr(); assert reg == 13 and delim == 255, (reg, delim)
                op = r8(); assert op == 110, hex(p - 1)
                a = r8(); c = r8(); d = r8(); e = r8()
                assert (a, c, d, e) == (11, 12, 11, 13), (a, c, d, e)
                op = r8(); assert op == 90, hex(p - 1)
                a = r8(); c = r8(); idx = r8()
                assert a == 14 and c == 11 and idx == block, (a, c, idx, block)
                blocks.append(pieces)
            op = r8(); assert op == 69, hex(p - 1)
            a = r8(); c = r8(); rd = r8(); lo = r8(); hi = r8()
            assert a == 12 and c == 14, (a, c)
            reg, delim = rstr(); assert reg == 13 and delim == 255
            op = r8(); assert op == 110, hex(p - 1)
            a = r8(); c = r8(); d = r8(); e = r8()
            assert (a, c, d, e) == (11, 12, 14, 13)
            op = r8(); assert op == 16, hex(p - 1)
            dst = r8(); src = r8(); assert dst == 14 + s and src == 11, (dst, src)
            self.segments[s] = blocks
        # segment 0 build
        blocks = []
        op = r8(); assert op == 8; reg = r8(); assert reg == 14; block_count = r16()
        for block in range(block_count):
            op = r8(); assert op == 8; reg = r8(); assert reg == 11; size = r16()
            pieces = []
            for index in range(size):
                reg, sid = rstr(); assert reg == 12
                pieces.append(sid)
                op = r8()
                if op == 90:
                    a = r8(); c = r8(); idx = r8(); assert a == 11 and c == 12 and idx == index
                elif op == 91:
                    a = r8(); c = r8(); lo = r8(); hi = r8(); assert a == 11 and c == 12 and (lo | (hi << 8)) == index
                else: raise Exception(('def op', op, hex(p - 1)))
            op = r8(); assert op == 69; a = r8(); c = r8(); rd = r8(); lo = r8(); hi = r8(); assert a == 12 and c == 11
            reg, delim = rstr(); assert reg == 13 and delim == 255
            op = r8(); assert op == 110; a = r8(); c = r8(); d = r8(); e = r8(); assert (a, c, d, e) == (11, 12, 11, 13)
            op = r8(); assert op == 90; a = r8(); c = r8(); idx = r8(); assert a == 14 and c == 11 and idx == block
            blocks.append(pieces)
        op = r8(); assert op == 69; a = r8(); c = r8(); rd = r8(); lo = r8(); hi = r8(); assert a == 12 and c == 14
        reg, delim = rstr(); assert reg == 13 and delim == 255
        op = r8(); assert op == 110; a = r8(); c = r8(); d = r8(); e = r8(); assert (a, c, d, e) == (11, 12, 14, 13)
        self.segments[0] = blocks
        op = r8(); assert op == 69, hex(p - 1)
        a = r8(); c = r8(); rd = r8(); lo = r8(); hi = r8()
        assert a == 12 and c == 10, (a, c)
        self.eval_id = lo | (hi << 8)
        assert rd == self.reads + 1, (rd, self.reads)
        op = r8(); assert op == 110, hex(p - 1)
        a = r8(); c = r8(); d = r8(); e = r8(); assert (a, c, d, e) == (13, 12, 10, 11)
        op = r8(); assert op == 111, hex(p - 1)
        vals = [r8() for _ in range(5)]
        assert vals == [13, 13, 10, 15, 16], vals
        self.jmp_pos = p - self.start
        op = r8(); assert op == 175, hex(p - 1)
        self.jmp_target = r32()
        self.handler_pos = p - self.start
        op = r8(); assert op == 119; reg = r8(); assert reg == 14
        op = r8(); assert op == 147; reg = r8(); assert reg == 15
        op = r8(); assert op == 147; reg = r8(); assert reg == 16
        self.end = p - self.start
        assert self.end == self.pre, (self.end, self.pre)
        # opcode details are not needed here.
        # Reconstruct source strings
        self.texts = []
        for blocks in self.segments:
            parts = []
            for blk in blocks:
                for sid in blk:
                    parts.append(self.strings(sid))
            self.texts.append(''.join(parts))

    def build_bytes(self, segments_pieces, reads_base=None):
        """Emit prelude bytecode from piece-id segments matching original structure."""
        out = bytearray()
        def u32(v): out.extend(struct.pack('<I', v))
        def sstr(reg, sid):
            if sid < 65536:
                out.extend(bytes([144, reg, sid & 255, sid >> 8]))
            else:
                out.extend(bytes([145, reg])); u32(sid)
        out.extend(bytes([61, 10]))
        def build(parts):
            block_count = (len(parts) + 65534) // 65535
            out.extend(bytes([8, 14, block_count & 255, block_count >> 8]))
            for block in range(block_count):
                first = block * 65535
                size = min(65535, len(parts) - first)
                out.extend(bytes([8, 11, size & 255, size >> 8]))
                for index in range(size):
                    sstr(12, parts[first + index])
                    if index < 256:
                        out.extend(bytes([90, 11, 12, index]))
                    else:
                        idx = index
                        out.extend(bytes([91, 11, 12, idx & 255, idx >> 8]))
                out.extend(bytes([69, 12, 11, self.reads, self.join_id & 255, self.join_id >> 8]))
                sstr(13, 255)
                out.extend(bytes([110, 11, 12, 11, 13]))
                out.extend(bytes([90, 14, 11, block]))
            out.extend(bytes([69, 12, 14, self.reads, self.join_id & 255, self.join_id >> 8]))
            sstr(13, 255)
            out.extend(bytes([110, 11, 12, 14, 13]))
        for s in (1, 2):
            parts = [sid for blk in segments_pieces[s] for sid in blk]
            build(parts)
            out.extend(bytes([16, 14 + s, 11]))
        parts = [sid for blk in segments_pieces[0] for sid in blk]
        build(parts)
        out.extend(bytes([69, 12, 10, self.reads + 1, self.eval_id & 255, self.eval_id >> 8]))
        out.extend(bytes([110, 13, 12, 10, 11]))
        out.extend(bytes([111, 13, 13, 10, 15, 16]))
        jmp_pos = len(out)
        out.extend(bytes([175])); u32(7)
        handler = len(out)
        out.extend(bytes([119, 14, 147, 15, 147, 16]))
        return bytes(out), jmp_pos, handler
