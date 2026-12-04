"""LSW1 PS2 ALIB (scene animation library): "ALIB", size, count, 0, then count self-relative u32 offsets (0 = none)
to anim blocks. A block holds only self-relative pointers into itself (checked by blocks()), so blocks can be
moved / dropped. Layout per anim (relocated by BOOT 0x2ff8c): +8 node count, +0xc -> node ptr array; node: +0 count,
+8 -> element ptr array; element: +4 -> defaults, +8 -> channel ptr array (u8 count @+0xc); channel: +4 -> keys."""
import struct


def blocks(a):
    """-> {anim index: (start, end)} offsets into the chunk bytes; raises if a pointer leaves its block."""
    n = struct.unpack_from('<I', a, 8)[0]
    U = lambda o: struct.unpack_from('<I', a, o)[0]
    R = lambda o: (o + struct.unpack_from('<i', a, o)[0]) if U(o) else None
    st = {k: R(0x10 + 4 * k) for k in range(n) if U(0x10 + 4 * k)}
    order = sorted(set(st.values())) + [len(a)]
    out = {}
    for k, s in st.items():
        e = order[order.index(s) + 1]; ptrs = []
        cnt = struct.unpack_from('<i', a, s + 8)[0]; arr = R(s + 0xc); ptrs.append(arr)
        for i in range(cnt):
            N = R(arr + 4 * i); ptrs.append(N)
            m = struct.unpack_from('<i', a, N)[0]; x8 = R(N + 8); ptrs.append(x8)
            for j in range(m):
                X = R(x8 + 4 * j); ptrs.append(X)
                if X is None: continue
                ptrs += [R(X + 4), R(X + 8)]
                C = R(X + 8)
                if C is None: continue
                for q in range(a[X + 0xc]):
                    Y = R(C + 4 * q)
                    if Y is not None: ptrs += [Y, R(Y + 4)]
        if any(p is not None and not s <= p < e for p in ptrs): raise ValueError('anim %d points outside its block' % k)
        out[k] = (s, e)
    return out


def prune(a, keep):
    """ALIB chunk with only the anims in `keep` (others -> 0); blocks compacted, 16-aligned."""
    n = struct.unpack_from('<I', a, 8)[0]; bl = blocks(a)
    head = bytearray(a[:0x10] + bytes(4 * n)); head += bytes(-len(head) % 16)
    body = bytearray(); base = len(head)
    for k in sorted(k for k in keep if k in bl):
        s, e = bl[k]
        if (s % 16) != ((base + len(body)) % 16): body += bytes((s - base - len(body)) % 16)
        struct.pack_into('<i', head, 0x10 + 4 * k, base + len(body) - (0x10 + 4 * k))
        body += a[s:e]
    out = head + body; out += bytes(-len(out) % 16)
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out)
