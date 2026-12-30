#!/usr/bin/env python3
"""pss.py: demux / remux / widen Konami PS2 PSS movies (PES6 / WE10 / PES2008 style).

  python3 pss.py info  <in.pss>
  python3 pss.py demux <in.pss> [outdir]                      -> <name>_video_0.m2v + <name>_pcm_0.ads
  python3 pss.py mux   <video.m2v> <audio.ads> <out.pss> [--like in.pss]
  python3 pss.py widen <in.pss> <out.pss> [--height N] [--kbps N]
        re-encode the video to fill the full screen height (448 lines NTSC, 512 PAL)
        so a letterboxed intro plays full screen in 16:9; audio is copied unchanged
  python3 pss.py put   <disc.iso> <NAME.PSS> <new.pss>        replace a file in an ISO in place

Layout written by mux (same as Konami's files): 16 KB packs, each a pack header plus slots of
4096/4096/4096/4082 bytes; video in stream E0 (one picture start per packet, PTS/DTS on it);
audio in private stream 1 (BD) as "ff a0 00 00" + the raw ADS file (SShd/SSbd header included).
"""
import sys, os, struct, subprocess, tempfile, shutil

PACK_SLOTS = [4096, 4096, 4096, 4082]
SYS_HDR = bytes.fromhex('000001bb0009807fa900217fe0e606')
MUX_RATE = bytes.fromhex('00ff53f8')


def ts_read(b):
    return ((b[0] >> 1) & 7) << 30 | b[1] << 22 | (b[2] >> 1) << 15 | b[3] << 7 | b[4] >> 1


def ts_write(pre, t):
    return bytes([pre << 4 | ((t >> 30) & 7) << 1 | 1, (t >> 22) & 255, ((t >> 15) & 127) << 1 | 1,
                  (t >> 7) & 255, (t & 127) << 1 | 1])


def scr_write(t):
    return bytes([0x44 | ((t >> 30) & 7) << 3 | ((t >> 28) & 3), (t >> 20) & 255,
                  ((t >> 15) & 31) << 3 | 4 | ((t >> 13) & 3), (t >> 5) & 255, (t & 31) << 3 | 4, 1])


def demux(path):
    """Return (video ES, ADS bytes, first video DTS)."""
    d = open(path, 'rb').read()
    i = 0; v = bytearray(); a = bytearray(); dts0 = None
    while i < len(d) - 4:
        if d[i:i + 3] != b'\0\0\1':
            raise ValueError('bad start code at %#x' % i)
        sid = d[i + 3]
        if sid == 0xBA:
            i += 14 + (d[i + 13] & 7); continue
        if sid == 0xB9:
            break
        n = int.from_bytes(d[i + 4:i + 6], 'big')
        if sid in (0xE0, 0xBD):
            hl = d[i + 8]; pay = d[i + 9 + hl:i + 6 + n]
            if sid == 0xE0:
                if dts0 is None and d[i + 7] & 0x80:
                    h = d[i + 9:i + 9 + hl]
                    dts0 = ts_read(h[5:10]) if d[i + 7] & 0x40 else ts_read(h[:5])
                v += pay
            else:
                if pay[:2] != b'\xff\xa0':
                    raise ValueError('unexpected audio substream at %#x: %s' % (i, pay[:4].hex()))
                a += pay[4:]
        i += 6 + n
    return bytes(v), bytes(a), dts0


def video_info(v):
    s = v.find(b'\0\0\1\xb3')
    w = v[s + 4] << 4 | v[s + 5] >> 4; h = (v[s + 5] & 15) << 8 | v[s + 6]
    fps = {1: 23.976, 2: 24, 3: 25, 4: 29.97, 5: 30, 6: 50, 7: 59.94, 8: 60}[v[s + 7] & 15]
    return w, h, fps


def ads_info(a):
    if a[:4] != b'SShd':
        raise ValueError('audio is not an ADS file')
    fmt, rate, ch = struct.unpack('<III', a[8:20])
    return fmt, rate, ch


def mux(v, a, out_path, dts0=None):
    w, h, fps = video_info(v)
    fmt, rate, ch = ads_info(a)
    if fmt != 1:
        raise ValueError('only 16-bit PCM ADS (format 1) is supported, got %d' % fmt)
    tick = round(90000 / fps)                       # 3000 at 30 fps, 3600 at 25 fps
    if dts0 is None:
        dts0 = 980 if tick == 3000 else 1075        # Konami's values for NTSC / PAL
    pts0 = dts0 + tick
    abyte = 90000 / (rate * ch * 2)                 # PTS ticks per audio byte (header bytes counted, like Konami)

    # pictures: [offset, PTS, DTS]
    pics = []; i = v.find(b'\0\0\1\0'); base = 0; cnt = 0; gop = None
    while i >= 0:
        g = v.rfind(b'\0\0\1\xb8', 0, i)
        if g != gop:
            base += cnt; cnt = 0; gop = g
        tr = v[i + 4] << 2 | v[i + 5] >> 6
        pics.append([i, pts0 + tick * (base + tr), dts0 + tick * len(pics)])
        cnt += 1
        i = v.find(b'\0\0\1\0', i + 4)
    starts = [p[0] for p in pics]

    st = dict(vo=0, ao=0, first=True)

    def next_start(after):
        lo, hi = 0, len(starts)
        while lo < hi:
            m = (lo + hi) // 2
            if starts[m] < after: lo = m + 1
            else: hi = m
        return lo

    def cur_dts():
        # DTS of the picture whose data is being sent (last picture starting before vo)
        return pics[max(0, next_start(st['vo']) - 1)][2]

    def vpkt(size, stuff=0):
        hl = (13 if st['first'] else 10) + stuff
        chunk = v[st['vo']:st['vo'] + size - 9 - hl]
        k = next_start(st['vo'])
        flags = 0; t = b''
        if k < len(pics) and pics[k][0] < st['vo'] + len(chunk):
            p = pics[k]
            if p[1] != p[2]: flags = 0xC0; t = ts_write(3, p[1]) + ts_write(1, p[2])
            else: flags = 0x80; t = ts_write(2, p[1])
        ext = b''
        if st['first']:
            flags |= 1; ext = b'\x1e\x66\x06'           # P-STD buffer field, as in the originals
        body = bytes([0x83, flags, hl]) + t + ext + b'\xff' * (hl - len(t) - len(ext)) + chunk
        st['vo'] += len(chunk); st['first'] = False
        return b'\0\0\1\xe0' + len(body).to_bytes(2, 'big') + body

    def apkt(size, stuff=0):
        chunk = a[st['ao']:st['ao'] + size - 23 - stuff]
        pts = pts0 + int(st['ao'] * abyte + 0.5)
        body = bytes([0x83, 0x80, 10 + stuff]) + ts_write(2, pts) + b'\xff' * (5 + stuff) + b'\xff\xa0\0\0' + chunk
        st['ao'] += len(chunk)
        return b'\0\0\1\xbd' + len(body).to_bytes(2, 'big') + body

    def pad(size):
        return b'\0\0\1\xbe' + (size - 6).to_bytes(2, 'big') + b'\xff' * (size - 6)

    out = bytearray(); scr = 0; pk = 0; lead = tick // 2
    while st['vo'] < len(v) or st['ao'] < len(a):
        if pk:
            d_now = cur_dts() if st['vo'] < len(v) else 1 << 40
            a_now = pts0 + int(st['ao'] * abyte) if st['ao'] < len(a) else 1 << 40
            scr = max(scr, (min(d_now, a_now) - dts0) // tick * tick)
        out += b'\0\0\1\xba' + scr_write(scr) + MUX_RATE
        slots = list(PACK_SLOTS)
        if pk == 0:
            out += SYS_HDR; slots[3] -= len(SYS_HDR)
        for s in slots:
            while s > 0:
                vleft = st['vo'] < len(v); aleft = st['ao'] < len(a)
                next_apts = pts0 + int(st['ao'] * abyte + 0.5)
                if aleft and (not vleft or next_apts <= cur_dts() + lead):
                    rem = 23 + len(a) - st['ao']
                    if rem < s and s - rem >= 8:
                        out += apkt(rem); s -= rem; continue
                    if rem < s:
                        out += apkt(rem) + pad(s - rem) if s - rem >= 6 else apkt(s, s - rem)
                        s = 0; continue
                    out += apkt(s); s = 0
                elif vleft:
                    hl = 13 if st['first'] else 10
                    rem = 9 + hl + len(v) - st['vo']
                    k = next_start(st['vo'])                  # first picture start at/after vo
                    k2 = k + 1 if k < len(starts) and starts[k] >= st['vo'] else k
                    if k2 < len(starts) and k < len(starts):
                        rem = min(rem, 9 + hl + starts[k2] - st['vo'])   # one picture start per packet
                    if rem < s and s - rem >= 8 + 19:
                        out += vpkt(rem); s -= rem; continue
                    if rem < s:
                        # gaps under 6 bytes (too small for a padding packet) become PES header stuffing
                        out += vpkt(rem) + pad(s - rem) if s - rem >= 6 else vpkt(s, s - rem)
                        s = 0; continue
                    out += vpkt(s); s = 0
                else:
                    out += pad(s); s = 0
        pk += 1
    out += b'\0\0\1\xb9'
    open(out_path, 'wb').write(out)
    return len(out), pk


def iso_put(iso, name, src):
    new = open(src, 'rb').read(); f = open(iso, 'r+b')
    def rd(lba, n): f.seek(lba * 2048); return f.read(n)
    pvd = rd(16, 2048); root = pvd[156:190]
    rl = int.from_bytes(root[2:6], 'little'); rs = int.from_bytes(root[10:14], 'little')
    d = rd(rl, rs); i = 0; hit = None; ext = []
    while i < len(d):
        n = d[i]
        if n == 0:
            i = (i // 2048 + 1) * 2048; continue
        r = d[i:i + n]; el = int.from_bytes(r[2:6], 'little')
        ext.append(el)
        if r[33:33 + r[32]].split(b';')[0].decode(errors='ignore').upper() == name.upper():
            hit = (i, el, int.from_bytes(r[10:14], 'little'))
        i += n
    if not hit:
        sys.exit('%s not found in the root directory of %s' % (name, iso))
    i, el, old = hit
    nxt = min([e for e in ext if e > el] + [int.from_bytes(pvd[80:84], 'little')])
    room = (nxt - el) * 2048
    if len(new) > room:
        sys.exit('new file is %d bytes, only %d fit' % (len(new), room))
    f.seek(el * 2048); f.write(new); f.write(b'\0' * (room - len(new)))
    f.seek(rl * 2048 + i + 10); f.write(len(new).to_bytes(4, 'little') + len(new).to_bytes(4, 'big'))
    print('%s: LBA %d, %d -> %d bytes (room %d)' % (name, el, old, len(new), room))


def widen(src, dst, height=None, kbps=6600):
    v, a, dts0 = demux(src)
    w, h, fps = video_info(v)
    height = height or (448 if fps > 26 else 512)
    tmp = tempfile.mkdtemp()
    try:
        vin = os.path.join(tmp, 'in.m2v'); vout = os.path.join(tmp, 'out.m2v')
        open(vin, 'wb').write(v)
        rate = {25: '25', 30: '30'}.get(round(fps), str(fps))
        opts = ['-vf', 'scale=%d:%d:flags=lanczos,setsar=1' % (w, height), '-r', rate,
                '-c:v', 'mpeg2video', '-profile:v', '4', '-level:v', '8',
                '-b:v', '%dk' % kbps, '-maxrate', '8500k', '-minrate', '0', '-bufsize', '1572864',
                '-g', str(round(fps) * 18 // 30), '-bf', '2', '-flags', '+cgop',
                '-sc_threshold', '1000000000', '-qmin', '1', '-mbd', 'rd', '-trellis', '2', '-dc', '9',
                '-pix_fmt', 'yuv420p', '-an', '-passlogfile', os.path.join(tmp, 'pass')]
        for p, o in ((1, os.devnull), (2, vout)):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vin] + opts + ['-pass', str(p), '-f', 'mpeg2video', o],
                           check=True)
        nv = open(vout, 'rb').read()
    finally:
        shutil.rmtree(tmp)
    size, packs = mux(nv, a, dst, dts0)
    print('%s: %dx%d -> %dx%d, %.0f fps, %d bytes (source %d)' % (dst, w, h, w, height, fps, size, os.path.getsize(src)))


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == 'info':
        v, a, dts0 = demux(args[1]); w, h, fps = video_info(v); fmt, rate, ch = ads_info(a)
        print('video %dx%d %g fps, %d bytes, %d pictures, first DTS %d' % (w, h, fps, len(v), v.count(b'\0\0\1\0'), dts0))
        print('audio ADS format %d, %d Hz, %d ch, %d bytes (%.1f s)' % (fmt, rate, ch, len(a), (len(a) - 40) / (rate * ch * 2)))
    elif cmd == 'demux':
        v, a, _ = demux(args[1])
        out = args[2] if len(args) > 2 else os.path.dirname(os.path.abspath(args[1]))
        os.makedirs(out, exist_ok=True)
        base = os.path.splitext(os.path.basename(args[1]))[0]
        open(os.path.join(out, base + '_video_0.m2v'), 'wb').write(v)
        open(os.path.join(out, base + '_pcm_0.ads'), 'wb').write(a)
        print('wrote %s_video_0.m2v (%d) and %s_pcm_0.ads (%d) in %s' % (base, len(v), base, len(a), out))
    elif cmd == 'mux':
        dts0 = None
        if '--like' in args:
            k = args.index('--like'); dts0 = demux(args[k + 1])[2]; del args[k:k + 2]
        size, packs = mux(open(args[1], 'rb').read(), open(args[2], 'rb').read(), args[3], dts0)
        print('%s: %d bytes, %d packs' % (args[3], size, packs))
    elif cmd == 'widen':
        height = kbps = None
        if '--height' in args:
            k = args.index('--height'); height = int(args[k + 1]); del args[k:k + 2]
        if '--kbps' in args:
            k = args.index('--kbps'); kbps = int(args[k + 1]); del args[k:k + 2]
        widen(args[1], args[2], height, kbps or 6600)
    elif cmd == 'put':
        iso_put(args[1], args[2], args[3])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
