# Builds the sample data of curved_image_tracking/ (own rendering of two public-domain / CC0 images):
#
#   label_proverbs.jpg        the flat label (1120 x 640 px = 14 x 8 cm at 80 px/cm), a crop of Pieter Bruegel the
#                             Elder's "Netherlandish Proverbs" (1559, public domain; Google Art Project scan, Wikimedia Commons)
#   cylinder_label.mp4        a synthetic 14 s clip (640x480, 30 fps, loops seamlessly): the label wrapped around a drink
#                             can (r = 3.3 cm, 12 cm tall) standing on a walnut desk (Poly Haven "Natural walnut veneer",
#                             CC0), seen by a moving 60 degree pinhole camera; ray-traced with 2x2 supersampling, two
#                             motion-blur sub-frames, shadow, soft light, sensor noise, H.264
#   cylinder_label_gt.json    the true camera pose of every frame (rvec / tvec, model -> camera, OpenCV convention)
#   printable_label_can.pdf, printable_label_bottle.pdf
#                             A4 pages with the label at its printed size for a can (14 x 8 cm, r 3.3 cm) and for a
#                             bottle (17.5 x 10 cm, r 4 cm), with cut marks
#
# usage: python3 -I curved_label_gen.py PROVERBS.jpg WALNUT.jpg OUT_DIR
#   PROVERBS.jpg: https://commons.wikimedia.org/wiki/File:Pieter_Brueghel_the_Elder_-_The_Dutch_Proverbs_-_Google_Art_Project.jpg
#                 (the 2400 px wide thumbnail is enough)
#   WALNUT.jpg:   https://commons.wikimedia.org/wiki/File:Natural_walnut_veneer_diff_8k_(JPG).jpg (2400 px thumbnail)
# needs numpy, opencv-python, Pillow and ffmpeg on the PATH.
#
# Model frame (cm, the same as in the page): y runs down the can axis, the origin is on the axis at the label's
# vertical middle. Label pixel (u, v) in cm (0..14, 0..8) is the 3D point
#   theta = (u - 7) / r,   X = r sin(theta),   Y = v - 4,   Z = -r cos(theta)
# so the label centre faces -z, the camera's side when the pose is the identity. The desk is the plane Y = +6.
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image

PROVERBS, WALNUT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

# ---------------- the label ----------------
LW, LH, PXCM = 14.0, 8.0, 80                       # label 14 x 8 cm, stored at 80 px per cm
src = cv2.imread(PROVERBS)
h0, w0 = src.shape[:2]
ch = int(round(w0 * LH / LW))                       # full width, a horizontal band (aspect 1.75)
y0 = int(round(h0 * 0.47 - ch / 2))                 # middle band: the crowded village square
band = src[y0:y0 + ch]
label = cv2.resize(band, (int(LW * PXCM), int(LH * PXCM)), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(OUT, 'label_proverbs.jpg'), label, [cv2.IMWRITE_JPEG_QUALITY, 90])

# ---------------- printable labels (PDF, A4 at 300 dpi) ----------------
def printable(width_cm, radius_cm, name, title):
    dpi = 300; px = lambda cm: int(round(cm / 2.54 * dpi))
    page = np.full((px(29.7), px(21.0), 3), 255, np.uint8)
    w, h = px(width_cm), px(width_cm * LH / LW)
    big = cv2.resize(cv2.cvtColor(band, cv2.COLOR_BGR2RGB), (w, h), interpolation=cv2.INTER_AREA)
    x0, y0 = (page.shape[1] - w) // 2, px(4.0)
    page[y0:y0 + h, x0:x0 + w] = big
    for (x, y) in [(x0, y0), (x0 + w, y0), (x0, y0 + h), (x0 + w, y0 + h)]:   # cut marks
        for dx, dy in [(1, 0), (0, 1)]:
            for s in (-1, 1):
                a = (x + s * dx * px(0.3), y + s * dy * px(0.3)); b = (x + s * dx * px(1.0), y + s * dy * px(1.0))
                cv2.line(page, a, b, (0, 0, 0), 2)
    img = Image.fromarray(page)
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(img)
    try: font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 40)
    except Exception: font = ImageFont.load_default()
    lines = [title,
             f'Print at 100 % (no "fit to page"). Label: {width_cm:g} x {width_cm * LH / LW:g} cm. Check the width with a ruler',
             f'and enter the measured value on the page. Wrap it around a cylinder of radius {radius_cm:g} cm '
             f'(circumference {2 * math.pi * radius_cm:.1f} cm),',
             'picture side out, without gaps or bulges; tape the ends. A matte print tracks better than a glossy one.',
             'Picture: Pieter Bruegel the Elder, "Netherlandish Proverbs" (1559), public domain, via Wikimedia Commons.']
    for i, t in enumerate(lines):
        d.text((x0, y0 + h + px(1.6) + i * 60), t, fill=(40, 40, 40), font=font)
    img.save(os.path.join(OUT, name), 'PDF', resolution=dpi, quality=88)
printable(14.0, 3.3, 'printable_label_can.pdf', 'Curved image tracking: label for a drink can (r = 3.3 cm)')
printable(17.5, 4.0, 'printable_label_bottle.pdf', 'Curved image tracking: label for a bottle (r = 4 cm)')

# ---------------- the scene ----------------
W, H, FPS, SECONDS = 640, 480, 30, 14
F = (W / 2) / math.tan(math.radians(30))             # 60 degree horizontal field of view
CX, CY = (W - 1) / 2, (H - 1) / 2
R_CAN, Y_TOP, Y_BOT = 3.3, -6.0, 6.0                 # the can: radius 3.3 cm, 12 cm tall, label 8 cm in the middle
LIGHT = np.array([-0.45, -0.80, -0.40]); LIGHT /= np.linalg.norm(LIGHT)   # towards the light (up, left, front)

lab_rgb = cv2.resize(label, (int(LW * 40), int(LH * 40)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
lab_rgb = lab_rgb ** 2.2                             # sRGB -> linear (roughly)
desk = cv2.imread(WALNUT).astype(np.float32) / 255
desk = cv2.resize(desk, (2048, 2048), interpolation=cv2.INTER_AREA) ** 2.2
DESK_CM = 80.0                                       # the texture tile covers 60 x 60 cm (tileable texture)
desk_pyr = [desk]
while desk_pyr[-1].shape[0] > 16: desk_pyr.append(cv2.pyrDown(desk_pyr[-1]))

def pose(t):
    """camera at time t (s): world (= model) -> camera rotation R and translation tv; periodic over SECONDS"""
    w = 2 * math.pi / SECONDS
    az = 2.0 * math.sin(w * t)                                   # around the can: +-115 degrees
    el = 0.70 + 0.13 * math.sin(2 * w * t + 0.4)                 # 32..47 degrees above the label middle
    dist = 22.0 + 3.5 * math.sin(3 * w * t + 1.0)                # 18.5..25.5 cm
    roll = 0.12 * math.sin(2 * w * t + 2.0)
    target = np.array([1.2 * math.sin(3 * w * t + 0.3), 0.8 * math.sin(4 * w * t + 1.1), 0.0])
    C = target + dist * np.array([math.cos(el) * math.sin(az), -math.sin(el), -math.cos(el) * math.cos(az)])
    f = target - C; f /= np.linalg.norm(f)
    x = np.cross([0, 1, 0], f); x /= np.linalg.norm(x)
    y = np.cross(f, x)
    xr = math.cos(roll) * x + math.sin(roll) * y; yr = -math.sin(roll) * x + math.cos(roll) * y
    R = np.stack([xr, yr, f])
    return R, -R @ C, C

def sample(img, u, v, wrap):
    """bilinear lookup of img at pixel coordinates u, v (arrays)"""
    mode = cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE
    u = u.ravel().astype(np.float32); v = v.ravel().astype(np.float32); n = len(u); k = -(-n // 1024) * 1024
    u = np.pad(u, (0, k - n)).reshape(-1, 1024); v = np.pad(v, (0, k - n)).reshape(-1, 1024)   # remap wants < 32767 rows
    return cv2.remap(img, u, v, cv2.INTER_LINEAR, borderMode=mode).reshape(k, -1)[:n]

def render(t, ss=2):
    R, tv, C = pose(t)
    # rays of a ss x ss grid of samples per pixel
    o = (np.arange(ss) + 0.5) / ss - 0.5
    px = (np.arange(W)[None, :, None, None] + o[None, None, None, :]).repeat(H, 0).repeat(ss, 2)
    py = (np.arange(H)[:, None, None, None] + o[None, None, :, None]).repeat(W, 1).repeat(ss, 3)
    px = px.reshape(H, W * ss * ss); py = py.reshape(H, W * ss * ss)
    d = np.stack([(px - CX) / F, (py - CY) / F, np.ones_like(px)], -1) @ R          # world directions (R^T d)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    dx, dy, dz = d[..., 0], d[..., 1], d[..., 2]
    INF = 1e9
    # cylinder side x^2 + z^2 = r^2 (outside, nearest root)
    a = dx * dx + dz * dz; b = 2 * (C[0] * dx + C[2] * dz); c = C[0] ** 2 + C[2] ** 2 - R_CAN ** 2
    disc = b * b - 4 * a * c
    tc = np.where(disc > 0, (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a + 1e-12), INF)
    yc = C[1] + tc * dy
    tc = np.where((tc > 0) & (yc >= Y_TOP) & (yc <= Y_BOT), tc, INF)
    # top cap (y = Y_TOP) and desk (y = Y_BOT)
    tt = np.where(dy > 0, (Y_TOP - C[1]) / np.where(dy > 0, dy, 1), INF)
    xt, zt = C[0] + tt * dx, C[2] + tt * dz
    tt = np.where((tt > 0) & (xt * xt + zt * zt <= R_CAN ** 2), tt, INF)
    td = np.where(dy > 1e-6, (Y_BOT - C[1]) / np.where(dy > 1e-6, dy, 1), INF)
    tmin = np.minimum(np.minimum(tc, tt), td)
    out = np.zeros(d.shape, np.float32)
    P = C + tmin[..., None] * d
    view = -d
    # --- desk ---
    m = (td == tmin) & (td < INF)
    if m.any():
        Pd = P[m]
        # mip level from the pixel footprint (cm per pixel on the desk), so far-away wood is not aliased
        foot = tmin[m] / F / np.maximum(0.05, dy[m]) / ss
        lvl = np.clip(np.log2(np.maximum(foot * desk.shape[0] / DESK_CM, 1e-6)), 0, len(desk_pyr) - 1)
        col = np.zeros((Pd.shape[0], 3), np.float32)
        l0 = np.floor(lvl).astype(int)
        for L in range(len(desk_pyr)):
            sel = (l0 == L) | (l0 + 1 == L)
            if not sel.any(): continue
            img = desk_pyr[L]; s = img.shape[0] / DESK_CM
            u = ((Pd[sel, 0] + 13.0) * s).reshape(-1, 1); v = ((Pd[sel, 2] + 7.0) * s).reshape(-1, 1)
            cl = sample(img, u, v, True).reshape(-1, 3)
            wgt = np.where(l0[sel] == L, 1 - (lvl[sel] - l0[sel]), lvl[sel] - l0[sel])[:, None]
            col[sel] += wgt * cl
        # light: soft falloff away from a lamp, shadow of the can (ray towards the light hits the cylinder)
        r2 = (Pd[:, 0] + 15) ** 2 + (Pd[:, 2] + 10) ** 2
        lamp = 0.50 + 0.45 * np.exp(-r2 / 2500.0)
        # shadow: the ray from the desk point towards the light passes the can axis at horizontal distance `miss`
        # (at ray parameter s); a soft edge of +-0.4 cm stands for the penumbra of a lamp of finite size
        ox, oz, ly = Pd[:, 0], Pd[:, 2], LIGHT
        a2 = ly[0] ** 2 + ly[2] ** 2
        s = -(ox * ly[0] + oz * ly[2]) / a2
        miss = np.hypot(ox + s * ly[0], oz + s * ly[2])
        hy = Y_BOT + s * ly[1]                                            # height of the ray there
        inside = (s > 0) & (hy >= Y_TOP)
        shadow = np.clip((R_CAN + 0.4 - miss) / 0.8, 0, 1) * inside
        shade = 1 - 0.62 * shadow
        ring = np.sqrt(ox ** 2 + oz ** 2) - R_CAN                       # contact shadow around the base
        shade = shade * (1 - 0.45 * np.exp(-np.maximum(ring, 0) / 0.6))
        out[m] = col * (lamp * shade)[:, None]
    # --- can side ---
    m = (tc == tmin) & (tc < INF)
    if m.any():
        Pc = P[m]; n = np.stack([Pc[:, 0] / R_CAN, np.zeros(len(Pc)), Pc[:, 2] / R_CAN], -1)
        theta = np.arctan2(Pc[:, 0], -Pc[:, 2])
        u = theta * R_CAN + LW / 2; v = Pc[:, 1] + LH / 2
        onlab = (u >= 0) & (u <= LW) & (v >= 0) & (v <= LH)
        base = np.tile(np.array([0.10, 0.045, 0.02], np.float32), (len(Pc), 1))   # can paint, dark blue (BGR, linear)
        if onlab.any():
            s = lab_rgb.shape[1] / LW
            base[onlab] = sample(lab_rgb, (u[onlab] * s - 0.5).reshape(-1, 1), (v[onlab] * s - 0.5).reshape(-1, 1), False).reshape(-1, 3)
        ndl = np.clip(n @ LIGHT, 0, 1)
        hvec = LIGHT[None] + view[m]; hvec /= np.linalg.norm(hvec, axis=-1, keepdims=True)
        spec = np.clip(np.sum(n * hvec, -1), 0, 1)
        gloss = np.where(onlab, 0.15 * spec ** 40, 0.6 * spec ** 60 + 0.08 * spec ** 6)
        amb = 0.28 + 0.10 * (1 - np.abs(n[:, 0]))
        lit = base * (amb + 0.75 * ndl)[:, None] + gloss[:, None]
        out[m] = lit
    # --- top cap ---
    m = (tt == tmin) & (tt < INF)
    if m.any():
        Pt = P[m]; rr = np.sqrt(Pt[:, 0] ** 2 + Pt[:, 2] ** 2)
        g = 0.55 + 0.1 * np.cos(rr * 9.0) * (rr > 2.6) - 0.15 * ((rr > 2.75) & (rr < 2.95))
        n = np.array([0, -1, 0.0])
        ndl = max(0.0, float(n @ LIGHT))
        out[m] = (g * (0.3 + 0.55 * ndl))[:, None] * np.array([1.0, 1.0, 1.02], np.float32)
    img = out.reshape(H, W, ss, ss, 3).mean((2, 3))
    return img, R, tv

def to_srgb(lin):
    return np.clip(lin, 0, 1) ** (1 / 2.2)

frames = SECONDS * FPS
if os.environ.get('PREVIEW'):                          # PREVIEW=0,100,200: write a few frames as PNG and stop
    for i in map(int, os.environ['PREVIEW'].split(',')):
        cv2.imwrite(os.path.join(OUT, f'preview_{i}.png'), np.clip(to_srgb(render(i / FPS)[0]) * 255, 0, 255).astype(np.uint8))
    sys.exit(0)
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-g', '30', '-movflags', '+faststart', os.path.join(OUT, 'cylinder_label.mp4')], stdin=subprocess.PIPE)
gt = {'description': 'True camera pose of every frame of cylinder_label.mp4 (model -> camera, OpenCV convention, cm). '
                     'Model frame: y down the can axis, origin on the axis at the label middle; label pixel (u, v) in cm '
                     '-> (r sin(theta), v - h/2, -r cos(theta)), theta = (u - w/2) / r.',
      'width': W, 'height': H, 'fps': FPS, 'fx': F, 'fy': F, 'cx': CX, 'cy': CY,
      'radius_cm': R_CAN, 'label_width_cm': LW, 'label_height_cm': LH, 'can_top_cm': Y_TOP, 'can_bottom_cm': Y_BOT,
      'frames': []}
for i in range(frames):
    t = i / FPS
    acc = None
    for dt in (-0.25 / FPS, 0.25 / FPS):          # two sub-frames: a half-frame shutter (motion blur)
        img, _, _ = render(t + dt)
        acc = img if acc is None else acc + img
    img = acc / 2
    R, tv, _ = pose(t)
    srgb = to_srgb(img)
    srgb = cv2.GaussianBlur(srgb, (0, 0), 0.5)                       # lens softness
    srgb = srgb + rng.normal(0, 0.012, srgb.shape).astype(np.float32)  # sensor noise
    rgb8 = np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)
    ff.stdin.write(rgb8.tobytes())
    rv, _ = cv2.Rodrigues(R)
    gt['frames'].append({'rvec': [round(float(x), 7) for x in rv.ravel()], 'tvec': [round(float(x), 5) for x in tv]})
    if i % 30 == 0: print('frame', i, flush=True)
ff.stdin.close(); ff.wait()
with open(os.path.join(OUT, 'cylinder_label_gt.json'), 'w') as fh: json.dump(gt, fh, separators=(',', ':'))
print('done')
