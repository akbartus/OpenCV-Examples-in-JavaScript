# Builds the sample clip of invisibility_cloak/ (own rendering, MIT like the rest of the repo):
#
#   red_vehicle_street.mp4    a synthetic 10 s clip (640x360, 30 fps, H.264, no audio) seen by a FIXED camera standing
#                             on the near pavement of a city street: 2.5 s of empty street (the page builds its
#                             background plate from them), then a red single-deck bus crosses from left to right in
#                             the far lane, a small red hatchback crosses from right to left in the near lane, and
#                             finally a white van (NOT red, so it must stay visible) crosses in the far lane.
#                             Ray-traced boxes / discs / cylinders with 2x2 supersampling, sun + sky light, soft
#                             vehicle shadows (4 jittered sun rays) and contact shadows, three motion-blur sub-frames
#                             (half-frame shutter), a slight lighting flicker, lens softness, sensor noise, H.264.
#                             The vehicles have no brand, logo, lettering or number plate; the buildings no signs.
#
# Textures (all CC0, Poly Haven, https://polyhaven.com/license; the 2k diffuse JPGs):
#   ASPHALT   "Asphalt 02" by Rob Tuytel                              https://polyhaven.com/a/asphalt_02
#   PAVEMENT  "Concrete Pavement" by Charlotte Baglioni                 https://polyhaven.com/a/concrete_pavement
#   WALL_A    "Concrete Wall 008" by Charlotte Baglioni, Dario Barresi https://polyhaven.com/a/concrete_wall_008
#   WALL_B    "Beige Wall 001" by Dimitrios Savva, Rico Cilliers        https://polyhaven.com/a/beige_wall_001
#   TILES     "Concrete Tile Facade" by Charlotte Baglioni              https://polyhaven.com/a/concrete_tile_facade
#   (download: https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/<id>/<id>_diff_2k.jpg)
# Everything else (windows, shop fronts, sky, vehicles, lamp posts, road markings) is procedural.
# None of the textures contains red, so nothing in the background is "cloak coloured".
#
# usage: python3 -I cloak_clip_gen.py ASPHALT.jpg PAVEMENT.jpg WALL_A.jpg WALL_B.jpg TILES.jpg OUT_DIR
#        (PREVIEW=0,120,200 python3 ... writes those frames as PNG instead of the video)
# needs numpy, opencv-python and ffmpeg on the PATH. The output is deterministic (fixed seeds).
#
# World frame (metres): x to the right, y up, z away from the camera. The camera stands at (0, 1.5, 0) and looks
# along +z (pinhole, 60 degree horizontal field of view). Near kerb at z = 4, road 4..14 (near lane centre 6.5,
# far lane centre 11.5), far pavement 14..17.5, building fronts at z = 17.5.
import sys, os, math, subprocess
import numpy as np, cv2

ASPHALT, PAVEMENT, WALL_A, WALL_B, TILES, OUT = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)

W, H, FPS, SECONDS, SS = 640, 360, 30, 10, 2
F = (W / 2) / math.tan(math.radians(30))
CX, CY = (W - 1) / 2, (H - 1) / 2
CAM = np.array([0.0, 1.5, 0.0], np.float32)
PITCH = math.radians(2.5)                                    # looking slightly up
SUN = np.array([-0.55, 0.75, -0.45]); SUN /= np.linalg.norm(SUN)   # towards the sun: up, left, behind the camera
SUN_I, SKY_I = 2.3, 0.55                                     # sun and sky (ambient) intensity
INF = np.float32(1e9)
EPS = 1e-4

# ---------------- textures (linear RGB, mip pyramids) ----------------
def load_tex(path, size_m):
    img = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    img = img ** 2.2
    pyr = [img]
    while pyr[-1].shape[0] > 8: pyr.append(cv2.pyrDown(pyr[-1]))
    return {'pyr': pyr, 'm': size_m}
TEX = {'asphalt': load_tex(ASPHALT, 3.0), 'pave': load_tex(PAVEMENT, 1.8), 'wallA': load_tex(WALL_A, 2.71),
       'wallB': load_tex(WALL_B, 3.0), 'tiles': load_tex(TILES, 2.09)}

def remap(img, u, v):
    """bilinear, wrapping lookup of img at pixel coordinates u, v (1-D arrays)"""
    n = len(u); k = -(-n // 1024) * 1024
    u = np.pad(u.astype(np.float32), (0, k - n)).reshape(-1, 1024); v = np.pad(v.astype(np.float32), (0, k - n)).reshape(-1, 1024)
    return cv2.remap(img, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).reshape(k, -1)[:n]

def tex(name, u, v, foot):
    """texture `name` at surface coordinates u, v (m); foot = size of the pixel footprint on the surface (m)"""
    T = TEX[name]; pyr = T['pyr']
    out = np.zeros((len(u), 3), np.float32)
    if len(u) == 0: return out
    lvl = np.clip(np.log2(np.maximum(foot * pyr[0].shape[0] / T['m'], 1e-6)), 0, len(pyr) - 1)
    l0 = np.floor(lvl).astype(int)
    for L in range(len(pyr)):
        sel = (l0 == L) | (l0 + 1 == L)
        if not sel.any(): continue
        s = pyr[L].shape[0] / T['m']
        c = remap(pyr[L], u[sel] * s, v[sel] * s).reshape(-1, 3)
        wgt = np.where(l0[sel] == L, 1 - (lvl[sel] - l0[sel]), lvl[sel] - l0[sel])[:, None]
        out[sel] += wgt * c
    return out

def h2(a, b, seed=0):
    """deterministic hash of two integer arrays -> 0..1"""
    x = (a.astype(np.int64) * 73856093) ^ (b.astype(np.int64) * 19349663) ^ (seed * 83492791)
    x = (x ^ (x >> 13)) * 1274126177
    return ((x ^ (x >> 16)) & 0xFFFF).astype(np.float32) / 65535

# smooth value noise for clouds and grime
_rng = np.random.default_rng(5)
NOISE = cv2.GaussianBlur(_rng.random((256, 256)).astype(np.float32), (0, 0), 6)
NOISE = (NOISE - NOISE.min()) / (NOISE.max() - NOISE.min())
def noise(u, v):
    return remap(NOISE[..., None].repeat(3, 2), u, v)[:, 0]

# ---------------- sky and environment (for reflections) ----------------
def sky(d):
    e = np.clip(d[:, 1], 0, 1)
    hor = np.array([0.62, 0.70, 0.80], np.float32); zen = np.array([0.18, 0.34, 0.72], np.float32)
    c = hor + (zen - hor) * (np.sqrt(e))[:, None]
    az = np.arctan2(d[:, 0], d[:, 2])
    cl = noise(az * 120 + 40, 60 / (e + 0.15))
    cl = np.clip((cl - 0.45) * 3, 0, 1) * 0.55
    return c * (1 - cl[:, None]) + cl[:, None] * np.array([0.85, 0.86, 0.88], np.float32)

def env(d):
    """what a reflecting surface sees: sky above, the (unmodelled) street and buildings behind the camera below"""
    s = sky(np.maximum(d, [-1, 0, -1]))
    k = np.clip((d[:, 1] - 0.02) / 0.25, 0, 1)[:, None]
    street = np.array([0.10, 0.10, 0.10], np.float32) + 0.05 * (d[:, 1:2] > -0.2)
    return street * (1 - k) + s * k

def fresnel(cos, f0):
    return f0 + (1 - f0) * (1 - np.clip(cos, 0, 1)) ** 5

# ---------------- primitive intersections (N rays O + t D) ----------------
def hit_box(O, D, lo, hi):
    """entry distance and face (axis 0..2, sign -1/+1 of the outward normal); INF if missed"""
    inv = 1 / np.where(np.abs(D) < 1e-9, 1e-9, D)
    t1 = (lo - O) * inv; t2 = (hi - O) * inv
    tn = np.minimum(t1, t2); tf = np.maximum(t1, t2)
    tnear = tn.max(1); tfar = tf.min(1)
    ok = (tnear <= tfar) & (tnear > EPS)
    axis = tn.argmax(1)
    sign = -np.sign(np.take_along_axis(D, axis[:, None], 1)[:, 0])
    return np.where(ok, tnear, INF).astype(np.float32), axis, sign

def hit_box_any(O, D, lo, hi):
    inv = 1 / np.where(np.abs(D) < 1e-9, 1e-9, D)
    t1 = (lo - O) * inv; t2 = (hi - O) * inv
    tnear = np.minimum(t1, t2).max(1); tfar = np.maximum(t1, t2).min(1)
    return (tnear <= tfar) & (tfar > EPS)

def hit_vcyl(O, D, x, z, r, y0, y1):
    a = D[:, 0] ** 2 + D[:, 2] ** 2; ox = O[:, 0] - x; oz = O[:, 2] - z
    b = 2 * (ox * D[:, 0] + oz * D[:, 2]); c = ox ** 2 + oz ** 2 - r * r
    disc = b * b - 4 * a * c
    t = (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a + 1e-12)
    y = O[:, 1] + t * D[:, 1]
    return np.where((disc > 0) & (t > EPS) & (y >= y0) & (y <= y1), t, INF).astype(np.float32)

def hit_zdisc(O, D, zc, cx, cy, r, ymin=-1e9):
    """disc in the plane z = zc, centre (cx, cy), radius r, clipped to y >= ymin"""
    t = (zc - O[:, 2]) / np.where(np.abs(D[:, 2]) < 1e-9, 1e-9, D[:, 2])
    x = O[:, 0] + t * D[:, 0]; y = O[:, 1] + t * D[:, 1]
    return np.where((t > EPS) & ((x - cx) ** 2 + (y - cy) ** 2 <= r * r) & (y >= ymin), t, INF).astype(np.float32)

# ---------------- camera rays ----------------
o = (np.arange(SS) + 0.5) / SS - 0.5
px = (np.arange(W)[None, :, None, None] + o[None, None, None, :]).repeat(H, 0).repeat(SS, 2).reshape(-1)
py = (np.arange(H)[:, None, None, None] + o[None, None, :, None]).repeat(W, 1).repeat(SS, 3).reshape(-1)
d = np.stack([(px - CX) / F, -(py - CY) / F, np.ones_like(px)], -1)
cp, sp = math.cos(PITCH), math.sin(PITCH)
d = np.stack([d[:, 0], d[:, 1] * cp + d[:, 2] * sp, -d[:, 1] * sp + d[:, 2] * cp], -1)
D = (d / np.linalg.norm(d, axis=1, keepdims=True)).astype(np.float32)
N_RAYS = len(D)
O = np.broadcast_to(CAM, D.shape).astype(np.float32)

# ---------------- the static street ----------------
Z_KERB_N, Z_KERB_F, Z_FRONT, KERB_H = 4.0, 14.0, 17.5, 0.13
# buildings: (x0, x1, z0, height, wall texture, ground-floor fascia texture, window module, seed)
BUILDINGS = [(-40.0, -2.6, Z_FRONT, 13.0, 'wallA', 'tiles', 2.7, 1),
             (-2.6, -0.4, Z_FRONT + 7.0, 9.5, 'wallA', None, 2.2, 2),       # behind a gap between two buildings
             (-0.4, 6.8, Z_FRONT, 6.6, 'wallB', 'tiles', 2.4, 3),           # a low one: sky above it
             (6.8, 40.0, Z_FRONT - 0.4, 12.2, 'tiles', 'wallA', 3.0, 4)]
STATIC_BOXES = [('pave', np.array([-60, 0, -5.0]), np.array([60, KERB_H, Z_KERB_N])),
                ('pave', np.array([-60, 0, Z_KERB_F]), np.array([60, KERB_H, 60.0]))]
for i, (x0, x1, z0, h, *_r) in enumerate(BUILDINGS):
    STATIC_BOXES.append((('bld', i), np.array([x0, 0, z0]), np.array([x1, h, z0 + 20.0])))
POLES = [(-5.0, 15.0), (3.4, 15.0), (11.8, 15.0)]                  # lamp posts on the far pavement (x, z)
POLE_R, POLE_H = 0.07, 5.2

def static_scene(O, D):
    """nearest static hit: t, material id (-1 sky, 0 road, 1.. boxes, 100+ poles), face axis and sign"""
    t = np.full(len(D), INF, np.float32); mat = np.full(len(D), -1, np.int32)
    axis = np.zeros(len(D), np.int64); sign = np.zeros(len(D), np.float32)
    tg = np.where(D[:, 1] < -1e-6, -O[:, 1] / np.where(D[:, 1] < -1e-6, D[:, 1], -1), INF)   # road y = 0
    m = (tg > EPS) & (tg < t); t[m] = tg[m]; mat[m] = 0; axis[m] = 1; sign[m] = 1
    for k, (_, lo, hi) in enumerate(STATIC_BOXES):
        tb, ax, sg = hit_box(O, D, lo, hi)
        m = tb < t; t[m] = tb[m]; mat[m] = 1 + k; axis[m] = ax[m]; sign[m] = sg[m]
    for k, (x, z) in enumerate(POLES):
        tc = hit_vcyl(O, D, x, z, POLE_R, 0, POLE_H)
        m = tc < t; t[m] = tc[m]; mat[m] = 100 + k
    return t, mat, axis, sign

def static_blocked(P, L):
    """True where the ray from P towards L hits a static object (buildings, kerbs, poles)"""
    Ls = np.broadcast_to(L.astype(np.float32), P.shape)
    b = np.zeros(len(P), bool)
    for _, lo, hi in STATIC_BOXES: b |= hit_box_any(P, Ls, lo, hi)
    for x, z in POLES: b |= hit_vcyl(P, Ls, x, z, POLE_R, 0, POLE_H) < INF
    return b

def facade(P, n_axis, n_sign, foot, b):
    """albedo, glass mask, glass interior colour, glass normal of building b's wall at points P"""
    x0, x1, z0, h, wt, fas, mw, seed = BUILDINGS[b]
    u = np.where(n_axis == 2, P[:, 0] - x0, P[:, 2] - z0).astype(np.float32); v = P[:, 1]
    alb = tex(wt, u, v, foot) * (1.15 if wt == 'tiles' else 1.0)
    if wt == 'tiles': alb = alb * 1.6
    glass = np.zeros(len(P), bool); inter = np.zeros((len(P), 3), np.float32)
    G, FH = (4.0 if fas else 0.0), 3.2
    # upper floors: a grid of windows with light frames, a shadowed reveal (sun from the upper left) and blinds
    vv = v - G; fl = np.floor(vv / FH); fv = vv - fl * FH
    col = np.floor(u / mw); fu = u - col * mw
    ww, wh, sill = mw * 0.5, 1.65, 0.85
    inwin = (vv > 0) & (v < h - 1.0) & (np.abs(fu - mw / 2) < ww / 2) & (fv > sill) & (fv < sill + wh)
    frame = (v > G) & (v < h - 1.0) & (np.abs(fu - mw / 2) < ww / 2 + 0.07) & (fv > sill - 0.07) & (fv < sill + wh + 0.07) & ~inwin
    alb[frame] = np.array([0.55, 0.55, 0.53], np.float32)
    sillm = (v > G) & (np.abs(fu - mw / 2) < ww / 2 + 0.12) & (fv > sill - 0.16) & (fv < sill - 0.07) & (v < h - 1.0)
    alb[sillm] = np.array([0.42, 0.41, 0.39], np.float32)
    rnd = h2(fl, col, seed); rnd2 = h2(fl, col, seed + 7)
    blind = inwin & (fv > sill + wh * (1 - 0.8 * rnd)) & (rnd2 < 0.55)
    glass |= inwin & ~blind
    reveal = inwin & ((fv > sill + wh - 0.14) | (fu - (mw - ww) / 2 < 0.10))
    shade_ = np.ones(len(P), np.float32); shade_[reveal] = 0.45
    alb[blind] = (np.array([0.50, 0.48, 0.44], np.float32) * (0.85 + 0.3 * rnd2[blind, None]))
    inter[inwin] = (0.015 + 0.03 * rnd[inwin, None]) * np.array([1.0, 0.98, 0.95], np.float32)
    if fas:
        # ground floor: shop windows between pillars and a plain fascia band (no signs)
        sw = 4.0; cu = np.floor(u / sw); su = u - cu * sw
        shop = (v > 0.45) & (v < 2.95) & (su > 0.4) & (su < sw - 0.4)
        mull = shop & ((np.abs(su - sw / 2) < 0.03) | (np.abs(v - 2.35) < 0.03))
        alb[mull] = np.array([0.08, 0.08, 0.085], np.float32)
        sframe = (v > 0.38) & (v < 3.02) & (su > 0.33) & (su < sw - 0.33) & ~shop
        alb[sframe] = np.array([0.07, 0.07, 0.075], np.float32)
        gshop = shop & ~mull
        glass |= gshop
        r3 = h2(cu, cu * 0 + 3, seed)
        tone = np.stack([0.05 + 0.04 * r3, 0.05 + 0.035 * r3, 0.045 + 0.03 * r3], 1)
        shelves = 0.6 + 0.4 * (np.sin(v * 9.0 + r3 * 3) > 0.3)
        inter[gshop] = tone[gshop] * shelves[gshop, None]
        band = (v >= 3.05) & (v < 3.85)
        alb[band] = tex(fas, u[band] * 0.7, v[band], foot[band]) * (1.3 if fas == 'tiles' else 0.8)
        under = (v >= 2.95) & (v < 3.05) & ~sframe
        shade_[under] = 0.35
    corn = v > h - 0.35
    alb[corn] *= 1.25
    shade_[(v > h - 0.6) & ~corn] *= 0.6
    return alb * shade_[:, None], glass, inter

def shade_static(O, D):
    t, mat, axis, sign = static_scene(O, D)
    n = len(D); hit = mat >= 0
    P = O + np.minimum(t, 1e3)[:, None] * D
    Nrm = np.zeros((n, 3), np.float32)
    Nrm[np.arange(n), axis] = sign
    pm = mat >= 100                                   # pole normals
    if pm.any():
        for k, (x, z) in enumerate(POLES):
            s = mat == 100 + k
            Nrm[s] = np.stack([(P[s, 0] - x) / POLE_R, np.zeros(s.sum()), (P[s, 2] - z) / POLE_R], 1)
    cosv = np.abs(np.sum(Nrm * D, 1))
    foot = t / (F * SS) / np.maximum(cosv, 0.08)
    alb = np.zeros((n, 3), np.float32); glass = np.zeros(n, bool); inter = np.zeros((n, 3), np.float32)
    spec_k = np.zeros(n, np.float32)
    # road: asphalt, worn white markings (dashed centre line, edge lines), darker wheel tracks
    m = mat == 0
    if m.any():
        x, z = P[m, 0], P[m, 2]
        a = tex('asphalt', x, z, foot[m]) * 0.85
        track = np.exp(-((z - 6.5 - 0.8) % 3.5 - 0) ** 2 / 0.2) * 0
        lane = np.clip(1 - np.abs(z - 9.0) / 0.06, 0, 1) * (((x + 100) % 6.0) < 3.0)
        edge = np.clip(1 - np.abs(z - 4.35) / 0.05, 0, 1) + np.clip(1 - np.abs(z - 13.65) / 0.05, 0, 1)
        paint = np.clip(lane + edge, 0, 1) * (0.75 + 0.25 * noise(x * 40, z * 40))
        tracks = sum(np.exp(-((z - zc) / 0.35) ** 2) for zc in (5.6, 7.4, 10.6, 12.4))
        a = a * (1 - 0.12 * tracks[:, None])
        a = a * (1 - paint[:, None]) + paint[:, None] * np.array([0.60, 0.60, 0.57], np.float32)
        alb[m] = a; spec_k[m] = 0.02
    for k, (kind, lo, hi) in enumerate(STATIC_BOXES):
        m = mat == 1 + k
        if not m.any(): continue
        if kind == 'pave':
            top = axis[m] == 1
            uu = np.where(top, P[m, 0], P[m, 0]); vv = np.where(top, P[m, 2], P[m, 1] * 3)
            a = tex('pave', uu, vv, foot[m])
            a[~top] = a[~top].mean(1, keepdims=True) * 1.25           # kerb stones: lighter, grey
            alb[m] = a
        else:
            alb[m], g, ii = facade(P[m], axis[m], sign[m], foot[m], kind[1])
            glass[np.flatnonzero(m)[g]] = True; inter[m] = ii
    alb[pm] = np.array([0.05, 0.06, 0.055], np.float32); spec_k[pm] = 0.25
    # lighting terms that do not depend on the vehicles
    ndl = np.clip(Nrm @ SUN.astype(np.float32), 0, 1)
    vis = np.zeros(n, np.float32)
    lit = hit & (ndl > 0)
    vis[lit] = 1 - static_blocked(P[lit] + Nrm[lit] * 2e-3, SUN).astype(np.float32)
    amb = (0.75 + 0.25 * Nrm[:, 1]) * SKY_I
    amb = np.where(mat == 0, amb * (0.85 + 0.15 * np.clip((P[:, 2] - 4) / 3, 0, 1)), amb)  # near kerb shades the gutter
    # glass: reflection of the sky / street + what is behind the glass
    R = D - 2 * np.sum(D * Nrm, 1, keepdims=True) * Nrm
    refl = np.zeros((n, 3), np.float32)
    if glass.any():
        fr = fresnel(cosv[glass], 0.06)
        refl[glass] = env(R[glass]) * fr[:, None] * 0.9
    sk = sky(D)
    hv = SUN[None] - D; hv /= np.linalg.norm(hv, axis=1, keepdims=True)
    spec = spec_k * np.clip(np.sum(Nrm * hv, 1), 0, 1) ** 30 * SUN_I
    return dict(t=t, P=P.astype(np.float32), N=Nrm, alb=alb, glass=glass, inter=inter, ndl=ndl, vis=vis, amb=amb,
                refl=refl, spec=spec, sky=sk, hit=hit)

# ---------------- vehicles ----------------
# kind, length, width, roof height, body bottom, lane centre z, direction (+1 = to the right), front x at t0, t0, speed
VEHICLES = [
    dict(kind='bus', L=11.0, Wd=2.5, Ht=3.1, yb=0.25, z=11.5, dir=+1, x0=-7.3, t0=2.85, v=6.6,
         paint=np.array([0.50, 0.018, 0.022], np.float32), rw=0.5, wheels=(2.7, 8.6)),
    dict(kind='car', L=4.1, Wd=1.78, Ht=1.45, yb=0.22, z=6.5, dir=-1, x0=4.9, t0=6.7, v=7.0,
         paint=np.array([0.42, 0.012, 0.016], np.float32), rw=0.32, wheels=(0.85, 3.35)),
    dict(kind='van', L=5.3, Wd=2.0, Ht=2.55, yb=0.36, z=11.5, dir=-1, x0=7.8, t0=7.75, v=11.0,
         paint=np.array([0.62, 0.63, 0.62], np.float32), rw=0.38, wheels=(1.0, 4.4)),
]

def veh_state(vh, t):
    xf = vh['x0'] + vh['dir'] * vh['v'] * (t - vh['t0'])
    xa, xb = (xf - vh['L'], xf) if vh['dir'] > 0 else (xf, xf + vh['L'])
    z0, z1 = vh['z'] - vh['Wd'] / 2, vh['z'] + vh['Wd'] / 2
    return xf, xa, xb, z0, z1

def veh_boxes(vh, t):
    """the solid boxes of a vehicle at time t: (lo, hi, part)"""
    xf, xa, xb, z0, z1 = veh_state(vh, t)
    if vh['kind'] == 'car':
        bx = [(np.array([xa, vh['yb'], z0]), np.array([xb, 0.95, z1]), 'body')]
        s0, s1 = 1.05, 3.55                                           # cabin from 1.05 m to 3.55 m behind the front
        ca, cb = (xf - s1, xf - s0) if vh['dir'] > 0 else (xf + s0, xf + s1)
        bx.append((np.array([ca, 0.95, z0 + 0.07]), np.array([cb, vh['Ht'], z1 - 0.07]), 'cabin'))
        return bx
    return [(np.array([xa, vh['yb'], z0]), np.array([xb, vh['Ht'], z1]), 'body')]

def visible(vh, t):
    xf, xa, xb, *_ = veh_state(vh, t)
    half = (vh['z'] + 2) * math.tan(math.radians(31))
    return xb > -half - 1 and xa < half + 1

def vehicle_hits(vh, t, O, D):
    """nearest hit with the vehicle: t, part code (0 none, 1 body side.., see below), local data"""
    xf, xa, xb, z0, z1 = veh_state(vh, t)
    n = len(D); tt = np.full(n, INF, np.float32); part = np.zeros(n, np.int8)
    ax = np.zeros(n, np.int64); sg = np.zeros(n, np.float32); boxid = np.zeros(n, np.int8)
    for bi, (lo, hi, nm) in enumerate(veh_boxes(vh, t)):
        tb, a, s = hit_box(O, D, lo, hi)
        if nm == 'body':
            # wheel arches: cut circles out of the near side so the wheels show through
            Pz = O + np.minimum(tb, 1e3)[:, None] * D
            side = (a == 2) & (s < 0)
            for sw in vh['wheels']:
                wx = xf - vh['dir'] * sw
                cut = side & ((Pz[:, 0] - wx) ** 2 + (Pz[:, 1] - vh['rw']) ** 2 < (vh['rw'] + 0.09) ** 2)
                tb = np.where(cut, INF, tb)
        m = tb < tt; tt[m] = tb[m]; part[m] = 1; ax[m] = a[m]; sg[m] = s[m]; boxid[m] = bi
    wheel_id = np.full(n, -1, np.int8)
    for k, sw in enumerate(vh['wheels']):
        wx = xf - vh['dir'] * sw
        tw = hit_zdisc(O, D, z0 + 0.10, wx, vh['rw'], vh['rw'])
        m = tw < tt; tt[m] = tw[m]; part[m] = 2; wheel_id[m] = k
        ta = hit_zdisc(O, D, z0 + 0.35, wx, vh['rw'], vh['rw'] + 0.35, ymin=vh['yb'] - 0.05)
        m = ta < tt; tt[m] = ta[m]; part[m] = 3
    # the other side's wheels, seen under the body
    for k, sw in enumerate(vh['wheels']):
        wx = xf - vh['dir'] * sw
        tw = hit_zdisc(O, D, z1 - 0.15, wx, vh['rw'], vh['rw'])
        m = tw < tt; tt[m] = tw[m]; part[m] = 3
    return tt, part, ax, sg, boxid, wheel_id

def shade_vehicle(vh, t, O, D, tt, part, ax, sg, boxid, wheel_id, gain):
    xf, xa, xb, z0, z1 = veh_state(vh, t)
    n = len(D); col = np.zeros((n, 3), np.float32)
    P = O + tt[:, None] * D
    sunv = SUN.astype(np.float32)
    # --- body / cabin boxes ---
    m = part == 1
    if m.any():
        Pm, Dm = P[m], D[m]
        Nm = np.zeros((m.sum(), 3), np.float32); Nm[np.arange(m.sum()), ax[m]] = sg[m]
        s = (xf - Pm[:, 0]) * vh['dir']                  # metres behind the front
        y = Pm[:, 1]; zz = Pm[:, 2]
        side = ax[m] == 2; front = (ax[m] == 0) & (sg[m] == vh['dir']); rear = (ax[m] == 0) & ~front
        top = ax[m] == 1
        cab = boxid[m] == 1
        # rounded vertical corners and a slight tumble-home: bend the normal near the edges
        ec = np.clip(1 - np.minimum(s, vh['L'] - s) / 0.25, 0, 1) * side
        Nm[:, 0] += vh['dir'] * ec * np.where(s < vh['L'] / 2, 1, -1) * 0.9
        Nm[:, 1] += side * np.clip((y - (vh['Ht'] - 0.5)) / 0.5, 0, 1) * 0.3
        ef = np.clip(1 - np.minimum(zz - z0, z1 - zz) / 0.2, 0, 1) * (front | rear)
        Nm[:, 2] += -ef * np.where(zz - z0 < z1 - zz, 1, -1) * 0.9
        Nm /= np.linalg.norm(Nm, axis=1, keepdims=True)
        base = np.broadcast_to(vh['paint'], (len(Pm), 3)).copy()
        glass = np.zeros(len(Pm), bool); dark = np.zeros(len(Pm), bool); lamp = np.zeros((len(Pm), 3), np.float32)
        if vh['kind'] == 'bus':
            win = side & (y > 1.25) & (y < 2.4) & (s > 0.35) & (s < vh['L'] - 0.3)
            pillar = win & ((((s - 0.35) % 1.55) < 0.12))               # body-coloured window pillars
            door = side & (((s > 0.55) & (s < 1.75)) | ((s > 5.0) & (s < 6.2))) & (y > vh['yb'] + 0.08) & (y < 2.4)
            dframe = door & ((np.abs(s - 1.15) < 0.025) | (np.abs(s - 5.6) < 0.025) | (y < vh['yb'] + 0.15))
            glass |= (win & ~pillar) | (door & ~dframe); dark |= dframe
            rub = (side | front | rear) & (np.abs(y - (vh['yb'] + 0.3)) < 0.025) & ~door   # thin rubbing strip
            dark |= rub
            ws = front & (y > 1.0) & (y < 2.62) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.1)
            disp = front & (y > 2.67) & (y < 2.95) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.25)
            glass |= ws; dark |= disp
            rw_ = rear & (y > 1.7) & (y < 2.6) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.25)
            glass |= rw_
            hl = front & (y > 0.62) & (y < 0.8) & (np.abs(np.abs(zz - vh['z']) - (vh['Wd'] / 2 - 0.3)) < 0.16)
            lamp[hl] = np.array([1.1, 1.05, 0.95], np.float32)
            tl = rear & (y > 0.7) & (y < 1.25) & (np.abs(np.abs(zz - vh['z']) - (vh['Wd'] / 2 - 0.14)) < 0.08)
            lamp[tl] = np.array([0.55, 0.02, 0.02], np.float32)
            roofcap = top
            base[roofcap] = np.array([0.45, 0.45, 0.45], np.float32)
            seam = side & ~win & ~door & ((np.abs((s % 2.6) - 1.3) < 0.012) | (np.abs(y - 1.12) < 0.012))
            base[seam] *= 0.55
        elif vh['kind'] == 'car':
            cside = cab & side
            pil = cside & ((np.abs(s - 1.12) < 0.08) | (np.abs(s - 2.3) < 0.05) | (s > 3.25))
            glass |= cside & ~pil & (y > 1.0) & (y < vh['Ht'] - 0.07)
            cfront = cab & front & (y > 0.98) & (y < vh['Ht'] - 0.06) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.15)
            crear = cab & rear & (y > 1.0) & (y < vh['Ht'] - 0.08) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.2)
            glass |= cfront | crear
            bump = (~cab) & (front | rear) & (y < vh['yb'] + 0.12)
            dark |= bump
            grille = front & ~cab & (y > 0.42) & (y < 0.6) & (np.abs(zz - vh['z']) < 0.45)
            dark |= grille
            hl = front & ~cab & (y > 0.68) & (y < 0.82) & (np.abs(np.abs(zz - vh['z']) - 0.62) < 0.18)
            lamp[hl] = np.array([1.0, 0.98, 0.9], np.float32)
            tl = rear & ~cab & (y > 0.72) & (y < 0.9) & (np.abs(np.abs(zz - vh['z']) - 0.66) < 0.14)
            lamp[tl] = np.array([0.5, 0.02, 0.02], np.float32)
            door = side & ~cab & ((np.abs(s - 1.15) < 0.01) | (np.abs(s - 2.35) < 0.01)) & (y > 0.4)
            base[door] *= 0.45
            handle = side & ~cab & (np.abs(y - 0.86) < 0.02) & ((np.abs(s - 2.1) < 0.1) | (np.abs(s - 3.1) < 0.1))
            dark |= handle
        else:   # van: white panel van, windows only in the cab
            win = side & (y > 1.35) & (y < 2.15) & (s > 0.35) & (s < 1.45)
            glass |= win
            ws = front & (y > 1.3) & (y < 2.2) & (np.abs(zz - vh['z']) < vh['Wd'] / 2 - 0.12)
            glass |= ws
            dark |= (side | front | rear) & (y < vh['yb'] + 0.2)
            hl = front & (y > 0.7) & (y < 0.88) & (np.abs(np.abs(zz - vh['z']) - 0.7) < 0.15)
            lamp[hl] = np.array([1.0, 0.98, 0.9], np.float32)
            seam = side & ((np.abs(s - 1.6) < 0.012) | (np.abs(s - 3.3) < 0.012))
            base[seam] *= 0.6
            base[top] = base[top] * 0.9
        base[dark] = np.array([0.025, 0.025, 0.027], np.float32)
        grime = np.clip(1 - (y - vh['yb']) / 0.6, 0, 1) * 0.35
        base *= (1 - grime)[:, None]
        cosv = np.clip(-np.sum(Nm * Dm, 1), 0, 1)
        ndl = np.clip(Nm @ sunv, 0, 1)
        Rr = Dm - 2 * np.sum(Dm * Nm, 1, keepdims=True) * Nm
        amb = SKY_I * (0.55 + 0.45 * np.clip(Nm[:, 1] + 0.3, 0, 1)) * (0.55 + 0.45 * np.clip((y - vh['yb']) / 1.2, 0, 1))
        hv = sunv[None] - Dm; hv /= np.linalg.norm(hv, axis=1, keepdims=True)
        nh = np.clip(np.sum(Nm * hv, 1), 0, 1)
        e = env(Rr)
        paint_ = base * (amb + SUN_I * ndl)[:, None] + (fresnel(cosv, 0.04) * 0.5)[:, None] * e + (SUN_I * 0.6 * nh ** 80 * (ndl > 0))[:, None]
        paint_[dark] = base[dark] * (amb[dark] + SUN_I * ndl[dark])[:, None] + (0.02 * e[dark])
        if glass.any():
            inside = np.array([0.02, 0.021, 0.024], np.float32)
            seats = (vh['kind'] != 'van') & (y > 1.2) & (y < 1.6) & (((s * 1.3) % 1.0) < 0.6)
            gi = inside + 0.015 * seats[:, None]
            gcol = gi + (fresnel(cosv, 0.05) * 1.0)[:, None] * e + (SUN_I * 1.2 * nh ** 300)[:, None]
            paint_[glass] = gcol[glass]
        paint_ += lamp * 0.9
        col[m] = paint_ * gain
    # --- wheels: tyre, rim, hub with 5 bolts that turn with the distance travelled ---
    m = part == 2
    if m.any():
        wx = xf - vh['dir'] * np.array(vh['wheels'])[wheel_id[m]]
        dx, dy = P[m, 0] - wx, P[m, 1] - vh['rw']
        r = np.hypot(dx, dy) / vh['rw']
        ang = np.arctan2(dy, dx) + vh['dir'] * (xf / vh['rw'])
        tyre = r > 0.62
        c = np.where(tyre[:, None], np.array([0.03, 0.03, 0.032], np.float32), np.array([0.10, 0.10, 0.105], np.float32))
        bolts = (~tyre) & (np.abs(r - 0.3) < 0.07) & (np.cos(5 * ang) > 0.8)
        c[bolts] = 0.08
        c[(r > 0.58) & (r <= 0.62)] = 0.05
        lit = 0.4 + 0.6 * np.clip(1 - np.clip(dy / vh['rw'], -1, 1), 0, 1) * 0.5
        col[m] = c * (SKY_I * lit + SUN_I * 0.45 * (dy > -0.6 * vh['rw']))[:, None] * gain
    m = part == 3
    col[m] = np.array([0.012, 0.012, 0.013], np.float32) * gain
    return col

def vehicle_shadow(vh, t, P, jit):
    """fraction (0..1) of the jittered sun rays from P that the vehicle blocks"""
    occ = np.zeros(len(P), np.float32)
    for L in jit:
        Ls = np.broadcast_to(L, P.shape)
        b = np.zeros(len(P), bool)
        for lo, hi, _ in veh_boxes(vh, t): b |= hit_box_any(P, Ls, lo, hi)
        occ += b
    return occ / len(jit)

def contact(vh, t, P):
    """ambient occlusion of the road around and under a vehicle (distance to its footprint)"""
    xf, xa, xb, z0, z1 = veh_state(vh, t)
    dx = np.maximum(np.maximum(xa - P[:, 0], P[:, 0] - xb), 0); dz = np.maximum(np.maximum(z0 - P[:, 2], P[:, 2] - z1), 0)
    dist = np.hypot(dx, dz)
    insd = np.minimum(np.minimum(P[:, 0] - xa, xb - P[:, 0]), np.minimum(P[:, 2] - z0, z1 - P[:, 2]))
    occ = np.where(dist > 0, 0.55 * np.exp(-dist / 0.35), 0.55 + 0.35 * np.clip(insd / 0.6, 0, 1))
    return occ * (P[:, 1] < 0.2)

# jittered sun directions for soft shadows (a light of about 3 degrees: sun plus some sky)
_j = np.array([[0.03, 0.0, 0.03], [-0.03, 0.0, -0.03], [0.03, 0.03, -0.03], [-0.03, -0.03, 0.03]])
JIT = [(SUN + j) / np.linalg.norm(SUN + j) for j in _j]
JIT = [j.astype(np.float32) for j in JIT]

print('static scene…', flush=True)
ST = shade_static(O, D)
hitP = ST['P']

def render(t, gain):
    """linear RGB per ray sample at time t"""
    vis = ST['vis'].copy(); amb = ST['amb'].copy()
    best = np.full(N_RAYS, INF, np.float32); vcol = np.zeros((N_RAYS, 3), np.float32)
    for vh in VEHICLES:
        if not visible(vh, t): continue
        # shadows and contact darkening on the static scene
        lit = (vis > 0)
        if lit.any():
            sel = np.flatnonzero(lit)
            vis[sel] *= 1 - vehicle_shadow(vh, t, hitP[sel] + ST['N'][sel] * 2e-3, JIT)
        road = np.flatnonzero(ST['hit'] & (hitP[:, 1] < 0.2) & (np.abs(hitP[:, 2] - vh['z']) < 4))
        amb[road] *= 1 - contact(vh, t, hitP[road])
        tt, part, ax, sg, boxid, wid = vehicle_hits(vh, t, O, D)
        m = (tt < best) & (tt < ST['t'])
        if m.any():
            idx = np.flatnonzero(m)
            c = shade_vehicle(vh, t, O[idx], D[idx], tt[idx], part[idx], ax[idx], sg[idx], boxid[idx], wid[idx], gain)
            vcol[idx] = c; best[idx] = tt[idx]
    col = ST['alb'] * (amb + SUN_I * ST['ndl'] * vis)[:, None] + ST['spec'][:, None] * vis[:, None]
    g = ST['glass']
    col[g] = ST['inter'][g] * (amb[g] + 0.3)[:, None] + ST['refl'][g] * (0.6 + 0.4 * vis[g, None])
    col = col * gain
    col[~ST['hit']] = ST['sky'][~ST['hit']]
    v = best < INF
    col[v] = vcol[v]
    return col

def to_srgb(lin):
    lin = lin / (1 + 0.15 * lin)                        # gentle highlight roll-off
    return np.clip(lin * 1.08, 0, 1) ** (1 / 2.2)

def frame(i, rng):
    t = i / FPS
    gain = 1 + 0.010 * math.sin(2 * math.pi * 1.3 * t) + 0.006 * math.sin(2 * math.pi * 3.1 * t + 1)
    acc = 0
    for dt in (-1 / 3, 0, 1 / 3):                       # three sub-frames over a half-frame shutter
        acc = acc + render(t + dt * 0.5 / FPS, gain)
    img = (acc / 3).reshape(H, W, SS, SS, 3).mean((2, 3))
    srgb = to_srgb(img)
    srgb = cv2.GaussianBlur(srgb, (0, 0), 0.55)
    srgb = srgb + rng.normal(0, 0.010, srgb.shape).astype(np.float32)
    return np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)[..., ::-1]   # BGR

rng = np.random.default_rng(23)
if os.environ.get('PREVIEW'):
    for i in map(int, os.environ['PREVIEW'].split(',')):
        cv2.imwrite(os.path.join(OUT, f'preview_{i}.png'), frame(i, rng))
    sys.exit(0)
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                       '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p',
                       '-g', '30', '-an', '-movflags', '+faststart', os.path.join(OUT, 'red_vehicle_street.mp4')],
                      stdin=subprocess.PIPE)
for i in range(SECONDS * FPS):
    ff.stdin.write(frame(i, rng).tobytes())
    if i % 30 == 0: print('frame', i, flush=True)
ff.stdin.close(); ff.wait()
print('done')
