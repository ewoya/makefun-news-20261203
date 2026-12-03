"""Independent gate check for make.fun news-image entries: whole PNG/JPEG,
<= 1 MiB, <= 1024x1024. Deliberately separate from render.py so both would have
to agree for a bad file to slip through."""
import sys, zlib, struct

LIMIT = 1048576

def check(path):
    b = open(path, 'rb').read()
    fails = []
    if len(b) > LIMIT:
        fails.append('too big: %d' % len(b))
    if b[:8] != b'\x89PNG\r\n\x1a\n' or b[12:16] != b'IHDR':
        fails.append('not a PNG with IHDR at 12')
        return fails, None
    w, h = struct.unpack('>II', b[16:24])
    if w != 1024 or h != 1024:
        fails.append('size %dx%d' % (w, h))
    at, n, crc_ok, ids = 8, 0, 0, []
    while at < len(b):
        if at + 12 > len(b):
            fails.append('truncated chunk header at %d of %d' % (at, len(b)))
            break
        ln = struct.unpack('>I', b[at:at + 4])[0]
        typ = b[at + 4:at + 8]
        data = b[at + 8:at + 8 + ln]
        if at + 12 + ln > len(b):
            fails.append('truncated %s chunk at %d of %d' % (typ, at, len(b)))
            break
        crc = struct.unpack('>I', b[at + 8 + ln:at + 12 + ln])[0]
        if zlib.crc32(typ + data) & 0xffffffff != crc:
            fails.append('bad crc in %s at %d' % (typ, at))
        ids.append(typ)
        n += 1
        at += 12 + ln
        if typ == b'IEND':
            break
    if at != len(b):
        fails.append('trailing bytes after IEND: %d' % (len(b) - at))
    if ids[0] != b'IHDR' or ids[-1] != b'IEND':
        fails.append('chunks %s ... %s' % (ids[0], ids[-1]))
    return fails, len(b)

if __name__ == '__main__':
    fails, size = check(sys.argv[1])
    for f in fails:
        print('FAIL', f)
    print('BYTES', size)
    sys.exit(1 if fails else 0)
