import re, math, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY = (13, 21, 33); PANEL = (21, 34, 54); INK = (230, 235, 242); DIM = (150, 162, 180)
ORANGE = (240, 138, 75); COPPER = (185, 83, 26); GREEN = (120, 205, 140); RED = (240, 96, 96)
F = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MONOB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]
def inter(w, s): return font(F % w, s)

LEFT, RIGHT = 90, 960  # content column (keeps clear of Shorts right-side buttons)

# ---------- background (static, built once) ----------
def make_bg():
    bg = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(bg)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(18, 28, 43))
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(18, 28, 43))
    glow = Image.new('RGB', (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse((-300, -400, 900, 600), fill=(70, 35, 15))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    bg = Image.blend(bg, Image.eval(glow, lambda v: v), 0).copy()
    from PIL import ImageChops
    bg = ImageChops.add(bg, glow)
    d = ImageDraw.Draw(bg)
    # brand header
    mark(d, LEFT, 150, 1.05, ORANGE)
    d.text((LEFT + 62, 162), 'LowLevel', font=inter('Bold', 44), fill=INK)
    lw = d.textlength('LowLevel ', font=inter('Bold', 44))
    d.text((LEFT + 62 + lw, 162), 'Labs', font=inter('Bold', 44), fill=ORANGE)
    return bg

def mark(d, x, y, s, color):
    # refined 4-bar mark, 100-unit box rotated 12deg, drawn as polygons
    bars = [(32, 14, 36), (54, 14, 24), (32, 62, 24), (54, 50, 36)]
    a = math.radians(12); ca, sa = math.cos(a), math.sin(a)
    def rot(px, py):
        px -= 50; py -= 50
        return (x + (px * ca - py * sa + 50) * s * 0.6, y + (px * sa + py * ca + 50) * s * 0.6)
    for bx, by, bh in bars:
        r = 7; pts = []
        for i in range(0, 181, 15):  # top cap
            t = math.radians(180 + i); pts.append(rot(bx + 7 + r * math.cos(t), by + 7 + r * math.sin(t)))
        for i in range(0, 181, 15):  # bottom cap
            t = math.radians(i); pts.append(rot(bx + 7 + r * math.cos(t), by + bh - 7 + r * math.sin(t)))
        d.polygon(pts, fill=color)

# ---------- rich text ----------
def tokens(text):
    """'*word*' -> orange. returns list of (word, color, glue)"""
    out = []; hot = False; prev_space = True
    for part in re.split(r'(\*)', text):
        if part == '*': hot = not hot; continue
        for w in re.split(r'(\s+)', part):
            if not w: continue
            if w.isspace(): prev_space = True; continue
            out.append((w, ORANGE if hot else None, not prev_space and bool(out))); prev_space = False
    return out

def wrap(toks, f, maxw, d):
    lines, cur, cw = [], [], 0
    sp = d.textlength(' ', font=f)
    for w, c, glue in toks:
        ww = d.textlength(w, font=f)
        if glue and cur:
            cur.append((w, c, ww, True)); cw += ww; continue
        if cur and cw + sp + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((w, c, ww, False)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    return lines

# ---------- code highlighting ----------
KW = r'\b(void|int|bool|while|for|if|else|return|volatile|const|static|true|false|struct|unsigned|char|break)\b'
TY = r'\b(uint32_t|uint8_t|uint16_t|size_t|SemaphoreHandle_t|TaskHandle_t)\b'
def hl(line):
    spans = []; i = 0
    pat = re.compile(r'(?P<c>//.*$)|(?P<s>"[^"]*")|(?P<k>%s)|(?P<t>%s)|(?P<n>\b0x[0-9A-Fa-f]+\b|\b\d+\b)|(?P<f>\b[A-Za-z_]\w*(?=\())' % (KW, TY))
    for m in pat.finditer(line):
        if m.start() > i: spans.append((line[i:m.start()], INK))
        col = {'c': (107, 122, 144), 's': (158, 211, 158), 'k': ORANGE, 't': (127, 180, 255), 'n': (229, 192, 123), 'f': (130, 210, 230)}[m.lastgroup]
        spans.append((m.group(), col)); i = m.end()
    if i < len(line): spans.append((line[i:], INK))
    return spans

# ---------- elements ----------
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3

class Ctx:
    def __init__(s, img): s.img = img; s.d = ImageDraw.Draw(img)

def measure(el, d):
    t = el['t']
    if t in ('h', 'p', 'kicker'):
        size = el.get('size', {'h': 84, 'p': 50, 'kicker': 34}[t])
        f = inter({'h': 'ExtraBold', 'p': 'Medium', 'kicker': 'Bold'}[t], size)
        txt = el['text'].upper() if t == 'kicker' else el['text']
        lines = wrap(tokens(txt), f, RIGHT - LEFT, d)
        lh = int(size * (1.16 if t == 'h' else 1.38))
        return len(lines) * lh, (f, lines, lh)
    if t == 'code':
        size = el.get('size', 36); lh = int(size * 1.5)
        return len(el['lines']) * lh + 120, (size, lh)
    if t == 'bullets':
        size = el.get('size', 48); f = inter('SemiBold', size)
        rows = [wrap(tokens(it), f, RIGHT - LEFT - 90, d) for it in el['items']]
        lh = int(size * 1.3)
        return sum(len(r) * lh + 34 for r in rows), (f, rows, lh)
    if t == 'flow':
        n = len(el['items']); bh = el.get('bh', 118)
        return n * bh + (n - 1) * 58, None
    if t == 'pair':
        return 330, None
    if t == 'gap':
        return el['h'], None
    if t == 'blocks':
        n = len(el['rows']); bh = el.get('bh', 130)
        return n * bh + (n - 1) * el.get('vgap', 110), None
    raise ValueError(t)

def draw_el(el, ctx, y, info, p, tloc):
    """p = appear progress 0..1 ; tloc = seconds since element appeared"""
    t = el['t']; a = ease(p); dy = int((1 - a) * 46)
    if a <= 0: return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y0 = y + dy
    if t in ('h', 'p', 'kicker'):
        f, lines, lh = info
        base = {'h': INK, 'p': (196, 205, 218), 'kicker': ORANGE}[t]
        for i, ln in enumerate(lines):
            x = LEFT; sp = d.textlength(' ', font=f)
            for k, (w, c, ww, g) in enumerate(ln):
                if k and not g: x += sp
                d.text((x, y0 + i * lh), w, font=f, fill=c or base); x += ww
    elif t == 'code':
        size, lh = info; h = len(el['lines']) * lh + 120
        d.rounded_rectangle((LEFT - 20, y0, RIGHT + 20, y0 + h - 20), 26, fill=(17, 29, 47), outline=(44, 62, 88), width=2)
        for k, c in enumerate([(240, 96, 96), (229, 192, 123), (120, 205, 140)]):
            d.ellipse((LEFT + 8 + k * 34, y0 + 28, LEFT + 30 + k * 34, y0 + 50), fill=c)
        if el.get('title'): d.text((LEFT + 130, y0 + 22), el['title'], font=font(MONO, 26), fill=DIM)
        mf = font(MONO, size); per = el.get('per', 0.22)
        for ln_ in el['lines']:
            if d.textlength(ln_, font=mf) > RIGHT - LEFT - 10: raise ValueError(f'code line too wide at size {size}: {ln_!r}')
        bad = set(el.get('bad', [])); good = set(el.get('good', []))
        for i, line in enumerate(el['lines']):
            la = ease((tloc - i * per) / 0.25) if p >= 1 or tloc > 0 else 0
            if la <= 0: continue
            ly = y0 + 80 + i * lh
            if i in bad: d.rounded_rectangle((LEFT - 6, ly - 6, RIGHT + 6, ly + lh - 10), 8, fill=(90, 28, 32, int(200 * la)))
            if i in good: d.rounded_rectangle((LEFT - 6, ly - 6, RIGHT + 6, ly + lh - 10), 8, fill=(24, 74, 44, int(200 * la)))
            x = LEFT + 10
            for s, c in hl(line):
                d.text((x, ly), s, font=mf, fill=c + (int(255 * la),)); x += d.textlength(s, font=mf)
    elif t == 'bullets':
        f, rows, lh = info; yy = y0; per = el.get('per', 0.6)
        sym = el.get('mark', '•'); col = {'✓': GREEN, '✗': RED}.get(sym, ORANGE)
        for i, r in enumerate(rows):
            ba = ease((tloc - i * per) / 0.3)
            if ba <= 0: break
            off = int((1 - ba) * 30)
            al = int(255 * ba)
            if sym in '✓✗':
                d.text((LEFT, yy + off - 4), sym, font=font(SYM, int(f.size * 1.05)), fill=col + (al,))
            else:
                d.ellipse((LEFT + 8, yy + off + f.size * 0.42, LEFT + 30, yy + off + f.size * 0.42 + 22), fill=col + (al,))
            for j, ln in enumerate(r):
                x = LEFT + 80; sp = d.textlength(' ', font=f)
                for k, (w, c, ww, g) in enumerate(ln):
                    if k and not g: x += sp
                    d.text((x, yy + off + j * lh), w, font=f, fill=(c or INK) + (al,)); x += ww
            yy += len(r) * lh + 34
    elif t == 'flow':
        bh = el.get('bh', 118); per = el.get('per', 0.55); yy = y0
        for i, it in enumerate(el['items']):
            ba = ease((tloc - i * per) / 0.3)
            if ba <= 0: break
            al = int(255 * ba); hot = i in el.get('hot', [])
            if i:
                cx = (LEFT + RIGHT) // 2
                d.line([(cx, yy - 52), (cx, yy - 10)], fill=ORANGE + (al,), width=5)
                d.polygon([(cx - 14, yy - 22), (cx + 14, yy - 22), (cx, yy - 4)], fill=ORANGE + (al,))
            d.rounded_rectangle((LEFT, yy, RIGHT, yy + bh), 22, fill=((70, 36, 18) if hot else (21, 34, 54)) + (al,), outline=(ORANGE if hot else (52, 72, 100)) + (al,), width=3)
            lbl, sub = (it + '|').split('|')[:2]
            d.text((LEFT + 34, yy + (20 if sub else (bh - 54) // 2)), lbl, font=inter('Bold', 44), fill=INK + (al,))
            if sub: d.text((LEFT + 34, yy + 72), sub, font=font(MONO, 28), fill=DIM + (al,))
            yy += bh + 58
    elif t == 'pair':
        L, R, arrow = el['left'], el['right'], el.get('arrow', '')
        bw = 300; lx, rx = LEFT, RIGHT - bw
        for k, (bx, (lbl, sub)) in enumerate([(lx, L), (rx, R)]):
            ba = ease((tloc - k * 0.5) / 0.3)
            if ba <= 0: continue
            al = int(255 * ba)
            d.rounded_rectangle((bx, y0 + 40, bx + bw, y0 + 270), 26, fill=(21, 34, 54, al), outline=(52, 72, 100, al), width=3)
            tw = d.textlength(lbl, font=inter('ExtraBold', 50)); d.text((bx + (bw - tw) / 2, y0 + 92), lbl, font=inter('ExtraBold', 50), fill=INK + (al,))
            sw = d.textlength(sub, font=font(MONO, 34)); d.text((bx + (bw - sw) / 2, y0 + 172), sub, font=font(MONO, 34), fill=ORANGE + (al,))
        ba = ease((tloc - 1.0) / 0.4)
        if ba > 0:
            al = int(255 * ba); x1, x2 = lx + bw + 20, rx - 20; cy = y0 + 155
            xe = x1 + (x2 - x1) * ba
            col = RED if el.get('broken') else ORANGE
            d.line([(x1, cy), (xe, cy)], fill=col + (al,), width=6)
            d.polygon([(xe, cy - 16), (xe, cy + 16), (xe + 22, cy)], fill=col + (al,))
            aw = d.textlength(arrow, font=inter('Bold', 30)); d.text(((x1 + x2) / 2 - aw / 2, cy - 56), arrow, font=inter('Bold', 30), fill=col + (al,))
    elif t == 'blocks':
        # rows of labelled boxes; edges [a,b,label?] drawn as animated arrows; optional moving packet
        bh = el.get('bh', 130); vg = el.get('vgap', 110); per = el.get('per', 0.35)
        pos = {}; order = []
        for r, row in enumerate(el['rows']):
            n = len(row); gap = el.get('hgap', 90); bw = (RIGHT - LEFT - gap * (n - 1)) / n
            for c, name in enumerate(row):
                x0 = LEFT + c * (bw + gap); yb = y0 + r * (bh + vg)
                pos[name] = (x0, yb, x0 + bw, yb + bh); order.append(name)
        hot = set(el.get('hot', []))
        for i, name in enumerate(order):
            ba = ease((tloc - i * per) / 0.3)
            if ba <= 0: continue
            al = int(255 * ba); x0, yb, x1, yb1 = pos[name]
            d.rounded_rectangle((x0, yb, x1, yb1), 20, fill=((70, 36, 18) if name in hot else (21, 34, 54)) + (al,), outline=(ORANGE if name in hot else (52, 72, 100)) + (al,), width=3)
            lbl, sub = (name + '|').split('|')[:2]
            fs = 40 if (x1 - x0) > 300 else 32
            f1 = inter('Bold', fs)
            while d.textlength(lbl, font=f1) > (x1 - x0) - 24 and fs > 20: fs -= 2; f1 = inter('Bold', fs)
            tw = d.textlength(lbl, font=f1); ty = yb + (bh - fs) / 2 - (14 if sub else 4)
            d.text((x0 + (x1 - x0 - tw) / 2, ty), lbl, font=f1, fill=INK + (al,))
            if sub:
                f2 = font(MONO, 24); sw = d.textlength(sub, font=f2)
                d.text((x0 + (x1 - x0 - sw) / 2, ty + fs + 8), sub, font=f2, fill=DIM + (al,))
        t_edges = len(order) * per + 0.2
        def anchor(a, b):
            ax0, ay0, ax1, ay1 = pos[a]; bx0, by0, bx1, by1 = pos[b]
            acx, acy = (ax0 + ax1) / 2, (ay0 + ay1) / 2; bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
            if abs(acy - bcy) < 5:  # same row
                return ((ax1, acy), (bx0, bcy)) if acx < bcx else ((ax0, acy), (bx1, bcy))
            return ((acx, ay1 if acy < bcy else ay0), (bcx, by0 if acy < bcy else by1))
        for j, e in enumerate(el.get('edges', [])):
            a, b = e[0], e[1]; lab = e[2] if len(e) > 2 else ''
            ba = ease((tloc - t_edges - j * 0.25) / 0.35)
            if ba <= 0: continue
            (sx, sy), (ex, ey) = anchor(a, b); al = int(255 * min(1, ba * 1.5))
            mx, my = sx + (ex - sx) * ba, sy + (ey - sy) * ba
            d.line([(sx, sy), (mx, my)], fill=ORANGE + (al,), width=5)
            L = math.hypot(ex - sx, ey - sy) or 1; ux, uy = (ex - sx) / L, (ey - sy) / L
            if ba > 0.95:
                d.polygon([(ex, ey), (ex - 20 * ux - 12 * uy, ey - 20 * uy + 12 * ux), (ex - 20 * ux + 12 * uy, ey - 20 * uy - 12 * ux)], fill=ORANGE + (al,))
            if lab and ba > 0.6:
                fl = inter('SemiBold', 26); lw = d.textlength(lab, font=fl)
                lx, ly = (sx + ex) / 2, (sy + ey) / 2
                if abs(sy - ey) < 5: d.text((lx - lw / 2, ly - 40), lab, font=fl, fill=(240, 200, 170, al))
                else: d.text((lx + 14, ly - 14), lab, font=fl, fill=(240, 200, 170, al))
            if el.get('packets') and ba >= 1:
                ph = ((tloc - t_edges) * 0.6 + j * 0.37) % 1.0
                px, py = sx + (ex - sx) * ph, sy + (ey - sy) * ph
                d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 220, 160, 255))
    ctx.img.paste(layer, (0, 0), layer)

def layout(beat, d):
    ms = [measure(el, d) for el in beat['els']]
    total = sum(h for h, _ in ms) + 44 * (len(ms) - 1)
    y = max(290, int(880 - total / 2)); items = []
    for i, (el, (h, info)) in enumerate(zip(beat['els'], ms)):
        items.append((el, y, info, el.get('at', 0.25 + i * 0.55)))
        y += h + 44
    if y - 44 > 1500: raise ValueError(f'beat content too tall: ends at y={y-44} (max 1500)')
    return items

def progress(d, idx, n):
    seg = (RIGHT - LEFT - (n - 1) * 10) / n
    for i in range(n):
        x = LEFT + i * (seg + 10)
        d.rounded_rectangle((x, 100, x + seg, 108), 4, fill=ORANGE if i <= idx else (40, 55, 78))

def render(beats, out, footer='lowlevellabs.in'):
    bg = make_bg(); dd = ImageDraw.Draw(bg)
    tmp = out[:-4] + '.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = len(beats)
    for bi, beat in enumerate(beats):
        base = bg.copy(); bd = ImageDraw.Draw(base); progress(bd, bi, n)
        items = layout(beat, bd)
        last_anim = max(at + max(1.2, len(el.get('lines', el.get('items', []))) * el.get('per', 0.6) + 0.5, len(el.get('edges', [])) * 0.3 + sum(len(r) for r in el.get('rows', [])) * el.get('per', 0.35) + 1.0) for el, y, info, at in items)
        if any(el.get('packets') for el, *_ in items): last_anim = 1e9
        nfr = int(round(beat['dur'] * FPS)); still = None
        for fi in range(nfr):
            t = fi / FPS
            if t > last_anim and still is not None:
                pr.stdin.write(still); continue
            img = base.copy(); ctx = Ctx(img)
            for el, y, info, at in items:
                draw_el(el, ctx, y, info, (t - at) / 0.35, t - at)
            # fade in from previous beat
            if t < 0.12 and bi: img = Image.blend(Image.new('RGB', (W, H), NAVY), img, 0.4 + 0.6 * t / 0.12)
            b = img.tobytes()
            if t > last_anim: still = b
            pr.stdin.write(b)
    pr.stdin.close(); rc = pr.wait()
    if rc == 0: os.replace(tmp, out)
    return rc

def frame(beats, bi, t, path):
    bg = make_bg(); base = bg.copy(); bd = ImageDraw.Draw(base); progress(bd, bi, len(beats))
    img = base.copy(); ctx = Ctx(img)
    for el, y, info, at in layout(beats[bi], bd): draw_el(el, ctx, y, info, (t - at) / 0.35, t - at)
    img.save(path)
